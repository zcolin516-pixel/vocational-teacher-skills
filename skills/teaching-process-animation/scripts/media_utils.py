from pathlib import Path
import hashlib,shutil,subprocess

def ffmpeg_path(explicit=None):
    if explicit:return str(Path(explicit).expanduser().resolve())
    exe=shutil.which('ffmpeg')
    if exe:return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as exc:raise RuntimeError('FFmpeg is required: supply --ffmpeg or install imageio-ffmpeg.') from exc

def run_ffmpeg(exe,args):
    p=subprocess.run([exe,'-hide_banner','-y',*map(str,args)],capture_output=True,encoding='utf-8',errors='replace')
    if p.returncode:raise RuntimeError(p.stderr[-6000:])
    return p

def sha256(path):
    digest=hashlib.sha256()
    with open(path,'rb') as f:
        for data in iter(lambda:f.read(1024*1024),b''):digest.update(data)
    return digest.hexdigest()
