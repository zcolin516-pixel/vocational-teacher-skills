#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""南京高等职业技术学校《课堂教学设计》格式、空格、空行与分页校验器。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.oxml.ns import qn
except ImportError:
    print("FAIL: 缺少 python-docx 库，请先执行: pip install python-docx")
    sys.exit(2)


FORBIDDEN_WORDS = (
    "原课件",
    "根据你的要求",
    "按用户要求",
    "按你的要求",
    "为保持一致",
    "本文档由AI",
)

# 模板表1固有标签（允许含对齐空格，检查时自动排除这些固定标签本身）
TEMPLATE_T1_LABELS = {
    "授课教师",
    "课  时",
    "课  程",
    "班  级",
    "授课地点",
    "课  题",
    "教学目标",
    "重点",
    "难点",
    "教学准备",
    "课    型",
}
TEMPLATE_PREP_LABELS = ("教  案", "多媒体课件", "教学讲义", "学生工作页", "教  具")
BLANK_DATE_RE = re.compile(r"^授课时间：\s*20\s{2,4}年\s{2,4}月\s{2,4}日\s*第\s{2,4}周\s*星期\s*$")
# 授课时间中允许在 日/周/节 后用单个半角空格分隔“第×周”“星期×”“第×节”
RE_DATE_SEG_SEP = re.compile(r"(?<=[日周节])\s(?=[第星上下])")

# 正文空格检查规则
RE_CJK_SPACE_CJK = re.compile(r"([\u4e00-\u9fff][ \u3000\t]+[\u4e00-\u9fff])")
RE_CN_PUNCT_SPACE = re.compile(
    r"([ \u3000\t]+[，。！？；：、）】》」”]|[，。！？；：、（【《「“][ \u3000\t]+)"
)
RE_NUM_CN_UNIT_SPACE = re.compile(
    r"(\d+[ \t]+(?:分钟|课时|周|页|题|次|步|项|类|组|条|节)|第[ \t]+\d+)"
)
RE_MULTI_SPACE = re.compile(r" {2,}")


def iter_unique_cells(table):
    """按合并单元格左上角去重遍历表格所有单元格，返回 (row_idx, col_idx, cell)。"""
    seen = set()
    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            tc_id = id(cell._tc)
            if tc_id in seen:
                continue
            seen.add(tc_id)
            yield r_idx, c_idx, cell


def check_text_spaces(
    text: str,
    location: str,
    issues: list[str],
    allow_blank_date: bool = False,
    allow_date_sep: bool = False,
):
    """检查单段或单行文本中的脏空格问题。"""
    if not text or not text.strip():
        return
    if allow_blank_date and BLANK_DATE_RE.match(text):
        return

    # 对“教学准备：”等前缀正常拆开，不影响后面内容；“板书设计 / 课后作业 / 工作任务”按行检查
    for line_no, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        loc = f"{location}第{line_no}行" if "\n" in text else location

        if line != line.strip():
            issues.append(f"[空格] {loc} 行首或行尾存在多余空白: {line!r}")
        if "\u3000" in line:
            issues.append(f"[空格] {loc} 存在全角空格: {line!r}")
        if "\t" in line:
            issues.append(f"[空格] {loc} 正文混入制表符 Tab: {line!r}")
        if RE_MULTI_SPACE.search(line):
            issues.append(f"[空格] {loc} 存在连续多个半角空格: {line!r}")

        line_for_cjk = RE_DATE_SEG_SEP.sub("", line) if allow_date_sep else line
        m_cjk = RE_CJK_SPACE_CJK.findall(line_for_cjk)
        if m_cjk:
            issues.append(f"[空格] {loc} 汉字之间误加空格 {m_cjk}: {line[:40]}")

        m_punct = RE_CN_PUNCT_SPACE.findall(line)
        if m_punct:
            issues.append(f"[空格] {loc} 中文标点前后存在多余空格 {m_punct}: {line[:40]}")

        m_unit = RE_NUM_CN_UNIT_SPACE.findall(line)
        if m_unit:
            issues.append(f"[空格] {loc} 数字与中文单位/序号间存在多余空格 {m_unit}: {line[:40]}")


