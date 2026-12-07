"""Copy the course-independent starter into a new project; no global configuration edits."""
from pathlib import Path
import argparse,shutil

def main():
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];out=args.output.expanduser().resolve()
    if out.exists() and any(out.iterdir()):raise SystemExit('Output directory must be empty; preserve existing projects.')
    out.mkdir(parents=True,exist_ok=True)
    shutil.copytree(root/'assets/starter',out,dirs_exist_ok=True)
    shutil.copytree(root/'assets/runtime',out/'runtime',dirs_exist_ok=True)
    shutil.copytree(root/'assets/vendor',out/'vendor',dirs_exist_ok=True)
    print(out/'index.html')

if __name__=='__main__':main()
