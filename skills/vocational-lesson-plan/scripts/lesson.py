"""Build a school Word lesson plan, or refine a copy of an existing one."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import tempfile
from copy import deepcopy

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ROW_HEIGHT_RULE, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

import check_lesson_plan
from word_pages import inspect_pages

BASE = Path(__file__).resolve().parent.parent
TEMPLATE = BASE / "assets" / "lesson-plan-template.docx"
CENTER = WD_ALIGN_PARAGRAPH.CENTER
LEFT = WD_ALIGN_PARAGRAPH.LEFT


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(value):
    if isinstance(value, list):
        value = "\n".join(str(x) for x in value)
    require(isinstance(value, (str, int, float)), "请用文字填写栏目")
    text = re.sub(r"[ \t\u3000]+", " ", str(value))
    text = re.sub(r"(?<=[\u4e00-\u9fff]) +(?=[\u4e00-\u9fff])", "", text)
    text = re.sub(r" +(?=[，。！？；：、）】》」”])|(?<=[，。！？；：、（【《「“]) +", "", text)
    text = re.sub(r"(?<=\d) +(?=分钟|课时|周|页|题|次|步|项|类|组|条|节)|(?<=第) +(?=\d)", "", text)
    return "\n".join(s.strip() for s in text.splitlines() if s.strip())


def check_data(plan):
    require(isinstance(plan, dict), "请输入教案 JSON 对象")
    for k in ("course topic hours kind goals focus difficulty prep board task homework stages").split():
        require(k in plan and plan[k] and (k=="stages" or clean(plan[k])), f"缺少 {k}")
    h = plan["hours"]
    require(type(h) in (int,float) and 0 < h <= 24, "hours 应为正数")
    minutes = plan.get("minutes", round(h*45))
    require(type(minutes) is int and minutes>0, "minutes 应为正整数")
    goals = plan["goals"]
    require(isinstance(goals,list) and 3 <= len(goals) <= 4 and all(clean(g) for g in goals),
            "goals 应列出3至4项具体教学目标")
    stages = plan["stages"]
    require(isinstance(stages,list) and len(stages)>=2, "stages 至少需要两个环节")
    total = 0
    for i, s in enumerate(stages, 1):
        require(isinstance(s,dict), f"环节{i}应为对象")
        for k in "name min teach learn method media content teacher student".split():
            require(k in s and clean(s[k]), f"环节{i}缺少 {k}")
        require(type(s["min"]) is int and s["min"]>0, f"环节{i}分钟数应为正整数")
        total += s["min"]
    require(total==minutes, f"环节合计{total}分钟，目标{minutes}分钟，请调整 min")
    return minutes


def put(cell, value, pt=10.5, align=LEFT, bold=False, lead=None, title=False):
    lines = str(value).split("\n")
    cell.text = ""
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for i,line in enumerate(lines):
        p = cell.paragraphs[0] if i==0 else cell.add_paragraph()
        fmt = p.paragraph_format
        p.alignment = align
        fmt.space_before = fmt.space_after = Pt(0)
        fmt.line_spacing = Pt(lead if lead else pt+3.5)
        fmt.first_line_indent = Pt(0)
        fmt.keep_with_next = fmt.keep_together = fmt.widow_control = False
        fmt.left_indent = fmt.right_indent = Pt(0)
        grid = OxmlElement("w:snapToGrid")
        grid.set(qn("w:val"),"0")
        p._p.get_or_add_pPr().append(grid)
        run = p.add_run(line)
        run.bold = bold or (title and i == 0)
        run.font.name = "Times New Roman"
        run.font.size = Pt(pt)
        run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"),"宋体")


def layout_row(row, height, repeat=False):
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    row.height = Pt(height)
    pr = row._tr.get_or_add_trPr()
    for key, enable in [("tblHeader",repeat),("cantSplit",True)]:
        for old in list(pr.findall(qn("w:"+key))):
            pr.remove(old)
        if enable:
            pr.append(OxmlElement("w:"+key))


def structure(doc):
    dims=[(len(t.rows),len(t.columns)) for t in doc.tables]
    require(len(dims)==5 and dims[0]==(9,7) and dims[2:4]==[(3,3),(1,1)]
            and dims[1][1]==6 and dims[4][1]==3 and min(dims[1][0],dims[4][0])>=2,
            "模板不匹配，请选用学校五表模板")
    require("授课教师" in doc.tables[0].cell(1,0).text and
            [re.sub(r"\s+","",c.text) for c in doc.tables[4].rows[0].cells]==["教学内容","教师活动","学生活动"],
            "请核对模板表头及栏目位置")


def resize(table, n):
    base = deepcopy(table.rows[1]._tr)
    for row in list(table.rows)[1:]:
        table._tbl.remove(row._tr)
    for _ in range(n):
        row=deepcopy(base)
        for el in row.xpath(".//w:bookmarkStart|.//w:bookmarkEnd"):
            el.getparent().remove(el)
        table._tbl.append(row)


def compact_cover(doc, compact):
    # Leave all fields and the full body intact. Tighten only the summary sheet.
    n = len(doc.tables[1].rows)-1
    for p in doc.paragraphs:
        if not p.text.strip():
            for run in p.runs:
                if not run._r.xpath(".//w:drawing|.//w:pict|.//w:object") and "\t" in run.text:
                    run.text=""
            p.paragraph_format.line_spacing=Pt(2 if compact else 3)
    for j, table in enumerate(doc.tables[:4]):
        seen=set()
        for i,row in enumerate(table.rows):
            for k,cell in enumerate(row.cells):
                if cell._tc in seen:
                    continue
                seen.add(cell._tc)
                if j==0 and (k in [3,5] or (k==6 and i!=8)):
                    continue
                size=9.5 if compact or (n>=8 and j in (1,2)) else 10
                lead=12 if compact else 13
                for p in cell.paragraphs:
                    fmt=p.paragraph_format
                    fmt.space_before=fmt.space_after=Pt(0)
                    fmt.line_spacing=Pt(lead)
                    fmt.keep_with_next=False
                    for run in p.runs:
                        if run.text.strip():
                            run.font.size=Pt(size)
    for p in doc.tables[3].cell(0,0).paragraphs:
        if not p.text.strip():
            p.paragraph_format.line_spacing=Pt(5 if compact else 7)


def layout(doc, tight=False, spread=False):
    a,b,c,d,e=doc.tables
    tight=tight or len(b.rows)>9
    compact_cover(doc,tight)
    for para in doc.paragraphs:
        txt = "".join(para.text.split())
        if txt=="教案纸":
            para.paragraph_format.page_break_before=True
        elif not txt:
            para.paragraph_format.space_before=para.paragraph_format.space_after=Pt(0)
            para.paragraph_format.line_spacing=Pt(2 if tight else 4)
    for i,row in enumerate(a.rows):
        layout_row(row,([20,18,22,18,22,20,6,20,31] if tight else [23,22,25,22,24,24,7,23,35])[i])
    n = len(b.rows)-1
    for i,row in enumerate(b.rows):
        layout_row(row,20 if not i else (16 if tight else min(25,172/n)))
    for i,row in enumerate(c.rows):
        layout_row(row, (17,31,34)[i] if tight else (20,40,42)[i])
    layout_row(d.rows[0],24 if tight else 32)
    layout_row(e.rows[0],24,True)
    for row in list(e.rows)[1:]:
        layout_row(row,max(62, (1190 if spread else 1050)/max(2,len(e.rows)-1)))


def build(data, template):
    doc=Document(str(template))
    structure(doc)
    a,b,c,d,e=doc.tables
    if data.get("date"):
        put(a.cell(0,0),"授课时间："+clean(data["date"]))
    for r,cx,key in [(2,0,"teacher"),(2,1,"hours"),(2,2,"course"),(4,0,"class"),
                     (4,1,"room"),(4,2,"topic"),(8,6,"kind")]:
        put(a.cell(r,cx),clean(data.get(key,"")),align=CENTER)
    goals="\n".join(f"{i}、{clean(g)}" for i,g in enumerate(data["goals"],1))
    put(a.cell(1,4),goals)
    put(a.cell(5,4),clean(data["focus"]))
    put(a.cell(8,4),clean(data["difficulty"]))
    put(a.cell(5,0),"教学准备：\n"+clean(data["prep"]),title=True)
    if "materials" in data:
        labels=["教  案","多媒体课件","教学讲义","学生工作页","教  具"]
        chosen={clean(x).replace(" ","") for x in data["materials"]}
        require(chosen<={s.replace(" ","") for s in labels},"materials 含未知准备项")
        for i,label in enumerate(labels,1):
            mark="☑" if label.replace(" ","") in chosen else "□"
            put(a.cell(i,6),mark+label,10)
    put(c.cell(0,0),"板书设计\n"+clean(data["board"]),title=True)
    put(c.cell(1,2),clean(data["task"]))
    put(c.cell(2,2),"课后作业\n"+clean(data["homework"]),title=True)
    stages=data["stages"]
    for table in (b,e):
        resize(table,len(stages))
    for cell in e.rows[0].cells:
        put(cell,cell.text,12,CENTER,True)
    for i,s in enumerate(stages,1):
        name=clean(s["name"])
        m=s["min"]
        label=f"{m}分钟"
        if s.get("period"):
            label += "\n"+clean(s["period"])
        values=[name,label,s["teach"],s["learn"],s["method"],s["media"]]
        for cell,value in zip(b.rows[i].cells,values):
            put(cell,clean(value),10,CENTER,lead=13)
        t,u,w=e.rows[i].cells
        put(t,f"{name}（{m}分钟）\n"+clean(s["content"]),title=True,lead=15.5)
        put(u,clean(s["teacher"]),lead=15.5)
        put(w,clean(s["student"]),lead=15.5)
    layout(doc)
    return doc


def verify(path, minutes, school, blank):
    args=[str(path),"--school",school,"--strict-plan"]
    if blank:
        args.append("--allow-blank-meta")
    if minutes:
        args+=["--minutes",str(minutes)]
    require(check_lesson_plan.main(args)==0,"请修正提示的栏目后再生成")


def refine(doc, interim):
    """Use a native read-only page check, with at most one bounded adjustment."""
    report=inspect_pages(interim)
    if not report.get("available"):
        print("待核实：未能读取实际分页，请在 Word 或 WPS 中查看。")
        return
    if report["cover"]>1 or report["heading"]>2 or report["last"]<3:
        layout(doc,tight=report["cover"]>1 or report["heading"]>2,spread=report["last"]<3)
        doc.save(str(interim))
        report=inspect_pages(interim)
        if not report.get("available"):
            print("待核实：调整后请在 Word 或 WPS 中查看实际分页。")
            return
    print("分页：{engine}，共{total}页，首页表格止于第{cover}页，教案纸从第{heading}页开始，最后一行止于第{last}页。".format(**report))
    checks=[]
    if report["cover"]!=1 or report["heading"]!=2:
        checks.append("首页溢出，精简安排表短语、板书或目标")
    if report["last"]<3:
        checks.append("教案纸内容不足两页，核对环节和间距")
    if report.get("split"):
        checks.append("有跨页的超长环节，请拆成两段")
    if report.get("gaps"):
        checks.append("可能有空白页，请核对分页")
    if report.get("sparse"):
        checks.append("留白较多，请查看第"+",".join(map(str,report["sparse"]))+"页")
    print("待复核："+"；".join(checks) if checks else "首页、教案纸起页、主体页数已核对。")


def apply_edits(doc, path):
    """Apply a short list of unambiguous wording changes to existing cells."""
    edits=json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(edits,list) and edits,"修改清单应为非空数组")
    for item in edits:
        t,r,c=item["cell"]
        require(all(type(x) is int and x>0 for x in (t,r,c)) and t in (1,2,3,5),
                "请给出从1开始的表号、行号和列号")
        table=doc.tables[t-1]
        require(r<=len(table.rows) and c<=len(table.columns) and not (t in (2,5) and r==1),
                "请核对单元格，表头不可改")
        old=item["before"]
        new=clean(item["after"])
        require(isinstance(old,str) and old.strip() and new and "\n" not in new,"请逐段调整正文")
        cell=table.cell(r-1,c-1)
        runs=[run for p in cell.paragraphs for run in p.runs if old in run.text]
        require(cell.text.count(old)==1 and len(runs)==1,
                f"表{t}第{r}行第{c}列未找到唯一原文，或原文跨格式，请缩短匹配文字")
        run=runs[0]
        require(not run._r.xpath(".//w:drawing|.//w:object|.//w:fldChar|.//w:pict"),"请保留原有对象")
        run.text=run.text.replace(old,new,1)


def main():
    ap=argparse.ArgumentParser(description="生成学校教案 Word，默认快速模式")
    ap.add_argument("source",type=Path,help="内容 JSON，或待精修的学校教案 DOCX")
    ap.add_argument("output",type=Path,help="新建的 DOCX 文件")
    ap.add_argument("--refine",action="store_true",help="复查原生 Word 分页")
    ap.add_argument("--template",type=Path,default=TEMPLATE)
    ap.add_argument("--school",default="南京高等职业技术学校")
    ap.add_argument("--minutes",type=int,help="已有教案的自定义总分钟数")
    ap.add_argument("--edits",type=Path,help="精修已有 Word 时选用的局部改写清单")
    args=ap.parse_args()
    require(not args.edits or (args.refine and args.source.suffix.lower()==".docx"),"--edits 配合已有 Word 和 --refine 使用")
    dest=args.output
    require(dest.suffix.lower()==".docx","输出扩展名应为 .docx")
    require(not dest.exists() and not dest.is_symlink(),"输出已存在，请换一个新文件名")
    require(dest.parent.is_dir(),"请选择已存在的输出文件夹")
    if args.source.suffix.lower()==".docx":
        require(args.refine,"已有学校教案请使用 --refine 并另存")
        doc=Document(str(args.source))
        structure(doc)
        require(len(doc.tables[1].rows)==len(doc.tables[4].rows),"请核对两表环节行数")
        if args.edits:
            apply_edits(doc,args.edits)
        layout(doc)
        minutes=args.minutes
    else:
        data=json.loads(args.source.read_text(encoding="utf-8-sig"))
        minutes=check_data(data)
        doc=build(data,args.template)
    blank=not doc.tables[0].cell(2,0).text.strip()
    with tempfile.TemporaryDirectory(prefix="lesson-") as work:
        tmp=Path(work)/"lesson.docx"
        doc.save(str(tmp))
        verify(tmp,minutes,args.school,blank)
        if args.refine:
            refine(doc,tmp)
        content=tmp.read_bytes()
        with dest.open("xb") as out:
            out.write(content)
    print("Word 已保存："+str(dest))


if __name__=="__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        sys.exit("未写入成品："+str(exc))