def analyze_cell_empty_lines(cell):
    """统计单元格内段落空行分布情况。"""
    paras = [p.text for p in cell.paragraphs]
    is_empty = [not p.strip() for p in paras]
    total_empty = sum(1 for x in is_empty if x)
    non_empty = len(paras) - total_empty

    leading_empty = 0
    for x in is_empty:
        if x:
            leading_empty += 1
        else:
            break

    trailing_empty = 0
    for x in reversed(is_empty):
        if x:
            trailing_empty += 1
        else:
            break

    # 统计正文中间（非首尾）连续空行最大值
    end_idx = len(is_empty) - trailing_empty
    internal_consec = 0
    cur = 0
    for x in is_empty[leading_empty:end_idx]:
        if x:
            cur += 1
            if cur > internal_consec:
                internal_consec = cur
        else:
            cur = 0

    return {
        "total_paras": len(paras),
        "non_empty": non_empty,
        "total_empty": total_empty,
        "leading_empty": leading_empty,
        "trailing_empty": trailing_empty,
        "internal_consec_empty": internal_consec,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="校验高职教案 DOCX 的模板结构、课时时间、正文空格、环节空行分布与分页标记。"
    )
    parser.add_argument("docx", help="待校验的教案 .docx 路径")
    parser.add_argument("--strict-plan", action="store_true", help="要求完整、逐行对应的教学安排与教案纸")
    parser.add_argument("--minutes", type=int, help="预期总分钟数（默认按表1课时×45计算）")
    parser.add_argument("--allow-blank-meta", action="store_true", help="允许表1中教师/课程/课题留空（检查空白模板时使用）")
    parser.add_argument("--school", default="南京高等职业技术学校", help="学校抬头关键词，传空串 '' 可跳过学校名称检查")
    args = parser.parse_args(argv)

    path = Path(args.docx)
    if not path.is_file():
        print(f"FAIL: 未找到文件: {path}")
        return 2

    doc = Document(str(path))
    issues: list[str] = []
    warnings: list[str] = []

    # 1. 表结构校验
    if len(doc.tables) != 5:
        issues.append(f"[结构] 应包含 5 张主体表格，实际为 {len(doc.tables)} 张。")
    else:
        t1, t2, t3, t4, t5 = doc.tables
        if (len(t1.rows), len(t1.columns)) != (9, 7):
            issues.append(f"[结构] 表 1（基本信息）应为 9×7，实际为 {len(t1.rows)}×{len(t1.columns)}。")
        if len(t2.rows) < 2 or len(t2.columns) != 6:
            issues.append(f"[结构] 表 2（教学安排）列数应为 6 且至少 2 行，实际为 {len(t2.rows)}×{len(t2.columns)}。")
        if (len(t3.rows), len(t3.columns)) != (3, 3):
            issues.append(f"[结构] 表 3（板书与任务）应为 3×3，实际为 {len(t3.rows)}×{len(t3.columns)}。")
        if (len(t4.rows), len(t4.columns)) != (1, 1):
            issues.append(f"[结构] 表 4（课后反思）应为 1×1，实际为 {len(t4.rows)}×{len(t4.columns)}。")
        if len(t5.rows) < 2 or len(t5.columns) != 3:
            issues.append(f"[结构] 表 5（教案纸）列数应为 3 且至少 2 行，实际为 {len(t5.rows)}×{len(t5.columns)}。")

        # 表2与表5环节行数一致性
        if issues:
            print("FAIL: " + "；".join(issues))
            return 1
        t2_active = sum(1 for r in range(1, len(t2.rows)) if any(t2.cell(r, c).text.strip() for c in range(6)))
        t5_active = sum(1 for r in range(1, len(t5.rows)) if any(t5.cell(r, c).text.strip() for c in range(3)))
        if t2_active != t5_active:
            issues.append(f"[结构] 表 2 有效教学环节数（{t2_active}）与表 5 教案纸有效环节数（{t5_active}）不一致。")


    if issues:
        print("FAIL")
        for issue in issues:
            print("- " + issue)
        return 1

    if args.strict_plan:
        if not t1.cell(2, 2).text.strip() or not t1.cell(4, 2).text.strip():
            issues.append("课程和课题均须明确")
        if not re.search(r"[1-9]", t1.cell(2, 1).text):
            issues.append("请明确课时")
        if len(t2.rows) != len(t5.rows):
            issues.append("两表行数不同")
        for n, (br, er) in enumerate(zip(list(t2.rows)[1:],list(t5.rows)[1:]),1):
            short, detail = br.cells, er.cells
            if not all(c.text.strip() for c in list(short)+list(detail)):
                issues.append(f"第{n}个教学环节缺少栏目内容")
            if not re.search(r"[1-9]",short[1].text):
                issues.append(f"第{n}个环节缺少有效分钟数")
            if not er._tr.xpath("./w:trPr/w:cantSplit"):
                issues.append(f"第{n}个环节未启用行内防拆分")

    # 2. 正文标题、分页标记与表头重复属性
    body_paras = [p.text for p in doc.paragraphs]
    body_norm = re.sub(r"\s+", "", "\n".join(body_paras))
    school_norm = re.sub(r"\s+", "", args.school or "")
    must_texts = ["课堂教学设计"]
    if school_norm:
        must_texts.extend([school_norm, f"{school_norm}教学科研部编印"])
    for must in must_texts:
        if must not in body_norm:
            issues.append(f"[结构] 缺少固定标题或落款文字“{must}”。")
    if "时间分配" not in body_norm or "备注" not in body_norm:
        issues.append("[结构] 缺少教案纸底部两条固定填写说明。")

    lesson_heading = next((p for p in doc.paragraphs if "教" in p.text and "案" in p.text and "纸" in p.text), None)
    if lesson_heading is None:
        issues.append("[结构] 缺少“教  案  纸”标题段落。")
    else:
        if lesson_heading.text != "教  案  纸":
            issues.append(f"[格式] “教  案  纸”标题空格不准确，应为字间双半角空格 '教  案  纸'，实际为 {lesson_heading.text!r}。")
        p_pr = lesson_heading._p.pPr
        has_pbb = bool(lesson_heading.paragraph_format.page_break_before) or (
            p_pr is not None and p_pr.find(qn("w:pageBreakBefore")) is not None
        )
        if not has_pbb:
            issues.append("[格式] “教  案  纸”未设置段前分页（pageBreakBefore），无法保证从第 2 页页首开始。")

    if len(doc.tables) == 5:
        t1, t2, t3, t4, t5 = doc.tables

        # 3. 表5表头与续页重复表头
        t5_hdr = [re.sub(r"\s+", "", t5.cell(0, c).text) for c in range(3)]
        if t5_hdr != ["教学内容", "教师活动", "学生活动"]:
            issues.append(f"[格式] 表 5 第 1 行表头应为 ['教学内容', '教师活动', '学生活动']，实际为 {t5_hdr}。")
        tr_pr = t5.rows[0]._tr.find(qn("w:trPr"))
        has_tbl_header = tr_pr is not None and tr_pr.find(qn("w:tblHeader")) is not None
        if not has_tbl_header:
            issues.append("[格式] 表 5 第 1 行未开启跨页重复表头（tblHeader），第 3 页及以上续页将缺少表头。")

        # 4. 表1基本信息检查 & 课时计算（通用化，不写死教师名或固定90分钟）
        teacher_val = t1.cell(2, 0).text.strip()
        hours_raw = t1.cell(2, 1).text.strip()
        course_val = t1.cell(2, 2).text.strip()
        topic_val = t1.cell(4, 2).text.strip()
        if not args.allow_blank_meta:
            if not teacher_val:
                issues.append("[信息] 表 1“授课教师”未填写。")
            if not course_val:
                issues.append("[信息] 表 1“课程”未填写。")
            if not topic_val:
                issues.append("[信息] 表 1“课题”未填写。")

        expected_minutes = args.minutes
        if expected_minutes is None and hours_raw:
            m_hr = re.search(r"(\d+(?:\.\d+)?)", hours_raw)
            if m_hr:
                expected_minutes = int(round(float(m_hr.group(1)) * 45))

        # 核对表2时间分配总和
        t2_stage_mins = []
        for r in range(1, len(t2.rows)):
            tm_txt = t2.cell(r, 1).text.strip()
            if tm_txt:
                m_m = re.search(r"(\d+)\s*(?:分钟|min)?", tm_txt, re.I)
                if m_m:
                    t2_stage_mins.append((r, int(m_m.group(1))))
        if t2_stage_mins and expected_minutes is not None:
            total_min = sum(v for _, v in t2_stage_mins)
            if total_min != expected_minutes:
                issues.append(
                    f"[课时] 表 2 各环节时间合计为 {total_min} 分钟，与预期（{expected_minutes} 分钟，按课时×45分计）不一致。"
                )

        # 核对表5标题里若有分钟数是否与表2一致
        for r in range(1, min(len(t2.rows), len(t5.rows))):
            t2_tm = re.search(r"(\d+)", t2.cell(r, 1).text)
            t5_first = (t5.cell(r, 0).paragraphs[0].text if t5.cell(r, 0).paragraphs else "").strip()
            t5_tm = re.search(r"[（(]\s*(\d+)\s*分钟\s*[）)]", t5_first)
            if t2_tm and t5_tm and int(t2_tm.group(1)) != int(t5_tm.group(1)):
                issues.append(
                    f"[课时] 第 {r} 个环节在表 2 为 {t2_tm.group(1)} 分钟，在表 5 标题写为 {t5_tm.group(1)} 分钟，两者不一致。"
                )

        # 5. 表5字号下限检查（严禁压缩字号到 10pt 以下）
        small_runs = []
        for r in range(1, len(t5.rows)):
            for c in range(3):
                for p in t5.cell(r, c).paragraphs:
                    for run in p.runs:
                        if run.text.strip() and run.font.size and run.font.size.pt < 10.0:
                            small_runs.append((r + 1, c + 1, run.font.size.pt, run.text.strip()[:18]))
        if small_runs:
            sample = small_runs[0]
            issues.append(
                f"[字号] 表 5 教案纸正文字号不得小于 10 pt（发现 {len(small_runs)} 处偏小，如第{sample[0]}行第{sample[1]}列为 {sample[2]}pt: {sample[3]!r}），严禁靠缩字号凑页数。"
            )

        # 6. 课后反思栏留空检查
        t4_text = re.sub(r"\s+", "", t4.cell(0, 0).text)
        if t4_text != "课后反思":
            issues.append("[留白] 表 4“课后反思”栏应保持空白供课后手写/补录，当前包含多余文字。")

        # 7. 内容之间的空格校验
        for r_idx, c_idx, cell in iter_unique_cells(t1):
            txt = cell.text
            if not txt.strip():
                continue
            if r_idx == 0 and c_idx == 0:
                check_text_spaces(
                    txt,
                    "表1第1行(授课时间)",
                    issues,
                    allow_blank_date=True,
                    allow_date_sep=True,
                )
                continue
            if txt in TEMPLATE_T1_LABELS:
                continue
            if c_idx == 6:
                stripped_mark = re.sub(r"^[☑✓✔□☐\s]+", "", txt)
                matched_lbl = next(
                    (lbl for lbl in TEMPLATE_PREP_LABELS if stripped_mark.startswith(lbl)),
                    None,
                )
                if matched_lbl is not None:
                    rest = stripped_mark[len(matched_lbl):]
                    if rest.strip():
                        check_text_spaces(rest.strip(), f"表1第{r_idx+1}行(教学准备勾选)", issues)
                    continue
            check_text_spaces(txt, f"表1第{r_idx+1}行第{c_idx+1}列", issues)

        for tbl_no, tbl in ((2, t2), (3, t3), (5, t5)):
            for r_idx, c_idx, cell in iter_unique_cells(tbl):
                if r_idx == 0 and tbl_no in (2, 5):
                    check_text_spaces(cell.text, f"表{tbl_no}表头第{c_idx+1}列", issues)
                    continue
                check_text_spaces(cell.text, f"表{tbl_no}第{r_idx+1}行第{c_idx+1}列", issues)

        # 8. 表5环节之间空行分布校验
        row_trailing_empties = []
        active_stage_rows = [
            r for r in range(1, len(t5.rows)) if any(t5.cell(r, c).text.strip() for c in range(3))
        ]
        for r in active_stage_rows:
            row_max_trailing = 0
            for c in range(3):
                stats = analyze_cell_empty_lines(t5.cell(r, c))
                if stats["non_empty"] > 0:
                    if stats["leading_empty"] > 0:
                        issues.append(f"[空行] 表5第{r+1}行第{c+1}列开头存在冗余空行（{stats['leading_empty']}行），请删除开头空行。")
                    if stats["internal_consec_empty"] >= 2:
                        issues.append(f"[空行] 表5第{r+1}行第{c+1}列正文中间连续出现 {stats['internal_consec_empty']} 个空行，同环节内部条目间最多留 1 个空行。")
                    if stats["trailing_empty"] >= 4:
                        issues.append(f"[空行] 表5第{r+1}行第{c+1}列末尾连续出现 {stats['trailing_empty']} 个空行（>=4行），请改用调大行距或段距以免大片留白。")
                    if stats["trailing_empty"] > row_max_trailing:
                        row_max_trailing = stats["trailing_empty"]
            row_trailing_empties.append(row_max_trailing)

        if len(row_trailing_empties) >= 2:
            last_empty = row_trailing_empties[-1]
            earlier = row_trailing_empties[:-1]
            if (last_empty >= 2 and max(earlier) == 0) or (last_empty > max(earlier) + 2):
                issues.append(
                    f"[空行] 教案纸最后一个环节（第 {active_stage_rows[-1] + 1} 行）末尾集中堆了 {last_empty} 个空行，而前面环节最多只有 {max(earlier)} 个。"
                    "请将空行或段距均匀分布在各教学环节之间，禁止堆在正文末尾。"
                )

    # 9. 禁用表述与 PPT 页码对照校验
    all_texts = list(doc.paragraphs)
    all_str = "\n".join(p.text for p in all_texts) + "\n" + "\n".join(
        cell.text for tbl in doc.tables for _, _, cell in iter_unique_cells(tbl)
    )
    for word in FORBIDDEN_WORDS:
        if word in all_str:
            issues.append(f"[表述] 教案中不得出现制作说明类字样“{word}”。")
    if re.search(r"(PPT|课件)\s*第?\s*\d+\s*页|见\s*(PPT|课件)", all_str, re.I):
        issues.append("[表述] 教案中不得标注“PPT第×页”“见课件”等页码对照。")

    if issues:
        print("FAIL")
        for it in issues:
            print(f"- {it}")
        for w in warnings:
            print(f"! {w}")
        return 1

    print("PASS: 模板结构、表头重复、字号下限、课时分配、正文空格与环节空行分布校验通过。")
    for w in warnings:
        print(f"! {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
