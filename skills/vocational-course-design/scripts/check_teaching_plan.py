#!/usr/bin/env python3
"""核对学期授课计划学时闭合，以及学生工作页/讲义是否误含教师元说明。"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

STUDENT_FORBIDDEN = [
    "本文由AI生成",
    "由 AI 生成",
    "原课件",
    "根据你的要求",
    "按要求调整",
    "教材随后指出",
    "本课件依据",
    "本工单依据",
    "供教师备课",
    "教师提示：此处略",
    "不练现场",
    "仅作版式参考",
]


def check_syllabus_md(path: Path, expected_total: float | None) -> list[str]:
    issues: list[str] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    table_rows = [ln.strip() for ln in lines if ln.strip().startswith("|") and ln.strip().endswith("|")]
    if len(table_rows) < 3:
        return [f"[结构] {path.name} 中未找到 Markdown 授课计划表格。"]

    headers = [c.strip() for c in table_rows[0].strip("|").split("|")]
    def find_col(keys, exclude=()):
        for k in keys:
            for i, h in enumerate(headers):
                if i not in exclude and k in h:
                    return i
        return None

    idx_th = find_col(("理论",))
    idx_pr = find_col(("实训", "实践", "理实"))
    used = {x for x in (idx_th, idx_pr) if x is not None}
    idx_sub = find_col(("小计", "总学时", "课时", "学时"), exclude=used)

    sum_sub = 0.0
    row_count = 0
    for r_no, raw in enumerate(table_rows[2:], start=1):
        cells = [c.strip() for c in raw.strip("|").split("|")]
        if len(cells) != len(headers) or all(re.fullmatch(r"[-:\s]+", c or "-") for c in cells):
            continue
        if any("合计" in c or "总计" in c for c in cells):
            continue
        row_count += 1
        def num(idx):
            if idx is None:
                return None
            m = re.search(r"\d+(?:\.\d+)?", cells[idx])
            return float(m.group(0)) if m else 0.0

        th = num(idx_th)
        pr = num(idx_pr)
        sub = num(idx_sub)
        if th is not None and pr is not None and sub is not None:
            if abs((th + pr) - sub) > 1e-6:
                issues.append(f"[学时] 第 {r_no} 行理论({th}) + 实训({pr}) != 小计({sub})。")
        if sub is not None:
            sum_sub += sub

    if row_count == 0:
        issues.append("[结构] 表格未包含有效周次数据行。")
    elif expected_total is not None and abs(sum_sub - expected_total) > 1e-6:
        issues.append(f"[总学时] 全表小计累加为 {sum_sub:g}，与设定总学时 {expected_total:g} 不一致。")
    else:
        print(f"OK 授课计划表格：共 {row_count} 行，累计学时 {sum_sub:g}。")
    return issues


def check_student_doc(path: Path) -> list[str]:
    issues: list[str] = []
    if path.suffix.lower() == ".docx":
        from docx import Document

        doc = Document(str(path))
        chunks = [p.text for p in doc.paragraphs]
        for tbl in doc.tables:
            for row in tbl.rows:
                for cell in row.cells:
                    chunks.append(cell.text)
        text = "\n".join(chunks)
    else:
        text = path.read_text(encoding="utf-8")

    for bad in STUDENT_FORBIDDEN:
        if bad in text:
            issues.append(f"[禁用说明] 学生材料中含有面向教师/制作者的表述：{bad!r}")
    if not issues:
        print(f"OK 学生材料净版检查通过：{path.name}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--syllabus", type=Path, help="Markdown 授课计划文件路径")
    parser.add_argument("--total-hours", type=float, help="预期学期总学时")
    parser.add_argument("--student-doc", type=Path, help="待检查的学生工作页或讲义路径（.md/.txt/.docx）")
    args = parser.parse_args()

    if not args.syllabus and not args.student_doc:
        parser.error("请至少传入 --syllabus 或 --student-doc 之一。")

    issues: list[str] = []
    if args.syllabus:
        if not args.syllabus.is_file():
            issues.append(f"文件不存在：{args.syllabus}")
        else:
            issues.extend(check_syllabus_md(args.syllabus, args.total_hours))
    if args.student_doc:
        if not args.student_doc.is_file():
            issues.append(f"文件不存在：{args.student_doc}")
        else:
            issues.extend(check_student_doc(args.student_doc))

    if issues:
        for item in issues:
            print(item, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
