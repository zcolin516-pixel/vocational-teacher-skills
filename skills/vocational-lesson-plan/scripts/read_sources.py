"""Extract the selected lesson sources once, without starting Office or saving extra files."""
import argparse
import re
import struct
import sys
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

NS = {"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main",
      "a":"http://schemas.openxmlformats.org/drawingml/2006/main"}


def doc97(path):
    """Read Word 97–2003 main story from the piece table. Never activate macros."""
    try:
        import olefile
    except ImportError:
        import pythoncom
        from win32com.storagecon import STGM_READ, STGM_SHARE_DENY_WRITE, STGM_SHARE_EXCLUSIVE
        st = pythoncom.StgOpenStorage(str(path), None, STGM_READ | STGM_SHARE_DENY_WRITE)
        def stream(key):
            return st.OpenStream(key, None, STGM_READ | STGM_SHARE_EXCLUSIVE, 0).Read(32*1024*1024)
        word = stream("WordDocument")
        tab = stream(str((word[11] >> 1) & 1) + "Table")
    else:
        with olefile.OleFileIO(str(path)) as src:
            word = src.openstream("WordDocument").read()
            tab = src.openstream(str((word[11] >> 1) & 1) + "Table").read()
    if word[:2] != b"\xec\xa5" or word[11] & 1 or len(word) < 426:
        raise ValueError("加密或不支持的 DOC，请另存为 DOCX 后读取")
    length, = struct.unpack_from("<I", word, 76)
    start, size = struct.unpack_from("<II", word, 418)
    clx = tab[start:start+size]
    i = 0
    while clx[i:i+1] == b"\x01":
        i += 3 + struct.unpack_from("<H",clx,i+1)[0]
    if clx[i:i+1] != b"\x02":
        raise ValueError("无法读取 DOC 文本索引")
    nbytes, = struct.unpack_from("<I",clx,i+1)
    if nbytes < 16 or (nbytes-4)%12 or nbytes > len(clx)-i-5:
        raise ValueError("DOC 文本索引不完整")
    pieces = clx[i+5:i+5+nbytes]
    count = (nbytes-4)//12
    chars = struct.unpack_from("<%sI" % (count+1),pieces)
    if chars[0] or chars[-1]<length or length>len(word):
        raise ValueError("无法确认 DOC 正文范围")
    parts = []
    for j in range(count):
        if chars[j] >= length:
            break
        n = min(chars[j+1],length)-chars[j]
        if n<=0:
            raise ValueError("DOC 片段顺序异常")
        offset, = struct.unpack_from("<I", pieces,4*(count+1)+8*j+2)
        compressed = bool(offset & 0x40000000)
        pos = (offset & 0x3fffffff)//(2 if compressed else 1)
        width = n if compressed else n*2
        raw = word[pos:pos+width]
        if len(raw)!=width:
            raise ValueError("DOC 片段不完整")
        parts.append(raw.decode("cp1252" if compressed else "utf-16le"))
    return re.sub(r"[\x00-\x1f]+","\n","".join(parts)).strip()


def extract(file):
    if file.suffix.lower()==".doc":
        return doc97(file)
    with ZipFile(file) as f:
        if file.suffix.lower()==".docx":
            root=ET.fromstring(f.read("word/document.xml"))
            return "\n".join("".join(p.xpath(".//w:t/text()",namespaces=NS))
                             for p in root.xpath(".//w:body//w:p",namespaces=NS)).strip()
    from pptx import Presentation
    slides = Presentation(str(file)).slides
    result = ["共%d页" % len(slides)]
    for idx,slide in enumerate(slides,1):
        lines = ["".join(p.xpath(".//a:t/text()")).strip() for p in slide._element.xpath(".//a:p")]
        graphics = []
        for rel in slide.part.rels.values():
            if rel.is_external or rel.reltype.rsplit("/",1)[-1] not in ("diagramData","chart"):
                continue
            xml = ET.fromstring(rel.target_part.blob)
            graphics.extend(xml.xpath(".//a:t/text()",namespaces=NS))
        lines = list(dict.fromkeys(t for t in lines+graphics if t))
        image = bool(slide._element.xpath(".//p:pic|.//a:graphicData"))
        note = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        result.append("P%d%s %s"%(idx,"〔含图〕" if image else "", " / ".join(lines)))
        if note and note.text.strip():
            result.append("备注 "+note.text.strip())
    return "\n".join(result)


def main():
    ap=argparse.ArgumentParser(description="提取指定 DOC、DOCX、PPTX 正文与 PPTX 备注")
    ap.add_argument("inputs",nargs="+",type=Path)
    args=ap.parse_args()
    files=[]
    for p in args.inputs:
        if p.is_dir():
            files.extend(f for f in sorted(p.iterdir()) if f.is_file() and not f.name.startswith("~$")
                         and f.suffix.lower() in (".pptx",".doc",".docx"))
        else:
            files.append(p)
    if not files:
        sys.exit("没有找到 DOC、DOCX 或 PPTX")
    failed=False
    for p in files:
        print("\n## "+p.name)
        try:
            txt=extract(p.resolve(strict=True))
            if not txt:
                raise ValueError("无可读正文，请核对图片或扫描件")
            print(txt)
        except Exception as e:
            print("读取失败，需单独核对：%s"%e,file=sys.stderr)
            failed=True
    return int(failed)


if __name__=="__main__":
    sys.exit(main())
