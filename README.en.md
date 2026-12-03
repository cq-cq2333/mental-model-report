# Mental-Model Analysis Skill

**English** | [简体中文](README.md)

> Turns chat logs, diaries and self-accounts into a psychological-structure report, read through a mental-model framework (four quadrants, four composite selves).
> An agent skill for DeepSeek Harness / Claude Code / Codex CLI / Cursor / Cline — anything that can read files and run a shell.

![smoke](https://github.com/cq-cq2333/mental-model-report/actions/workflows/smoke.yml/badge.svg)

---

## Two problems it solves

**1. The material is too big to read.** Three months of private chat is tens of thousands of lines and hundreds of thousands of tokens. Dump it into context once and there is no room left to think. This skill splits reading into *chronological passes*, each ending with the evidence written to a ledger on disk. Context can be lost; the ledger cannot.

**2. Reports should not be poured into a template.** The skill ships the theory and a quality bar (traceable evidence, no diagnostic labels, say "insufficient data" when it is), not a chapter list. Whichever quadrant explains most, the report grows from there.

---

## What it is / is not

**Is**: a reading protocol (`references/reading-protocol.md`), a model definition (`references/theory.md`), two dependency-free scripts (bounded reading, docx conversion), and a writing quality bar.

**Is not**: a diagnostic tool. It never emits personality-disorder labels and does not replace a clinician. Get consent before analysing someone else's messages.

---

## Install

```bash
# DeepSeek Harness
git clone https://github.com/cq-cq2333/mental-model-report.git \
  ~/.dsh/skills/mental-model-analysis

# Claude Code / Codex CLI / Cursor / Cline
# copy the directory into your project's skills folder
```

No third-party dependencies — standard library only.

---

## Quick start

```bash
mkdir -p 素材/alex && cp ~/Downloads/chat.txt 素材/alex/

# 1. scan first, never read blindly
python scripts/corpus.py scan 素材/alex/

# 2. read chronologically, one period per pass
python scripts/corpus.py chunk 素材/alex/chat.txt --from 2025-11-01 --to 2025-11-30 --count 200

# 3. after each pass, write evidence + a one-line "stage state" into 证据台账.md
#    (see examples/证据台账_样例.md)

# 4. write the report once the ledger is saturated — structure is yours
```

---

## Commands

| Command | Purpose |
|---|---|
| `scan` | file list: lines / encoding / date range / first line |
| `chunk` | bounded read; `--from/--to` slice by date, `--stride N` keeps the timeline at lower density |
| `sample` | evenly spaced samples across a whole file |
| `search` | keyword hits with context (a gap-filling tool, not the main read path) |
| `stats` | speaker counts, date span, message-length distribution |
| `outline` | markdown headings or date separators |
| `docx2txt.py` | docx → markdown, merged-cell tables handled |

Every command shares an output budget (8000 chars by default) and truncates with a hint on how to continue.

---

## Reading workflow

```
scan → split by month/event → chunk pass by pass → ledger (evidence + timeline)
     → classify into quadrants → find the tension → name the imbalance → write
```

Chronological on purpose: the thing this framework explains best is *change* — how the presented self drifts, how the shadow accumulates, how the same loop repeats. Jumping around by keyword yields quotable lines, not a trajectory.

---

## Context capacity

Estimated at 1 char ≈ 1 token, 40 chars per chat line, with 20–30% reserved for the system prompt and writing:

| Context | Material | ≈ chat lines |
|---|---|---|
| 32K | 25k chars | 600 |
| 128K | 100k chars | 2,500 |
| 200K | 160k chars | 4,000 |
| 1M | 800k chars | 20,000 |

Beyond ~60% of those numbers, read in passes: `--stride` to lower density, or fan out to sub-agents by month and have them return ledger rows only.

---

## Layout

```
SKILL.md                      # the skill file agents read
references/theory.md          # four worlds, four basic selves, four composite selves, 12 transformations
references/reading-protocol.md# capacity, chronological passes, ledger, anti-patterns
references/example-structures.md # two historical layouts (optional, not prescribed)
scripts/corpus.py             # scan / chunk / sample / search / stats / outline
scripts/docx2txt.py           # docx -> markdown
examples/                     # fictional corpus, ledger, excerpt
```

---

## Design tradeoffs

- **Chronological reading over keyword jumping** — trajectories, not quotes.
- **Ledger before report** — context is lossy, the ledger is not; it also documents what was *not* read.
- **No report template** — templates make people stuff material into chapters.

---

## License

MIT. Descriptive analysis only; no diagnosis; get consent; keep data local — the scripts never touch the network.
