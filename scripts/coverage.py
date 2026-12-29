#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""coverage.py — 全覆盖阅读的覆盖台账与覆盖率校验（纯标准库）。

覆盖台账是一份 CSV：
  block_id,start,end,chars,status,note
- start / end：正式数据源里的稳定消息位次（有 seq 就用 seq；没有就按文件顺序编 1..N，含端点）
- status：pending | reading | done | skipped
- 只有 status=done 的块才计入覆盖率
- 覆盖率 = status=done 的区间并集长度 ÷ --total（范围内消息总数）

例子：
  python coverage.py init 覆盖台账.csv
  python coverage.py add 覆盖台账.csv --id B001 --start 1 --end 300 --chars 5200 --status done
  python coverage.py add 覆盖台账.csv --id B002 --start 301 --end 600 --chars 5100
  python coverage.py mark 覆盖台账.csv B002 done
  python coverage.py next 覆盖台账.csv
  python coverage.py check 覆盖台账.csv --total 1017253 --require-full
"""
from __future__ import annotations

import argparse
import csv
import os
import sys

FIELDS = ["block_id", "start", "end", "chars", "status", "note"]
STATUSES = ("pending", "reading", "done", "skipped")


def _reconf():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r.setdefault("note", "")
        for k in ("start", "end", "chars"):
            try:
                r[k] = int(str(r.get(k, "0")).strip() or 0)
            except ValueError:
                pass
        r["status"] = (r.get("status") or "pending").strip()
    return rows


def save(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


def cmd_init(args):
    if os.path.exists(args.ledger) and not args.force:
        sys.exit(f"已存在，未覆盖：{args.ledger}（要重建请加 --force）")
    save(args.ledger, [])
    print(f"已创建覆盖台账：{args.ledger}")
    print("下一步：给每块 add --id B001 --start 1 --end 300 --chars ...；读完 mark ... done")


def valid_status(s):
    return s in STATUSES


def cmd_add(args):
    rows = load(args.ledger)
    if any(str(r.get("block_id")) == args.id for r in rows):
        sys.exit(f"重复的 block_id：{args.id}")
    if args.start < 1 or args.end < args.start:
        sys.exit("start/end 不合法：start 必须 >=1 且 <= end")
    if not valid_status(args.status):
        sys.exit(f"status 应为 {STATUSES}")
    row = {"block_id": args.id, "start": args.start, "end": args.end,
           "chars": args.chars, "status": args.status, "note": args.note or ""}
    rows.append(row)
    save(args.ledger, rows)
    print(f"已加块 {row['block_id']}: {args.start}..{args.end} ({args.end - args.start + 1} 条) [{args.status}]")


def cmd_mark(args):
    rows = load(args.ledger)
    if not valid_status(args.status):
        sys.exit(f"status 应为 {STATUSES}")
    hit = [r for r in rows if str(r.get("block_id")) == args.block_id]
    if not hit:
        sys.exit(f"找不到 block_id：{args.block_id}")
    for r in hit:
        r["status"] = args.status
        if args.note is not None:
            r["note"] = args.note
    save(args.ledger, rows)
    print(f"{args.block_id} → {args.status}")


def intervals_done(rows):
    out = []
    for r in rows:
        try:
            a, b = int(r["start"]), int(r["end"])
        except Exception:
            continue
        if r.get("status") == "done" and b >= a >= 1:
            out.append((a, b))
    return sorted(out)


def merge(intervals):
    merged = []
    for a, b in sorted(intervals):
        if not merged or a > merged[-1][1] + 1:
            merged.append([a, b])
        else:
            merged[-1][1] = max(merged[-1][1], b)
    return merged


def cmd_check(args):
    rows = load(args.ledger)
    total = args.total
    if total is None:
        sys.exit("请给 --total（确认范围内的消息总数，来自分析口径）")
    complete = intervals_done(rows)
    merged = merge(complete)
    covered = sum(b - a + 1 for a, b in merged)
    raw = sum(b - a + 1 for a, b in complete)
    overlap = raw - covered
    pct = 100.0 * covered / total if total else 0.0

    print("覆盖台账检查")
    print(f"  台账：{args.ledger}")
    print(f"  块数：{len(rows)}（done={sum(1 for r in rows if r.get('status') == 'done')}，"
          f"pending={sum(1 for r in rows if r.get('status') == 'pending')}，"
          f"reading={sum(1 for r in rows if r.get('status') == 'reading')}）")
    print(f"  范围总量：{total:,}")
    print(f"  已覆盖（区间并集）：{covered:,}")
    print(f"  覆盖率：{pct:.3f}%")
    if overlap:
        print(f"  注意：done 区间重叠 {overlap:,} 条（重叠部分只算一次、用于上下文回看，不重复计入覆盖）")
    out_of_range = [(a, b) for a, b in complete if b > total]
    if out_of_range:
        print(f"  错误：{len(out_of_range)} 个 done 块越界（end > total）：{out_of_range[:5]}")

    missing = []
    cur = 1
    for a, b in merged:
        if a > cur:
            missing.append((cur, a - 1))
        cur = max(cur, b + 1)
    if cur <= total:
        missing.append((cur, total))
    if missing:
        m = sum(b - a + 1 for a, b in missing)
        print(f"  未覆盖：{m:,} 条，缺口 {len(missing)} 段（最多显示前 20 段）")
        for a, b in missing[:20]:
            print(f"    [{a}..{b}]  ({b - a + 1:,} 条)")
        if len(missing) > 20:
            print("    …")
    else:
        print("  未覆盖：0 条")
    bad = [r.get("block_id") for r in rows if r.get("status") == "skipped"]
    if bad:
        print(f"  skipped 块：{len(bad)}（未计入覆盖）")

    full = covered == total and not out_of_range
    print("结论：" + ("✅ 全覆盖 100%" if full else "⚠️ 未达到全覆盖"))
    if args.require_full and not full:
        sys.exit(1)


def cmd_next(args):
    rows = load(args.ledger)
    for r in rows:
        if r.get("status") in ("pending", "reading"):
            print(f"{r.get('block_id')}: start={r.get('start')} end={r.get('end')} [{r.get('status')}] {r.get('note','')}")
            return
    print("没有 pending / reading 块（用 check 看是否真的满覆盖）")


def main(argv=None):
    _reconf()
    ap = argparse.ArgumentParser(description="全覆盖阅读的覆盖台账 / 覆盖率校验")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="建覆盖台账 CSV")
    p.add_argument("ledger")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add", help="加一个读取块（start/end 为消息位次）")
    p.add_argument("ledger")
    p.add_argument("--id", required=True, dest="id")
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--chars", type=int, default=0)
    p.add_argument("--status", default="pending")
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("mark", help="改块的状态")
    p.add_argument("ledger")
    p.add_argument("block_id")
    p.add_argument("status")
    p.add_argument("--note", default=None)
    p.set_defaults(func=cmd_mark)

    p = sub.add_parser("check", help="算覆盖率、缺口与重叠")
    p.add_argument("ledger")
    p.add_argument("--total", type=int, required=True)
    p.add_argument("--require-full", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("next", help="看第一个未完成的块")
    p.add_argument("ledger")
    p.set_defaults(func=cmd_next)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
