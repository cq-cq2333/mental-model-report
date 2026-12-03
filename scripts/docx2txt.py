# -*- coding: utf-8 -*-
"""docx -> markdown 提取器（保留标题层级与表格，UTF-8 安全）。

用法：
    python 工具/docx2txt.py 分析模板.docx            # 输出到同名 .md
    python 工具/docx2txt.py a.docx b.docx -o out/     # 多个文件输出到目录
    python 工具/docx2txt.py a.docx --stdout           # 打印到标准输出

表格处理策略：
  * 无合并单元格的规整表格 -> Markdown 表格
  * 含合并单元格的"排版型"表格（Word 常见）-> 每行压成一行纯文本，用 " ｜ " 分隔
    （强转 Markdown 表格会因 gridSpan 产生大量空列，可读性更差）
"""
import argparse
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.table import Table, _Cell
    from docx.text.paragraph import Paragraph
except ImportError:  # pragma: no cover
    sys.exit("缺少 python-docx，请用 DSH 自带 python 运行本脚本。")

HEADING_RE = re.compile(r"^(?:heading|标题)\s*([1-9])$", re.IGNORECASE)
SEP = " ｜ "


def iter_blocks(doc):
    """按文档顺序产出 Paragraph / Table。"""
    body = doc.element.body
    for child in body.iterchildren():
        tag = child.tag.split("}")[-1]
        if tag == "p":
            yield Paragraph(child, doc)
        elif tag == "tbl":
            yield Table(child, doc)


def heading_level(par):
    style = (par.style.name or "") if par.style is not None else ""
    m = HEADING_RE.match(style.strip())
    if m:
        return int(m.group(1))
    if style.strip().lower() in ("title", "标题"):
        return 1
    return 0


def cell_text(cell):
    parts = []
    for p in cell.paragraphs:
        t = p.text.strip()
        if t:
            parts.append(t)
    text = " ".join(parts).replace("|", "\\|").replace("\n", " ")
    return re.sub(r"[ \u3000\u00a0]{2,}", " ", text).strip()


def table_rows(tbl):
    """[(cells, spans)]，按 tc 遍历以正确处理横/纵向合并。"""
    rows = []
    for tr in tbl._tbl.tr_lst:
        cells, spans = [], []
        for tc in tr.tc_lst:
            cells.append(cell_text(_Cell(tc, tbl)))
            spans.append(tc.grid_span or 1)
        if any(c.strip() for c in cells):
            rows.append((cells, spans))
    return rows


def merged_table_to_lines(rows):
    out = []
    for cells, _spans in rows:
        parts = [c for c in cells if c.strip()]
        if not parts:
            continue
        if len(parts) == 1:
            out.extend(["", "**" + parts[0] + "**", ""])
        else:
            out.append(SEP.join(parts))
    return out


def plain_table_to_md(rows):
    grid = [[c for c in cells] for cells, _spans in rows]
    width = max(len(r) for r in grid)
    grid = [r + [""] * (width - len(r)) for r in grid]
    out = ["| " + " | ".join(grid[0]) + " |",
           "|" + "|".join([" --- "] * width) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in grid[1:]]
    out.append("")
    return out


def table_to_md(tbl):
    rows = table_rows(tbl)
    if not rows:
        return []
    if any(any(s > 1 for s in spans) for _, spans in rows):
        return merged_table_to_lines(rows)
    return plain_table_to_md(rows)


def convert(path: Path) -> str:
    doc = Document(str(path))
    lines = []
    blank = True
    for block in iter_blocks(doc):
        if isinstance(block, Table):
            seg = table_to_md(block)
            if seg:
                lines.extend(["", *seg])
                blank = True
            continue
        text = block.text.strip()
        if not text:
            if not blank:
                lines.append("")
                blank = True
            continue
        blank = False
        lvl = heading_level(block)
        style = (block.style.name or "").lower() if block.style is not None else ""
        if lvl:
            lines.append("#" * min(lvl + 1, 6) + " " + text)
        elif style.startswith("list"):
            lines.append("- " + text)
        else:
            lines.append(text)

    out, prev_blank = [], True
    for ln in lines:
        if ln == "" and prev_blank:
            continue
        out.append(ln)
        prev_blank = ln == ""
    return "\n".join(out).strip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="docx -> markdown 提取器")
    ap.add_argument("files", nargs="+", help="一个或多个 .docx 文件")
    ap.add_argument("-o", "--out", help="输出文件或目录；默认与源文件同名 .md")
    ap.add_argument("--stdout", action="store_true", help="输出到标准输出")
    args = ap.parse_args(argv)

    targets = [Path(f) for f in args.files]
    out_path = Path(args.out) if args.out else None
    multi = len(targets) > 1

    for src in targets:
        if not src.exists():
            print(f"[skip] 不存在：{src}", file=sys.stderr)
            continue
        try:
            md = convert(src)
        except Exception as exc:  # noqa: BLE001
            print(f"[fail] {src.name}: {exc}", file=sys.stderr)
            continue

        if args.stdout:
            print(md, end="")
            continue

        if out_path is None:
            dest = src.with_suffix(".md")
        elif multi or out_path.is_dir() or str(args.out).endswith(("/", "\\")):
            out_path.mkdir(parents=True, exist_ok=True)
            dest = out_path / (src.stem + ".md")
        else:
            dest = out_path
            dest.parent.mkdir(parents=True, exist_ok=True)

        dest.write_text(md, encoding="utf-8")
        print(f"[ok] {src.name} -> {dest}  ({len(md)} chars)")


if __name__ == "__main__":
    main()
