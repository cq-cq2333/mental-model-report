#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""corpus.py — 有界语料读取工具，避免聊天记录/长文本把上下文撑爆。

子命令:
  scan     文件清单：行数 / 大小 / 编码 / 时间范围 / 首句
  sample   全文均匀抽样 k 段（摸语感最快的方式）
  search   关键词检索（带上下文窗口，只输出命中的片段）
  chunk    精确分块读取（--start / --count）
  context  看某一行前后的上下文（引文取证用）
  stats    说话人统计、时间分布、消息长度分布
  outline  结构大纲（Markdown 标题 / 日期分隔行）

所有命令共用输出预算（默认 8000 字符，可 --budget 调，但不要超过宿主的工具结果裁剪阈值），超出即截断并提示如何继续。

示例:
  python corpus.py scan 素材/张三
  python corpus.py sample 素材/张三/私聊.txt -k 8
  python corpus.py search 素材/张三 -q "小时候|我妈|转学" -w 2 -m 15
  python corpus.py chunk 素材/张三/私聊.txt --start 1200 --count 200
  python corpus.py context 素材/张三/私聊.txt --line 1250 --before 15 --after 15
  python corpus.py stats 素材/张三/私聊.txt
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

TEXT_EXT = {".txt", ".md", ".csv", ".tsv", ".log", ".json", ".jsonl", ".html", ".htm", ".srt", ".py"}
BINARY_HINT = {".docx": "docx，先跑 docx2txt.py", ".pdf": "pdf，先转文本", ".xlsx": "xlsx，先导出 csv"}
MAX_FILE_MB = 80

DATE_RE = re.compile(r"(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})")
TS_PREFIX_RE = re.compile(r"^[\[\(]?\s*\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}[^0-9]{0,3}\d{1,2}:\d{2}(?::\d{2})?\s*[\]\)]?\s*")
SPEAKER_RE = re.compile(r"^([^\s:：\]\)】]{1,20})[:：]\s*(.*)$")


# --------------------------------------------------------------------------- #
# 输出控制
# --------------------------------------------------------------------------- #
class Out:
    """带预算的 stdout 包装：超预算就停，并提示怎么继续。"""

    def __init__(self, budget: int):
        self.budget = budget
        self.used = 0
        self.cut = False

    def __call__(self, text: str = "") -> bool:
        if self.cut:
            return False
        chunk = text if text.endswith("\n") else text + "\n"
        if self.used + len(chunk) > self.budget:
            room = self.budget - self.used
            if room > 120:
                sys.stdout.write(chunk[:room] + "\n…[输出预算用尽，已截断]\n")
            self.cut = True
            return False
        sys.stdout.write(chunk)
        self.used += len(chunk)
        return True

    def truncated_note(self, hint: str) -> None:
        if self.cut:
            sys.stdout.write(f"\n[内容过多] {hint}\n")


def setup_stdout() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass


