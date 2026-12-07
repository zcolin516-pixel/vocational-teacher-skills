"""Capture an authored local scene through Playwright CLI. Does not control existing user tabs."""
import argparse,base64,hashlib,json,math,shutil,subprocess,uuid
from pathlib import Path
from urllib.parse import urlparse,urlunparse,parse_qsl,urlencode

def fingerprint(root,excluded):
    h=hashlib.sha256()
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p.is_relative_to(excluded) or any(s in {'.git','node_modules','__pycache__','.playwright-cli','.playwright'} for s in p.relative_to(root).parts):continue
        h.update(p.relative_to(root).as_posix().encode());h.update(p.read_bytes())
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--url',required=True);ap.add_argument('--source-root',required=True,type=Path);ap.add_argument('--output',required=True,type=Path)
    ap.add_argument('--duration',required=True,type=float);ap.add_argument('--start',type=float,default=0);ap.add_argument('--fps',type=int,default=30)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080);ap.add_argument('--browser',default='msedge',choices=['msedge','chrome','firefox','webkit'])
    ap.add_argument('--batch',type=int,default=90);ap.add_argument('--resume',action='store_true');args=ap.parse_args()
    if not all(math.isfinite(v) for v in [args.duration,args.start]) or args.duration<=0 or args.start<0 or min(args.fps,args.width,args.height,args.batch)<1:raise SystemExit('Invalid render parameters.')
    count=round(args.duration*args.fps)
    if abs(count-args.duration*args.fps)>1e-7:raise SystemExit('duration × fps must be an integer.')
    parsed=urlparse(args.url)
    if parsed.scheme!='http' or parsed.hostname not in {'127.0.0.1','localhost','::1'}:raise SystemExit('Serve the authored project on a loopback HTTP address.')
    root=args.source_root.expanduser().resolve();out=args.output.expanduser().resolve()
    if not root.is_dir() or root==out or root.is_relative_to(out):raise SystemExit('Source must exist; output must not contain the source root.')
    exe=shutil.which('playwright-cli') or shutil.which('playwright-cli.cmd')
    if exe:cli=[exe]
    else:
        npx=shutil.which('npx.cmd') or shutil.which('npx')
        if not npx:raise SystemExit('Playwright CLI or Node.js/npx is required.')
        cli=[npx,'--yes','--package','@playwright/cli','playwright-cli']
    session='teach-'+uuid.uuid4().hex[:10]
    def call(command,*values):
        p=subprocess.run([*cli,'-s='+session,command,*map(str,values)],capture_output=True,encoding='utf-8',errors='replace')
        if p.returncode or '### Error' in p.stdout:raise RuntimeError((p.stdout+'\n'+p.stderr)[-8000:])
        return p.stdout
    params=dict(parse_qsl(parsed.query));params['capture']='1';url=urlunparse(parsed._replace(query=urlencode(params)))
    settings={'duration':args.duration,'source_start':args.start,'fps':args.fps,'width':args.width,'height':args.height,'frames':count,'pattern':'frame-%06d.png','source_hash':fingerprint(root,out),'url':url,'browser':args.browser}
    manifest=out/'capture.json'
    if out.exists() and any(out.iterdir()):
        if not args.resume or not manifest.exists():raise SystemExit('Use an empty output directory, or --resume for unchanged inputs.')
        old=json.loads(manifest.read_text(encoding='utf-8'))
        if any(old.get(k)!=v for k,v in settings.items()):raise SystemExit('Inputs changed. Use a new output directory.')
    out.mkdir(parents=True,exist_ok=True);manifest.write_text(json.dumps({**settings,'complete':False},ensure_ascii=False,indent=2),encoding='utf-8')
    opened=False
    try:
        call('open',url,'--browser',args.browser);opened=True;call('resize',args.width,args.height)
        call('run-code',"async (page) => { await page.waitForFunction(()=>window.animationReady===true && typeof window.renderAt==='function'); }")
        for start in range(0,count,args.batch):
            end=min(count,start+args.batch)
            if all((out/f'frame-{i:06d}.png').is_file() and (out/f'frame-{i:06d}.png').stat().st_size>64 for i in range(start,end)):
                print(f'Existing {end}/{count}',flush=True);continue
            cfg={'from':start,'to':end,'directory':out.as_posix(),'fps':args.fps,'offset':args.start}
            encoded=base64.b64encode(json.dumps(cfg,ensure_ascii=True).encode()).decode()
            code="async (page) => {const cfg=JSON.parse(await page.evaluate(s=>atob(s),'"+encoded+"'));for(let i=cfg.from;i<cfg.to;i++){await page.evaluate(async t=>{await window.renderAt(t);},cfg.offset+i/cfg.fps);await page.screenshot({type:'png',path:cfg.directory+'/frame-'+String(i).padStart(6,'0')+'.png'});}return {through:cfg.to};}"
            call('run-code',code)
            if not all((out/f'frame-{i:06d}.png').is_file() for i in range(start,end)):raise RuntimeError('Capture returned without all expected frames.')
            print(f'Captured {end}/{count}',flush=True)
        manifest.write_text(json.dumps({**settings,'complete':True},ensure_ascii=False,indent=2),encoding='utf-8')
        print(manifest)
    finally:
        if opened:
            try:call('close')
            except Exception:pass

if __name__=='__main__':main()
