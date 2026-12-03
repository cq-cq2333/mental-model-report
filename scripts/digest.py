#!/usr/bin/env python3
"""把聊天记录切成模型读得完的块，顺带压掉噪声。只做体积问题，不做分析。

用法:
  python digest.py --in <文件或目录> --out build [--chunk-chars 12000] [--keep-noise]

输出:
  build/index.md      总量、发言人、时间跨度、块清单
  build/part_01.md …  每块一份，带块内时间范围
"""
import argparse
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# 三种常见的导出格式
RE_TS_FIRST = re.compile(r"^(\d{4}[-/]\d{1,2}[-/]\d{1,2})[ T](\d{1,2}:\d{2}(?::\d{2})?)\s+(\S.*)$")
RE_NAME_FIRST = re.compile(r"^(.{1,30}?)\s+(\d{4}[-/]\d{1,2}[-/]\d{1,2})[ T](\d{1,2}:\d{2}(?::\d{2})?)$")
RE_BRACKET = re.compile(r"^\[(.{4,25})\]\s*([^:：]{1,30})[:：]\s*(.*)$")

NOISE_EXACT = {
    "嗯", "嗯嗯", "哦", "哦哦", "好", "好的", "好滴", "收到", "行", "可以", "对", "是的", "在",
    "哈哈", "哈哈哈", "哈哈哈哈", "hhh", "233", "ok", "OK", "1", "?", "？", "...", "。。",
}
SYS_HINTS = ("撤回了一条消息", "加入了群聊", "邀请", "修改群名", "拍了拍", "开启了朋友验证", "红包")


def docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    root = ET.fromstring(xml)
    paras = []
    for p in root.iter(W + "p"):
        paras.append("".join(t.text or "" for t in p.iter(W + "t")))
    return "\n".join(paras)


def read_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return docx_text(path)
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def parse(text: str):
    """→ [(ts, speaker, text)]；认不出格式就按空行切段，speaker 未知。"""
    msgs, cur = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = RE_TS_FIRST.match(line)
        if m:
            cur = [f"{m.group(1)} {m.group(2)}", m.group(3).strip(), ""]
            msgs.append(cur)
            continue
        m = RE_NAME_FIRST.match(line)
        if m:
            cur = [f"{m.group(2)} {m.group(3)}", m.group(1).strip(), ""]
            msgs.append(cur)
            continue
        m = RE_BRACKET.match(line)
        if m:
            cur = [m.group(1), m.group(2).strip(), m.group(3)]
            msgs.append(cur)
            continue
        if cur is None:
            cur = ["", "未知", ""]
            msgs.append(cur)
        cur[2] += ("\n" if cur[2] else "") + line
    out = []
    for ts, sp, txt in msgs:
        txt = txt.strip()
        if txt:
            out.append((ts, sp, txt))
    return out


def is_noise(speaker: str, txt: str) -> bool:
    compact = re.sub(r"\s+", "", txt)
    if not compact:
        return True
    if compact in NOISE_EXACT:
        return True
    if re.fullmatch(r"[\W_]+", compact):  # 只有标点/符号/emoji
        return True
    if all(unicodedata.category(c).startswith(("S", "P", "Z")) for c in compact):
        return True
    if any(h in compact for h in SYS_HINTS) and len(compact) < 40:
        return True
    return False


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", default="build")
    ap.add_argument("--chunk-chars", type=int, default=40000)
    ap.add_argument("--chunk-msgs", type=int, default=1500)
    ap.add_argument("--keep-noise", action="store_true")
    a = ap.parse_args()

    src = Path(a.src)
    files = [src] if src.is_file() else sorted(
        p for p in src.rglob("*") if p.suffix.lower() in {".txt", ".md", ".docx", ".log"}
    )
    if not files:
        print("没找到可读文件（.txt/.md/.docx/.log）", file=sys.stderr)
        return 1

    all_msgs, total, kept = [], 0, 0
    for f in files:
        for ts, sp, txt in parse(read_text(f)):
            total += 1
            if not a.keep_noise and is_noise(sp, txt):
                continue
            kept += 1
            all_msgs.append((f.name, ts, sp, txt))

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("part_*.md"):
        old.unlink()

    chunks, buf, size = [], [], 0
    for row in all_msgs:
        buf.append(row)
        size += len(row[3])
        if size >= a.chunk_chars or len(buf) >= a.chunk_msgs:
            chunks.append(buf)
            buf, size = [], 0
    if buf:
        chunks.append(buf)

    rows = []
    for i, ch in enumerate(chunks, 1):
        name = f"part_{i:02d}.md"
        tss = [r[1] for r in ch if r[1]]
        span = f"{min(tss)} ~ {max(tss)}" if tss else "时间未知"
        lines = [f"# 第 {i} 块（共 {len(chunks)} 块） · {span} · {len(ch)} 条", ""]
        for fn, ts, sp, txt in ch:
            head = f"[{ts}] {sp}" if ts else sp
            lines.append(f"{head}：{txt}")
            lines.append("")
        (out / name).write_text("\n".join(lines), encoding="utf-8")
        chars = sum(len(r[3]) for r in ch)
        rows.append((name, span, len(ch), chars))

    speakers = {}
    for _, _, sp, _ in all_msgs:
        speakers[sp] = speakers.get(sp, 0) + 1
    top = sorted(speakers.items(), key=lambda kv: -kv[1])[:12]
    tss = sorted({r[1] for r in all_msgs if r[1]})

    total_chars = sum(len(r[3]) for r in all_msgs)
    est_tok = int(total_chars / 1.5)

    idx = [
        "# 材料索引", "",
        f"- 源文件：{', '.join(f.name for f in files)}",
        f"- 解析到消息：{total} 条，去噪后保留：{kept} 条（丢弃 {total - kept} 条：纯表情/单词应答/系统提示）",
        f"- 时间跨度：{tss[0] if tss else '未知'} ~ {tss[-1] if tss else '未知'}",
        f"- 正文约 {total_chars} 字（粗估 {est_tok} tokens），切成 {len(chunks)} 块，每块约 {a.chunk_chars} 字", "",
        "## 发言分布", "",
        "| 发言人 | 条数 |",
        "|---|---|",
    ]
    idx += [f"| {sp} | {n} |" for sp, n in top]
    idx += ["", "## 块清单", "", "| 文件 | 时间范围 | 条数 | 字数 |", "|---|---|---|---|"]
    idx += [f"| {n} | {s} | {c} | {w} |" for n, s, c, w in rows]
    idx += ["", "## 读法", "",
            "- 块数 ≤ 3：逐块读完再写报告。",
            "- 块数 > 3：每块交给一个 subagent 读，各返回人物言行要点 + 原话关键句（带日期）+ 反复出现的模式 + 反常点；汇总后再写。",
            "- 不要为了压缩体积改写原话，引文必须逐字。"]
    (out / "index.md").write_text("\n".join(idx), encoding="utf-8")

    print(f"OK: {kept}/{total} 条 → {len(chunks)} 块，输出目录 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
