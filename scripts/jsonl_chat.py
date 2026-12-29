#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jsonl_chat.py — 结构化聊天 JSONL 的有界读取器（纯标准库，流式，不整文件 read）。

适配默认字段（微信导出格式）：
  seq, chat_no, chat, time, sender, text, type_name, base_type
也可用 --fields 改字段名；--me 改「我」的 sender 值。

子命令：
  overview 全量统计：总条数/本人条数/年度/Top 会话/类型分布
  chunk    按会话/日期/发送者筛选并均匀抽样，输出受 budget 限制
  search   关键词检索（只定位；命中后必须用 context 回看上下文）
  context  按 seq（或 chat_no+seq）取前后 N 条同会话消息
  seq      查某个 seq 的完整原文

每次输出都受 --budget 限制（默认 6400 字符，低于 DSH 的 8192 裁剪阈值）。
不要用 read 工具直接打开几百 MB 的 JSONL。

例子：
  python jsonl_chat.py overview 全部消息.jsonl
  python jsonl_chat.py chunk 全部消息.jsonl --chat-no 45 --from 2024-01-01 --to 2024-03-31 --who me --pick 90
  python jsonl_chat.py search 全部消息.jsonl --q "配不上|没考上" --from 2025-01-01 --to 2025-12-31 --hits 20
  python jsonl_chat.py context 全部消息.jsonl --seq 12345 --before 8 --after 8
