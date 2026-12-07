"""Encode captured PNG frames and optional audio; report success only after decode completes."""
import argparse,json,re
from pathlib import Path
from media_utils import ffmpeg_path,run_ffmpeg

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--capture',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--audio',type=Path);ap.add_argument('--ffmpeg');ap.add_argument('--crf',type=int,default=18);a=ap.parse_args()
    capture=a.capture.resolve();c=json.loads(capture.read_text(encoding='utf-8'));root=capture.parent
    if not c.get('complete'):raise SystemExit('Capture is incomplete.')
    count=int(c['frames']);fps=int(c['fps']);duration=float(c['duration'])
    if count<=0 or fps<=0 or abs(count/fps-duration)>1e-6:raise ValueError('Inconsistent duration or frame count.')
    for i in range(count):
        p=root/(c['pattern']%i)
        if not p.is_file() or p.stat().st_size<64:raise FileNotFoundError(p)
    out=a.output.expanduser().resolve();out.parent.mkdir(parents=True,exist_ok=True);exe=ffmpeg_path(a.ffmpeg)
    args=['-loglevel','error','-framerate',fps,'-i',root/c['pattern']]
    if a.audio:
        audio=a.audio.expanduser().resolve()
        if not audio.is_file():raise FileNotFoundError(audio)
        args+=['-i',audio,'-map','0:v:0','-map','1:a:0','-af','apad','-c:a','aac','-b:a','192k','-ar','48000','-ac','2']
    else:args+=['-an']
    args+=['-frames:v',count,'-t',duration,'-vf','scale=out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset','medium','-crf',a.crf,'-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out]
    run_ffmpeg(exe,args)
    decode=run_ffmpeg(exe,['-v','error','-i',out,'-map','0:v:0','-map','0:a?','-progress','pipe:1','-nostats','-f','null','-'])
    values=re.findall(r'^frame=(\d+)\s*$',decode.stdout,re.M)
    if not values or int(values[-1])!=count:raise RuntimeError('Decoded video frame count does not match capture.')
    report={'duration':duration,'fps':fps,'frames':count,'decoded_frames':int(values[-1]),'dimensions':[c['width'],c['height']],'has_audio':bool(a.audio),'file_bytes':out.stat().st_size}
    out.with_suffix('.export.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(out)

if __name__=='__main__':main()
