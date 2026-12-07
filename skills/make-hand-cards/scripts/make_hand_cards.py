# -*- coding: utf-8 -*-
"""讲稿 → 主持人/说课手卡：A6 横 148.5x105mm，A4 横放中间一列，每 105mm 一屏，手风琴折。

首次使用建议先用短稿试跑，确认输出「溢出=0」再批量导出 PDF。

用法:
  python make_hand_cards.py --title 说课提纲 --text a.txt --out out
"""
import argparse
import html
import os
from pathlib import Path
import re

from playwright.sync_api import sync_playwright


def esc(t):
    return html.escape(t)


def build_css(col_w, panel_h, font_pt, lh, pad_x, pad_y, gap):
    box_h = panel_h - 2 * pad_y - gap
    left = (297 - col_w) / 2
    return f"""
@page {{ size: A4 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "SimHei", "黑体", sans-serif; }}
.sheet {{ width: 297mm; height: 210mm; position: relative; page-break-after: always; }}
.sheet:last-child {{ page-break-after: auto; }}
.panel {{ position: absolute; left: {left}mm; width: {col_w}mm; height: {panel_h}mm;
          padding: {pad_y}mm {pad_x}mm; }}
.p1 {{ top: 0; }} .p2 {{ top: {panel_h}mm; }}
.hd {{ font-size: 7pt; color: #b2b2b2; }}
.bd {{ margin-top: 1.2mm; font-size: {font_pt}pt; line-height: {lh}; color: #111;
      height: {box_h}mm; overflow: hidden; white-space: pre-wrap; text-align: justify; }}
.fold {{ position: absolute; left: 0; width: 297mm; top: {panel_h}mm;
        border-top: 0.35mm dashed #c9c9c9; }}
.guide {{ position: absolute; left: {left}mm; width: {col_w}mm; top: 0; height: 210mm;
         border-left: 0.2mm solid #f1f1f1; border-right: 0.2mm solid #f1f1f1; }}
.measure {{ position: absolute; left: -999mm; top: 0; width: {col_w - 2 * pad_x}mm;
           height: {box_h}mm; font-size: {font_pt}pt; line-height: {lh};
           white-space: pre-wrap; visibility: hidden; }}
"""


SPLIT_JS = """
(text) => {
  const m = document.getElementById('m');
  const fits = (s) => { m.textContent = s; return m.scrollHeight <= m.clientHeight + 1; };
  const pages = []; let rest = text;
  while (rest.length) {
    let lo = 1, hi = rest.length, best = 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (fits(rest.slice(0, mid))) { best = mid; lo = mid + 1; } else { hi = mid - 1; }
    }
    let cut = best;
    const winStart = Math.max(0, best - 14);
    const tail = rest.slice(winStart, best);
    const strong = [], weak = [];
    for (let i = 0; i < tail.length; i++) {
      const ch = tail[i];
      if ('。！？'.includes(ch) || ch === String.fromCharCode(10)) strong.push(winStart + i + 1);
      else if ('，：、；'.includes(ch)) weak.push(winStart + i + 1);
    }
    if (strong.length) cut = strong[strong.length - 1];
    else if (weak.length) cut = weak[weak.length - 1];
    pages.push(rest.slice(0, cut));
    rest = rest.slice(cut);
  }
  return pages;
}
"""


def normalize(text):
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    out = []
    for ln in (x.strip() for x in text.split("\n")):
        if not ln:
            if out and out[-1] != "":
                out.append("")
            continue
        out.append(re.sub(r"[ \t]+", " ", ln))
    return "\n".join(out).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True)
    ap.add_argument("--text", required=True, help="utf-8 纯文本讲稿")
    ap.add_argument("--out", default="hand-cards")
    ap.add_argument("--font-pt", type=float, default=15.5)
    ap.add_argument("--col-w", type=float, default=148.5)
    ap.add_argument("--panel-h", type=float, default=105.0)
    ap.add_argument("--pad-x", type=float, default=7.6)
    ap.add_argument("--pad-y", type=float, default=3.2)
    ap.add_argument("--gap", type=float, default=2.5)
    ap.add_argument("--line-height", type=float, default=1.55)
    args = ap.parse_args()

    text = normalize(open(args.text, encoding="utf-8-sig").read())
    if not text:
        raise SystemExit("空稿")

    os.makedirs(args.out, exist_ok=True)
    css = build_css(args.col_w, args.panel_h, args.font_pt, args.line_height,
                    args.pad_x, args.pad_y, args.gap)
    html_path = os.path.join(args.out, f"横卡_{args.title}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(
            '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            f"<title>{esc(args.title)}</title><style>{css}</style></head><body>"
            '<div class="measure" id="m"></div><div id="host"></div></body></html>'
        )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(Path(html_path).resolve().as_uri())
        page.wait_for_timeout(400)
        chunks = page.evaluate(SPLIT_JS, text)
        n = len(chunks)

        sheets = []
        for i in range(0, n, 2):
            cells = []
            for slot, idx in enumerate(range(i, min(i + 2, n)), 1):
                cells.append(
                    f'<div class="panel p{slot}"><div class="hd">{esc(args.title)} · '
                    f"第 {idx + 1} / {n} 张</div>"
                    f'<div class="bd">{esc(chunks[idx])}</div></div>'
                )
            if len(cells) == 1:
                cells.append('<div class="panel p2"></div>')
            sheets.append('<div class="sheet">' + "".join(cells)
                          + '<div class="guide"></div><div class="fold"></div></div>')

        page.evaluate("(h) => { document.getElementById('host').innerHTML = h; }", "".join(sheets))
        page.wait_for_timeout(400)
        over = page.evaluate(
            "[...document.querySelectorAll('.bd')].filter(e => e.scrollHeight > e.clientHeight + 1).length"
        )
        pdf_path = os.path.join(args.out, f"横卡_{args.title}.pdf")
        page.pdf(path=pdf_path, format="A4", landscape=True, print_background=True,
                 margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        browser.close()

    print(f"OK {args.title}: 卡数={n} A4页数={len(sheets)} 溢出={over} -> {pdf_path}")


if __name__ == "__main__":
    main()