"""
from __future__ import annotations

import argparse
import json
import re
import sys

FIELDS = {
    "seq": "seq", "chat_no": "chat_no", "chat": "chat", "time": "time",
    "sender": "sender", "text": "text", "type": "type_name",
    "base_type": "base_type", "ts": "ts", "chat_id": "chat_id",
}


def setup():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class Budget:
    def __init__(self, n):
        self.budget = n
        self.used = 0
        self.cut = False

    def __call__(self, line):
        if self.cut:
            return False
        line = line if line.endswith("\n") else line + "\n"
        if self.used + len(line) > self.budget:
            self.cut = True
            return False
        sys.stdout.write(line)
        self.used += len(line)
        return True


def one_line(t, maxlen=None):
    t = (t or "").replace("\r", " ").replace("\n", " ⏎ ")
    t = re.sub(r"\s+", " ", t).strip()
    if maxlen and len(t) > maxlen:
        t = t[: maxlen - 1] + "…"
    return t


def iter_rows(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                yield json.loads(raw)
            except json.JSONDecodeError:
                continue


def get(d, key, fields):
    return d.get(fields[key])


def in_range(t, lo, hi):
    t = t or ""
    lo2 = lo + (" 00:00:00" if len(lo) == 10 else "")
    hi2 = hi + (" 23:59:59" if len(hi) == 10 else "")
    return lo2 <= t <= hi2


def match_who(d, who, me, fields):
    is_me = get(d, "sender", fields) == me
    if who == "me":
        return is_me
    if who == "other":
        return not is_me
    return True


def line_format(d, fields, maxlen=200):
    seq = get(d, "seq", fields)
    t = (get(d, "time", fields) or "")[:16]
    who = "我" if get(d, "sender", fields) == me_global else (get(d, "sender", fields) or "?")
    text = one_line(get(d, "text", fields), maxlen)
    return f"[seq {seq}] [{t}] {who}: {text}"


me_global = "我"


def cmd_overview(args):
    total = 0
    own = 0
    years = {}
    types = {}
    chats = {}
    first = last = None
    for d in iter_rows(args.file):
        t = get(d, "time", args.fields) or ""
        total += 1
        y = t[:4]
        yy = years.setdefault(y, [0, 0])
        yy[0] += 1
        is_me = get(d, "sender", args.fields) == args.me
        if is_me:
            own += 1
            yy[1] += 1
        cno = get(d, "chat_no", args.fields)
        c = chats.setdefault(cno, {"name": get(d, "chat", args.fields) or "", "total": 0, "own": 0})
        c["total"] += 1
        c["own"] += 1 if is_me else 0
        if not first or t < first:
            first = t
        if not last or t > last:
            last = t
        ty = get(d, "type", args.fields) or "?"
        types[ty] = types.get(ty, 0) + 1
    out = Budget(args.budget)
    out(f"# 全量统计（全量扫描，不等于读过）  {args.file}")
    out(f"总条数: {total:,} | 本人({args.me})条数: {own:,} ({own/total*100:.1f}%)" if total else "空文件")
    out(f"时间范围: {first} → {last}")
    out("\n## 年度 总条数 / 本人条数")
    for y in sorted(years):
        out(f"  {y}: {years[y][0]:,} / {years[y][1]:,}")
    out("\n## 类型分布 Top 12")
    for k, v in sorted(types.items(), key=lambda kv: -kv[1])[:12]:
        out(f"  {k}: {v:,}")
    out("\n## 本人发言 Top 15 会话（会话号 / 名称 / 我 / 总）")
    for cno, c in sorted(chats.items(), key=lambda kv: -kv[1]["own"])[:15]:
        out(f"  {cno} / {c['name']} / {c['own']:,} / {c['total']:,}")
    out("\n下一步：先写 分析确认单.md 与 分析口径.md，再做覆盖计划（见 references/full-coverage.md）。")


def cmd_chunk(args):
    lo, hi = args.start, args.end
    rows = []
    for d in iter_rows(args.file):
        if args.chat_no is not None and str(get(d, "chat_no", args.fields)) != str(args.chat_no):
            continue
        t = get(d, "time", args.fields) or ""
        if not in_range(t, lo, hi):
            continue
        if not match_who(d, args.who, args.me, args.fields):
            continue
        if args.textonly:
            bt = get(d, "base_type", args.fields)
            ty = get(d, "type", args.fields)
            if not (str(bt) == "1" or ty in ("文本", "引用回复")):
                continue
        rows.append(d)
    total = len(rows)
    if args.pick and total > args.pick:
        step = (total - 1) / (args.pick - 1) if args.pick > 1 else total
        rows = [rows[round(i * step)] for i in range(args.pick)]
    out = Budget(args.budget)
    out(f"# chat={args.chat_no} | {lo}~{hi} | who={args.who} | total={total} shown={len(rows)} | seq 可回看上下文")
    shown = 0
    for d in rows:
        if not out(line_format(d, args.fields, args.maxlen)):
            break
        shown += 1
    out(f"[END shown {shown} rows of total {total} | budget {args.budget}]")
    out("提醒：这是抽样/上下文读取，不是全覆盖本身；覆盖必须记进覆盖台账。")


def cmd_search(args):
    pat = re.compile(args.q)
    out = Budget(args.budget)
    hits = 0
    for d in iter_rows(args.file):
        t = get(d, "time", args.fields) or ""
        if not in_range(t, args.start, args.end):
            continue
        if args.chat and get(d, "chat_no", args.fields) not in args.chat:
            continue
        if not match_who(d, args.who, args.me, args.fields):
            continue
        text = get(d, "text", args.fields) or ""
        if not pat.search(text):
            continue
        hits += 1
        if hits > args.hits:
            break
        if not out(line_format(d, args.fields, args.maxlen)):
            hits -= 1
            break
    out(f"[END hits shown={hits} | 搜索只是定位；必须用 context --seq <seq> 回看前后文后再引用]")
    if hits > args.hits:
        out("达到 --hits 上限。缩小范围或增加 --hits。")


def cmd_context(args):
    target = None
    for d in iter_rows(args.file):
        if str(get(d, "seq", args.fields)) == str(args.seq):
            target = d
            break
    if target is None:
        sys.exit(f"找不到 seq={args.seq}")
    chat_no = get(target, "chat_no", args.fields)
    seq_i = int(get(target, "seq", args.fields))
    a, b = seq_i - max(0, args.before), seq_i + max(0, args.after)
    block = []
    for d in iter_rows(args.file):
        if get(d, "chat_no", args.fields) != chat_no:
            continue
        try:
            s = int(get(d, "seq", args.fields))
        except (TypeError, ValueError):
            continue
        if a <= s <= b:
            block.append(d)
    block.sort(key=lambda d: (get(d, "time", args.fields) or "", get(d, "seq", args.fields)))
    out = Budget(args.budget)
    out(f"# context seq={args.seq} | chat_no={chat_no} | 窗口 {a}..{b} | 共 {len(block)} 条 | 中心标记 →")
    for d in block:
        mark = "→" if str(get(d, "seq", args.fields)) == str(args.seq) else " "
        out(mark + line_format(d, args.fields, args.maxlen))
    out("提醒：确认 谁→对谁说→在回应什么→下一句。孤立一句不能当证据。")


def cmd_seq(args):
    for d in iter_rows(args.file):
        if str(get(d, "seq", args.fields)) == str(args.seq):
            print(json.dumps(d, ensure_ascii=False, indent=2))
            return
    sys.exit(f"找不到 seq={args.seq}")


def main(argv=None):
    setup()
    global me_global
    ap = argparse.ArgumentParser(description="结构化聊天 JSONL 有界读取器（默认微信导出字段）")
    ap.add_argument("--me", default="我", help="代表本人的 sender 值，默认「我」")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("file")
        p.add_argument("--budget", type=int, default=6400)
        p.add_argument("--me", dest="me", default=argparse.SUPPRESS)
        p.add_argument("--fields", default=None,
                       help='改字段名的 JSON，如 \'{"time":"create_time"}\'（可选）')

    p = sub.add_parser("overview", help="全量统计（≠读过）")
    common(p)
    p.set_defaults(func=cmd_overview)

    p = sub.add_parser("chunk", help="按会话/日期/发送者筛选并均匀抽样")
    common(p)
    p.add_argument("--chat-no", type=int)
    p.add_argument("--from", dest="start", default="1900-01-01")
    p.add_argument("--to", dest="end", default="2999-12-31")
    p.add_argument("--who", choices=["me", "other", "both"], default="both")
    p.add_argument("--textonly", action="store_true")
    p.add_argument("--pick", type=int, default=0)
    p.add_argument("--maxlen", type=int, default=180)
    p.set_defaults(func=cmd_chunk)

    p = sub.add_parser("search", help="关键词检索（只定位，必须回 context）")
    common(p)
    p.add_argument("--q", required=True)
    p.add_argument("--from", dest="start", default="1900-01-01")
    p.add_argument("--to", dest="end", default="2999-12-31")
    p.add_argument("--who", choices=["me", "other", "both"], default="both")
    p.add_argument("--chat", type=int, nargs="*")
    p.add_argument("--hits", type=int, default=20)
    p.add_argument("--maxlen", type=int, default=200)
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("context", help="按 seq 回看前后 N 条同会话消息")
    common(p)
    p.add_argument("--seq", required=True)
    p.add_argument("--before", type=int, default=10)
    p.add_argument("--after", type=int, default=10)
    p.add_argument("--maxlen", type=int, default=200)
    p.set_defaults(func=cmd_context)

    p = sub.add_parser("seq", help="看一条消息的完整 JSON")
    common(p)
    p.add_argument("--seq", required=True)
    p.set_defaults(func=cmd_seq)

    args = ap.parse_args(argv)
    me_global = getattr(args, "me", "我")
    # 字段名默认；预留 --fields JSON 扩展
    f = dict(FIELDS)
    if getattr(args, "fields", None):
        f.update(json.loads(args.fields))
    args.fields = f
    args.func(args)


if __name__ == "__main__":
    main()
