#!/usr/bin/env python3
"""从结构化 JSON 规格同时生成“学生卷.docx”与“教师答案卷.docx”（黑体标题 + 宋体正文）。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def set_run_font(run, font_name: str, size_pt: float, bold: bool = False) -> None:
    from docx.oxml.ns import qn
    from docx.shared import Pt

    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), font_name)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)


def configure_a4_page(doc) -> None:
    from docx.shared import Mm

    for sec in doc.sections:
        sec.page_width = Mm(210)
        sec.page_height = Mm(297)
        sec.top_margin = Mm(20)
        sec.bottom_margin = Mm(20)
        sec.left_margin = Mm(20)
        sec.right_margin = Mm(20)


def build_paper(spec: dict, include_answers: bool, output_path: Path) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    doc = Document()
    configure_a4_page(doc)

    title = spec.get("title", "课程测验")
    subtitle = spec.get("subtitle", "")
    suffix_title = "（教师答案与评分标准）" if include_answers else ""

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4)
    set_run_font(p_title.add_run(f"{title}{suffix_title}"), "SimHei", 16, bold=True)

    if subtitle or spec.get("duration") or spec.get("total_score"):
        meta_parts = []
        if subtitle:
            meta_parts.append(subtitle)
        if spec.get("total_score"):
            meta_parts.append(f"满分：{spec['total_score']}分")
        if spec.get("duration"):
            meta_parts.append(f"时间：{spec['duration']}")
        p_meta = doc.add_paragraph()
        p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_meta.paragraph_format.space_after = Pt(6)
        set_run_font(p_meta.add_run("    ".join(meta_parts)), "SimSun", 10.5)

    if not include_answers and spec.get("student_info_line", True):
        p_info = doc.add_paragraph()
        p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_info.paragraph_format.space_after = Pt(10)
        set_run_font(
            p_info.add_run("班级：____________    学号：____________    姓名：____________    得分：________"),
            "SimSun",
            10.5,
        )

    for sec in spec.get("sections", []):
        p_sec = doc.add_paragraph()
        p_sec.paragraph_format.space_before = Pt(8)
        p_sec.paragraph_format.space_after = Pt(4)
        p_sec.paragraph_format.keep_with_next = True
        set_run_font(p_sec.add_run(sec["heading"]), "SimHei", 12, bold=True)

        for idx, q in enumerate(sec.get("questions", []), start=1):
            p_q = doc.add_paragraph()
            p_q.paragraph_format.space_before = Pt(2)
            p_q.paragraph_format.space_after = Pt(2)
            p_q.paragraph_format.line_spacing = 1.25
            score_tag = f"（{q['score']}分）" if "score" in q else ""
            prompt = q["prompt"]
            prefix = f"{idx}. " if not prompt.lstrip().startswith(f"{idx}.") else ""
            set_run_font(p_q.add_run(f"{prefix}{prompt}{score_tag}"), "SimSun", 10.5)

            for opt in q.get("options", []):
                p_opt = doc.add_paragraph()
                p_opt.paragraph_format.left_indent = Pt(18)
                p_opt.paragraph_format.space_after = Pt(1)
                set_run_font(p_opt.add_run(opt), "SimSun", 10.5)

            blank_lines = int(q.get("blank_lines", 0))
            if not include_answers and blank_lines > 0:
                for _ in range(blank_lines):
                    p_blank = doc.add_paragraph()
                    p_blank.paragraph_format.space_after = Pt(4)
                    set_run_font(p_blank.add_run(" "), "SimSun", 10.5)

            if include_answers:
                ans = q.get("answer", "")
                exp = q.get("explanation", "")
                if ans:
                    p_ans = doc.add_paragraph()
                    p_ans.paragraph_format.left_indent = Pt(14)
                    p_ans.paragraph_format.space_after = Pt(2)
                    set_run_font(p_ans.add_run(f"【答案】{ans}"), "SimSun", 10.5, bold=True)
                if exp:
                    p_exp = doc.add_paragraph()
                    p_exp.paragraph_format.left_indent = Pt(14)
                    p_exp.paragraph_format.space_after = Pt(4)
                    set_run_font(p_exp.add_run(f"【解析与评分要点】{exp}"), "SimSun", 10)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path, help="试题规格 JSON 文件路径")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="输出目录")
    args = parser.parse_args()

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    stem = spec.get("file_stem") or spec.get("title") or "阶段测验"
    student_docx = args.out_dir / f"{stem}_学生卷.docx"
    teacher_docx = args.out_dir / f"{stem}_教师答案卷.docx"
    build_paper(spec, include_answers=False, output_path=student_docx)
    build_paper(spec, include_answers=True, output_path=teacher_docx)
    print(f"已生成：\n- 学生卷：{student_docx}\n- 教师卷：{teacher_docx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