# --------------------------------------------------------------------------- #
# 读取
# --------------------------------------------------------------------------- #
def read_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    if len(raw) > MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"文件超过 {MAX_FILE_MB}MB，请先拆分：{path.name}")
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16"), "utf-16"
    if raw.count(b"\x00") > max(4, len(raw) // 100):
        try:
            return raw.decode("utf-16"), "utf-16"
        except UnicodeDecodeError:
            pass
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig"), "utf-8-sig"
    for enc in ("utf-8", "gb18030"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace"), "utf-8(有损)"


def split_lines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def date_range(lines: list[str]) -> str:
    dates = []
    for ln in lines:
        for m in DATE_RE.finditer(ln):
            dates.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    if not dates:
        return "-"
    lo, hi = min(dates), max(dates)
    return f"{lo[0]:04d}-{lo[1]:02d}-{lo[2]:02d}~{hi[0]:04d}-{hi[1]:02d}-{hi[2]:02d}"


def human_mb(n: int) -> str:
    if n < 1024:
        return f"{n}B"
    if n < 1024 * 1024:
        return f"{n / 1024:.0f}KB"
    return f"{n / 1024 / 1024:.1f}MB"


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            files.extend(sorted(x for x in p.rglob("*") if x.is_file() and not x.name.startswith(".")))
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(f"路径不存在：{raw}")
    return files


# --------------------------------------------------------------------------- #
# 子命令
# --------------------------------------------------------------------------- #
def cmd_scan(args, out: Out) -> None:
    files = collect(args.paths)
    shown = files[: args.max_files]
    out(f"# 扫描 {len(files)} 个文件" + (f"（只显示前 {args.max_files} 个）" if len(files) > args.max_files else ""))

    total_lines = 0
    for i, f in enumerate(shown, 1):
        suffix = f.suffix.lower()
        size = f.stat().st_size
        if suffix in TEXT_EXT:
            try:
                text, enc = read_text(f)
            except Exception as exc:  # noqa: BLE001
                out(f"[{i}] {f.name}  !! 读取失败：{exc}")
                continue
            lines = split_lines(text)
            nonempty = sum(1 for ln in lines if ln.strip())
            total_lines += nonempty
            preview = next((ln.strip() for ln in lines if ln.strip()), "")[:70]
            out(f"[{i}] {f.name} | {nonempty:,} 行 | {human_mb(size)} | {enc} | {date_range(lines)}")
            out(f"    {preview}")
        else:
            hint = BINARY_HINT.get(suffix, "非文本，先转格式")
            out(f"[{i}] {f.name} | {human_mb(size)} | 二进制：{hint}")

    out(f"\n合计（已扫描部分）{total_lines:,} 行。下一步：`sample` 摸语感，或 `search` 直接找证据。")


def cmd_sample(args, out: Out) -> None:
    f = Path(args.file)
    text, enc = read_text(f)
    lines = split_lines(text)
    n = len(lines)
    k = max(1, min(args.k, n))
    span = max(1, args.span)
    out(f"# 抽样 {f.name} | 共 {n:,} 行 | {enc} | {date_range(lines)} | {k} 段 × {span} 行")

    if k == 1:
        starts = [0]
    else:
        starts = [int(i * max(0, n - span) / (k - 1)) for i in range(k)]

    shown = 0
    for s in starts:
        block = [(j, lines[j].strip()) for j in range(s, min(n, s + span)) if lines[j].strip()]
        if not block:
            continue
        out(f"\n--- 第 {block[0][0] + 1}–{block[-1][0] + 1} 行 ---")
        for j, ln in block:
            out(f"{j + 1:>6}| {ln[: args.max_chars]}")
        shown += 1
    out.truncated_note("减少 -k 或 --max-chars 后重跑。")
    out(f"\n（共显示 {shown} 段）")


def cmd_search(args, out: Out) -> None:
    files = collect(args.paths)
    try:
        pat = re.compile(args.query, re.IGNORECASE if args.ignore_case else 0)
    except re.error as exc:
        raise SystemExit(f"正则有误：{exc}")
    w = max(0, args.window)
    max_hits = max(1, args.max_hits)
    total_hits = 0
    printed = 0

    for f in files:
        if f.suffix.lower() not in TEXT_EXT:
            continue
        try:
            text, _enc = read_text(f)
        except Exception:  # noqa: BLE001
            continue
        lines = split_lines(text)
        last_end = -1
        for i, ln in enumerate(lines):
            if not pat.search(ln):
                continue
            total_hits += 1
            if printed >= max_hits or i <= last_end:
                continue
            lo, hi = max(0, i - w), min(len(lines), i + w + 1)
            out(f"\n{f.name}:{i + 1}")
            for j in range(lo, hi):
                mark = "»" if j == i else " "
                out(f"{mark}{j + 1:>6}| {lines[j].strip()[: args.max_chars]}")
            last_end = hi - 1
            printed += 1

    if total_hits == 0:
        out(f"没有命中：{args.query}")
        return
    out(f"\n共 {total_hits} 处命中，显示 {printed} 处（-m 可调上限，-w 调上下文行数）。")
    out.truncated_note("缩小关键词或降低 -w / -m 后重跑。")


def parse_date(text: str):
    m = DATE_RE.search(text)
    if not m:
        return None
    return tuple(int(g) for g in m.groups())


def find_bounds(lines: list[str], dfrom: tuple | None, dto: tuple | None) -> tuple[int, int]:
    """按日期定位首尾行下标；找不到时退回全文边界。"""
    lo, hi = 0, len(lines) - 1
    if dfrom:
        for i, ln in enumerate(lines):
            d = parse_date(ln)
            if d and d >= dfrom:
                lo = i
                break
    if dto:
        for i in range(len(lines) - 1, -1, -1):
            d = parse_date(lines[i])
            if d and d <= dto:
                hi = i
                break
    return lo, hi


def cmd_chunk(args, out: Out) -> None:
    f = Path(args.file)
    text, enc = read_text(f)
    lines = split_lines(text)
    n = len(lines)

    dfrom = parse_date(args.date_from) if args.date_from else None
    dto = parse_date(args.date_to) if args.date_to else None
    if dfrom and dto and dfrom > dto:
        raise SystemExit("--from 晚于 --to")

    lo, hi = find_bounds(lines, dfrom, dto)
    if args.start and args.start > 1:
        lo = max(lo, args.start - 1)
    if lo > hi:
        raise SystemExit("范围内没有内容（检查日期或 --start）")

    count = max(1, min(args.count, 500))
    stride = max(1, args.stride)
    picked = []
    j = lo
    while j <= hi and len(picked) < count:
        if lines[j].strip():
            picked.append(j)
        j += stride
    if not picked:
        raise SystemExit("范围内没有非空行")

    span = f"第 {picked[0] + 1}–{picked[-1] + 1} 行 / 共 {n:,} 行"
    if dfrom or dto:
        span += f" | 日期 {args.date_from or '开头'}~{args.date_to or '结尾'}"
    if stride > 1:
        span += f" | 每 {stride} 行取 1（时间轴保留、密度降低）"
    out(f"# {f.name} | {span} | {enc}")

    for j in picked:
        if not out(f"{j + 1:>6}| {lines[j][: args.max_chars]}"):
            break
    nxt = picked[-1] + stride
    if nxt <= hi:
        out(f"\n[未完] 下一块：--start {nxt + 1} --count {count}" + (f" --stride {stride}" if stride > 1 else ""))


def extract_speakers(lines: list[str]) -> list[str]:
    """按「时间 说话人: 内容」提取说话人序列；识别不了的行跳过。"""
    seq = []
    for ln in lines:
        body = TS_PREFIX_RE.sub("", ln).strip()
        m = SPEAKER_RE.match(body)
        if m and 1 <= len(m.group(1)) <= 12:
            seq.append(m.group(1))
    return seq


def cmd_network(args, out: Out) -> None:
    """群聊互动强度：相邻发言对 + 每人的首要对话对象。"""
    f = Path(args.file)
    text, enc = read_text(f)
    seq = extract_speakers(split_lines(text))
    if len(seq) < 3:
        raise SystemExit("识别到的说话人序列太短；先确认「姓名: 内容」格式。")

    pairs: Counter = Counter()
    for a, b in zip(seq, seq[1:]):
        if a != b:
            pairs[tuple(sorted((a, b)))] += 1
    total = sum(pairs.values()) or 1

    out(f"# {f.name} | {len(seq):,} 条识别消息 | {len(set(seq))} 位说话人 | {enc}")

    out("\n## 相邻发言对（近似互动强度，非严格回复关系）")
    for (a, b), c in pairs.most_common(args.top):
        bar = "█" * min(20, max(1, round(c / pairs.most_common(1)[0][1] * 20)))
        out(f"  {a} ↔ {b:<10} {c:>5} 次 {c / total * 100:5.1f}%  {bar}")

    strength: Counter = Counter()
    best: dict[str, tuple[str, int]] = {}
    for (a, b), c in pairs.items():
        strength[a] += c
        strength[b] += c
        for x, y in ((a, b), (b, a)):
            if x not in best or c > best[x][1]:
                best[x] = (y, c)

    out("\n## 每人的首要对话对象")
    for name, _ in strength.most_common(args.top):
        partner, c = best.get(name, ("-", 0))
        out(f"  {name:<12} → {partner:<10} {c:>5} 次（总相邻 {strength[name]}）")


def cmd_stats(args, out: Out) -> None:
    f = Path(args.file)
    text, enc = read_text(f)
    lines = [ln for ln in split_lines(text) if ln.strip()]
    n = len(lines)
    lengths = [len(ln) for ln in lines]
    speakers: dict[str, list[int]] = {}
    for ln in lines:
        body = TS_PREFIX_RE.sub("", ln).strip()
        m = SPEAKER_RE.match(body)
        if m:
            name, msg = m.group(1), m.group(2)
            if 1 <= len(name) <= 12:
                st = speakers.setdefault(name, [0, 0])
                st[0] += 1
                st[1] += len(msg)

    out(f"# {f.name} | {n:,} 行非空 | {enc} | {date_range(lines)}")
    out(f"平均行长 {sum(lengths) / n:.0f} 字；最长 {max(lengths)} 字；超 200 字的长消息 {sum(1 for x in lengths if x > 200)} 条")

    if speakers:
        top = sorted(speakers.items(), key=lambda kv: -kv[1][0])[: args.top]
        out(f"\n说话人 {len(speakers)} 位，前 {len(top)} 位（条数 / 总字数）：")
        for name, (cnt, chars) in top:
            out(f"  {name:<12} {cnt:>6} 条   {chars:>8,} 字")
    else:
        out("\n未识别到「说话人: 内容」格式；若是导出文件，先看前 5 行确认格式。")


def cmd_context(args, out: Out) -> None:
    """看某一行前后的上下文（用于回看引文语境；行号 ≠ 消息条数）。"""
    f = Path(args.file)
    text, enc = read_text(f)
    lines = split_lines(text)
    n = len(lines)
    if args.line < 1 or args.line > n:
        raise SystemExit(f"--line 超出范围（1..{n}）")
    center = args.line - 1
    lo = max(0, center - max(0, args.before))
    hi = min(n, center + max(0, args.after) + 1)
    out(f"# {f.name} | 上下文 第 {lo + 1}–{hi} 行（中心 第 {args.line} 行）| 共 {n:,} 行 | {enc}")
    for j in range(lo, hi):
        mark = "→" if j == center else " "
        if not out(f"{mark}{j + 1:>6}| {lines[j][: args.max_chars]}"):
            break
    out("\n提示：多行消息里，行号不等于消息条数。引用前要确认 谁→对谁说→前一条→后一条。")


def cmd_outline(args, out: Out) -> None:
    f = Path(args.file)
    text, enc = read_text(f)
    lines = split_lines(text)

    heads = [(i + 1, ln.strip()) for i, ln in enumerate(lines) if re.match(r"^#{1,6}\s+\S", ln.strip())]
    if len(heads) >= 3:
        out(f"# {f.name} | Markdown 大纲 | {len(heads)} 个标题")
        for ln_no, txt in heads[: args.max]:
            out(f"{ln_no:>6}| {txt[:110]}")
        return

    seps = [
        (i + 1, ln.strip())
        for i, ln in enumerate(lines)
        if re.match(r"^[=\-#*]{3,}", ln.strip()) or re.fullmatch(r"20\d{2}[-/.年]\d{1,2}([-/.月]\d{1,2})?", ln.strip())
    ]
    if seps:
        out(f"# {f.name} | 分隔行大纲 | {len(seps)} 处")
        for ln_no, txt in seps[: args.max]:
            out(f"{ln_no:>6}| {txt[:80]}")
    else:
        out(f"# {f.name} 未识别到结构（{len(lines):,} 行）。改用：sample -k 10 或 stats。")


# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description="有界语料读取工具（防止上下文溢出）")
    ap.add_argument("--budget", type=int, default=8000,
                    help="输出字符预算，默认 8000（低于常见工具结果裁剪阈值 8192）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("scan", help="文件清单")
    p.add_argument("paths", nargs="+")
    p.add_argument("--max-files", type=int, default=200)
    p.set_defaults(func=cmd_scan)

    p = sub.add_parser("sample", help="均匀抽样")
    p.add_argument("file")
    p.add_argument("-k", type=int, default=8, help="抽几段，默认 8")
    p.add_argument("--span", type=int, default=4, help="每段几行，默认 4")
    p.add_argument("--max-chars", type=int, default=200)
    p.set_defaults(func=cmd_sample)

    p = sub.add_parser("search", help="关键词检索")
    p.add_argument("paths", nargs="+")
    p.add_argument("-q", "--query", required=True, help="正则；多个词用 | 连接")
    p.add_argument("-w", "--window", type=int, default=1, help="上下文行数，默认 1")
    p.add_argument("-m", "--max-hits", type=int, default=20)
    p.add_argument("-i", "--ignore-case", action="store_true")
    p.add_argument("--max-chars", type=int, default=200)
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("chunk", help="分块读取（支持按日期、按步长）")
    p.add_argument("file")
    p.add_argument("--start", type=int, default=1, help="起始行（1 起）")
    p.add_argument("--count", type=int, default=200, help="打印行数上限，500 封顶")
    p.add_argument("--stride", type=int, default=1, help="每隔 N 行取 1 行，默认 1（全取）；2 可保留时间轴、密度减半")
    p.add_argument("--from", dest="date_from", help="起始日期 YYYY-MM-DD（按行内时间戳定位，从这天读起）")
    p.add_argument("--to", dest="date_to", help="结束日期 YYYY-MM-DD")
    p.add_argument("--max-chars", type=int, default=500)
    p.set_defaults(func=cmd_chunk)

    p = sub.add_parser("context", help="看某一行前后的上下文（引文取证用）")
    p.add_argument("file")
    p.add_argument("--line", type=int, required=True, help="中心行号（1 起）")
    p.add_argument("--before", type=int, default=10, help="往前看几行，默认 10")
    p.add_argument("--after", type=int, default=10, help="往后看几行，默认 10")
    p.add_argument("--max-chars", type=int, default=500)
    p.set_defaults(func=cmd_context)

    p = sub.add_parser("stats", help="说话人与长度统计")
    p.add_argument("file")
    p.add_argument("--top", type=int, default=15)
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("network", help="群聊互动强度：相邻发言对 / 首要对话对象")
    p.add_argument("file")
    p.add_argument("--top", type=int, default=12)
    p.set_defaults(func=cmd_network)

    p = sub.add_parser("outline", help="结构大纲")
    p.add_argument("file")
    p.add_argument("--max", type=int, default=80)
    p.set_defaults(func=cmd_outline)

    args = ap.parse_args(argv)
    out = Out(args.budget)
    args.func(args, out)


if __name__ == "__main__":
    main()
