#!/usr/bin/env python3
"""校验试卷/练习 DOCX 的字体（黑体+宋体）、学生卷纯净度（无答案泄露/元说明/选做模糊词）及可选 PDF 导出检查。"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ALLOWED_FONTS = {"SimHei", "黑体", "SimSun", "宋体", "NSimSun", "新宋体", "Times New Roman", "Cambria Math"}
META_FORBIDDEN = [
    "本文由AI生成",
    "由 AI 生成",
    "根据你的要求",
    "本卷依据",
    "注意事项说明",
    "仅作练习参考",
    "三选一",
    "任选其一",
    "选做一题",
]
ANSWER_LEAKS = ["【答案】", "参考答案", "【解析】", "评分标准", "采分点"]


def check_docx(path: Path, mode: str) -> list[str]:
    from docx import Document

    doc = Document(str(path))
    issues: list[str] = []
    bad_fonts: set[str] = set()
    chunks: list[str] = []

    def inspect_para(p):
        if p.text.strip():
            chunks.append(p.text)
        for run in p.runs:
            if not run.text.strip():
                continue
            fname = run.font.name
            if fname and fname not in ALLOWED_FONTS:
                bad_fonts.add(fname)

    for p in doc.paragraphs:
        inspect_para(p)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    inspect_para(p)

    full_text = "\n".join(chunks)
    if not full_text.strip():
        issues.append("[内容] 文档正文中没有检测到有效文本。")

    if bad_fonts:
        issues.append(f"[字体] 检测到非规范字体 {sorted(bad_fonts)}；请统一为黑体（标题）与宋体（正文）。")

    for bad in META_FORBIDDEN:
        if bad in full_text:
            issues.append(f"[表述] 检测到禁用元说明或模糊选做词：{bad!r}")

    if mode == "student":
        for leak in ANSWER_LEAKS:
            if leak in full_text:
                issues.append(f"[答案泄露] 学生卷中不得出现 {leak!r}。")

    if re.search(r"[\u4e00-\u9fff] [\u4e00-\u9fff]", full_text):
        issues.append("[空格] 正文中检测到疑似汉字间多余空格，请复核。")

    return issues


def export_pdf(docx_path: Path, pdf_path: Path, use_wps: bool, use_soffice: bool) -> tuple[bool, str]:
    if use_wps:
        script = (
            "import sys\n"
            "import win32com.client\n"
            "app = win32com.client.Dispatch('KWPS.Application')\n"
            "app.Visible = False\n"
            "app.DisplayAlerts = False\n"
            "doc = app.Documents.Open(sys.argv[1], ReadOnly=True)\n"
            "doc.ExportAsFixedFormat(sys.argv[2], 17)\n"
            "doc.Close(False)\n"
            "app.Quit()\n"
        )
        res = subprocess.run([sys.executable, "-c", script, str(docx_path.resolve()), str(pdf_path.resolve())], capture_output=True, text=True)
        if res.returncode == 0 and pdf_path.is_file():
            return True, ""
        return False, res.stderr.strip() or "WPS 导出失败"
    if use_soffice:
        res = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(pdf_path.parent), str(docx_path)], capture_output=True, text=True)
        if res.returncode == 0 and pdf_path.is_file():
            return True, ""
        return False, res.stderr.strip() or "LibreOffice 导出失败"
    return False, ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="待校验的试卷 .docx 路径")
    parser.add_argument("--mode", choices=["student", "teacher"], default="student", help="检查模式：学生卷默认禁止答案泄露")
    parser.add_argument("--wps", action="store_true", help="同步通过 WPS 导出同名 PDF")
    parser.add_argument("--soffice", action="store_true", help="同步通过 LibreOffice 导出同名 PDF")
    args = parser.parse_args()

    if not args.docx.is_file():
        print(f"未找到文件：{args.docx}", file=sys.stderr)
        return 1

    issues = check_docx(args.docx, args.mode)
    if issues:
        for item in issues:
            print(item, file=sys.stderr)
        return 1

    print(f"PASS（{args.mode}）：字体、纯题表述与空格校验通过：{args.docx}")
    if args.wps or args.soffice:
        pdf_out = args.docx.with_suffix(".pdf")
        ok, err = export_pdf(args.docx, pdf_out, args.wps, args.soffice)
        if ok:
            print(f"已导出 PDF：{pdf_out}")
        else:
            print(f"WARN：PDF 导出未完成（{err}），请在 Word/WPS 中另存为 PDF 核对分页。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
