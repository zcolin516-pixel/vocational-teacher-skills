"""Manifest-driven fixed-gain mixing; preserve independently editable sound stems."""
import argparse,json,math,re,subprocess,wave
from pathlib import Path
import numpy as np
from media_utils import ffmpeg_path,sha256

def write_wav(path,a,sr):
    path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr)
        w.writeframes(np.rint(np.clip(a,-1,32767/32768)*32768).astype('<i2').tobytes())

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--ffmpeg');a=ap.parse_args()
    manifest=a.manifest.resolve();cfg=json.loads(manifest.read_text(encoding='utf-8'));duration=float(cfg['duration']);sr=int(cfg.get('sample_rate',48000))
    if not math.isfinite(duration) or duration<=0 or sr not in (44100,48000):raise SystemExit('Use a positive duration and 44100/48000 Hz.')
    exe=ffmpeg_path(a.ffmpeg);n=round(duration*sr);mix=np.zeros((n,2),np.float64);ids=set();log=[];out=a.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    for clip in cfg.get('clips',[]):
        name=clip['id']
        if not re.fullmatch(r'[a-zA-Z0-9_-]+',name) or name in ids:raise SystemExit('Each clip needs a unique safe id.')
        ids.add(name);path=(manifest.parent/clip['file']).resolve()
        if not path.is_file():raise FileNotFoundError(path)
        result=subprocess.run([exe,'-hide_banner','-loglevel','error','-i',str(path),'-vn','-ar',str(sr),'-ac','2','-f','f32le','pipe:1'],capture_output=True)
        if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace'))
        source=np.frombuffer(result.stdout,dtype='<f4').reshape(-1,2).astype(np.float64)
        start=float(clip.get('start',0));cut=float(clip.get('in',0));gain=float(clip.get('gain_db',0));pan=float(clip.get('pan',0))
        if not all(math.isfinite(v) for v in (start,cut,gain,pan)) or min(start,cut)<0 or not -1<=pan<=1:raise ValueError(f'Invalid times/gain/pan for {name}')
        source=source[round(cut*sr):]
        length=float(clip.get('length',len(source)/sr))
        if not math.isfinite(length) or length<=0 or start+length>duration+1/sr or not len(source):raise ValueError(f'Clip {name} is empty or extends past the video.')
        size=round(length*sr)
        if size>len(source):
            if not clip.get('loop',False):raise ValueError(f'{name} is shorter than requested; explicitly set loop or reduce length.')
            source=np.tile(source,(math.ceil(size/len(source)),1))
        track=source[:size].copy()*10**(gain/20)
        track*=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*np.sqrt(2)
        for key,is_out in [('fade_in',False),('fade_out',True)]:
            seconds=float(clip.get(key,0))
            if not math.isfinite(seconds) or seconds<0:raise ValueError('Fade duration must be nonnegative.')
            f=min(size,round(seconds*sr))
            if f:
                env=np.sin(np.linspace(0,np.pi/2,f))**2
                if is_out:track[-f:]*=env[::-1,None]
                else:track[:f]*=env[:,None]
        times=np.arange(size)/sr+start
        for duck in clip.get('duck',[]):
            d0,d1=float(duck['start']),float(duck['end']);fade=max(1/sr,float(duck.get('fade',.1)));db=float(duck['gain_db'])
            if not all(math.isfinite(v) for v in (d0,d1,fade,db)) or d1<=d0 or db>0:raise ValueError('Invalid duck interval or gain.')
            envelope=np.clip((times-d0)/fade,0,1)*np.clip((d1-times)/fade,0,1)
            track*=10**(envelope[:,None]*db/20)
        if not np.all(np.isfinite(track)) or np.max(np.abs(track))>10**(-1/20):raise ValueError(f'{name} exceeds -1 dBFS sample headroom; lower its gain.')
        stem=out.parent/'stems'/f'{name}.wav';write_wav(stem,track,sr)
        at=round(start*sr);mix[at:at+size]+=track
        log.append({'id':name,'source_hash':sha256(path),'stem_hash':sha256(stem),'parameters':clip})
    peak=float(np.max(np.abs(mix)))
    if peak>10**(-1/20):raise ValueError('Mix exceeds -1 dBFS sample headroom. Adjust affected stems; global rescaling was not applied.')
    write_wav(out,mix,sr)
    out.with_suffix('.mix.json').write_text(json.dumps({'duration':duration,'sample_rate':sr,'peak_dbfs':20*np.log10(max(peak,1e-12)),'clips':log},ensure_ascii=False,indent=2),encoding='utf-8')
    print(out)

if __name__=='__main__':main()
