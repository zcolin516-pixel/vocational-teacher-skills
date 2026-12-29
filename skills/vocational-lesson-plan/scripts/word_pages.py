"""Inspect Word layout without exporting, printing or modifying open documents."""
import json
import os
import subprocess
import sys
from pathlib import Path


def inspect_pages(path):
    if os.name!="nt":
        return {"available":False}
    try:
        p=subprocess.run([sys.executable,"-B","-X","utf8",str(Path(__file__).resolve()),str(path.resolve())],
                         timeout=22,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
        if p.returncode==0:
            return json.loads(p.stdout.decode("utf-8"))
    except (OSError,ValueError,subprocess.TimeoutExpired):
        pass
    return {"available":False}


def measure(path, app, engine):
    # The parent supplies a unique disposable copy. Never open the teacher's own file.
    doc=app.Documents.Open(str(path),ConfirmConversions=False,ReadOnly=True,
                           AddToRecentFiles=False,Visible=False)
    try:
        doc.Repaginate()
        def page(pos):
            return int(doc.Range(pos,pos).Information(3))
        n=int(doc.ComputeStatistics(2))
        front=doc.Tables.Item(4).Range
        body=doc.Tables.Item(5)
        cover=page(front.End-2)
        start=page(body.Range.Start)
        end=page(body.Range.End-2)
        seen={start}
        split=False
        sparse=[]
        for i in range(2,int(body.Rows.Count)+1):
            rg=body.Rows.Item(i).Range
            first,last=page(rg.Start),page(rg.End-2)
            seen.update(range(first,last+1))
            split=split or first!=last
            if i<body.Rows.Count and last<page(body.Rows.Item(i+1).Range.Start):
                y=float(doc.Range(rg.End-2,rg.End-2).Information(6))
                if 0<y<float(doc.PageSetup.PageHeight)*0.56:
                    sparse.append(last)
        if min(n,cover,start,end)<=0 or n<end:
            raise ValueError("Cannot read layout")
        return dict(available=True,engine=engine,total=n,cover=cover,heading=start,last=end,
                    gaps=len(seen)<end-start+1,split=split,sparse=sparse)
    finally:
        doc.Close(SaveChanges=0)


def native(path):
    import win32com.client as com
    for engine in ("KWPS.Application","Word.Application"):
        try:
            # Use only the specific document reference. Do not quit an Office session.
            app=com.DispatchEx(engine)
            return measure(path,app,engine)
        except Exception:
            continue
    return {"available":False}


if __name__=="__main__":
    print(json.dumps(native(Path(sys.argv[1]).resolve())))
