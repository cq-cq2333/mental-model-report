# Mental-Model Analysis Skill

**English** | [简体中文](README.md)

> Turns chat logs, diaries and self-accounts into a psychological-structure report, read through a mental-model framework (four quadrants, four composite selves).
> An agent skill for DeepSeek Harness / Claude Code / Codex CLI / Cursor / Cline — anything that can read files and run a shell.

![smoke](https://github.com/cq-cq2333/mental-model-report/actions/workflows/smoke.yml/badge.svg)

---

## Four problems it solves

**1. The material is too big to read.** Three months of private chat is tens of thousands of lines and hundreds of thousands of tokens. Dump it into context once and there is no room left to think. This skill splits reading into *chronological passes*, each ending with the evidence written to a ledger on disk. Context can be lost; the ledger cannot.

**2. The report skeleton depends on the mode.** **A/B individual analysis** uses `references/analysis-template.md` (from 分析模板.docx, revised against the theory workbook): data source → four-quadrant map → four composite selves → imbalance and loop → field interactions → growth paths. **C group analysis** uses the dedicated group skeleton in `references/modes.md` (final version): group basics → core judgment → relationship and structure (roles, dyads and structural evolution folded in) → interaction and loops (P1–P7 defined once) → four worlds (each with content, pattern deformation, position changes and limits) → data boundary; it does not apply the individual four-quadrant/composite-self/imbalance framework to a group, and does not add growth paths by default. The template sets the skeleton; every claim still has to return to evidence.

**3. Confirm first, read to full coverage.** Confirm the file type and scope before analysis. By default, split into message blocks, read every block over multiple passes, and record coverage — only 100% counts as full coverage. Every quote is checked against its surrounding messages; a search hit or a sample is never called a full read.

**4. Reports are read as interactive HTML by default.** Each report ships as a canonical Markdown source plus a self-contained, offline interactive HTML page: an editorial hero, sticky contents with active-section highlighting, quadrant/composite switching, group charts and relationship network, pattern and four-world panels, clickable evidence dialogs, responsive layout, and the data boundary. It is not Markdown dumped into a page, and the interface never replaces evidence. See [`references/html-report.md`](references/html-report.md) and open [`examples/互动报告样例.html`](examples/互动报告样例.html) for a fictional example.

---

## The framework

A four-quadrant model of the self, plus four "composite selves" that pair the quadrants up. It does not type or score anyone; it supplies a coordinate system for one question: **which world did this behaviour grow out of?**

![The four-quadrant model](assets/quadrants.jpg)

The horizontal axis runs along consciousness (subjective world / chaotic world), the vertical axis along existence (real world / shadow world). The four composite selves sit on the axes: each is the joint product of two adjacent quadrants.

### Two axes → four worlds

- **Horizontal · individual / consciousness**: subjective world (reflection, plans, narrative) ↔ chaotic world (instinct, archetype, bodily sensation)
- **Vertical · collective / existence**: real world (public interaction, being judged) ↔ shadow world (solitude, intimates, what you would not disclose)

### Four basic selves

| Q | Name | Worlds | One line |
|---|---|---|---|
| Q1 | presented self | subjective × real | The self confirmed in interaction — genuinely real, but only a part |
| Q2 | blind self | chaotic × real | Automatic programs you do not notice, visible to others |
| Q3 | shadow self | shadow × subjective | Known but withheld; closer to "who you are" than the surface |
| Q4 | sleeping self | chaotic × shadow | Archetype and image, deepest layer; the unmanifested, and the largest room to grow |

### Four composite selves

| Composite | Made of | Core drive |
|---|---|---|
| self | presented + shadow | meaning and identity |
| social self | presented + blind | belonging |
| secret self | shadow + sleeping | safety and defence |
| void self | blind + sleeping | **existential fear** (the bottom-most drive) |

The matrix view puts all four worlds, four basic selves and four composite selves in one table:

![Framework matrix](assets/framework-matrix.png)

### Dynamics

The quadrants keep transforming into each other — repression (presented → shadow), denial (shadow → blind), internalising feedback (blind → presented), emergence (sleeping → presented), deepening repression (shadow → sleeping) and seven more directions. When the traffic is lopsided you get one of four patterns: over-extended presented self (people-pleasing, false self), inflated shadow (rumination, depressive direction), oversized blind self (constant conflict, low empathy), or a ruling sleeping self (driven by impulse, repeating mistakes).

Full definitions — 12 transformations, four imbalances, field comparison table — in [`references/theory.md`](references/theory.md). The original theory workbook is kept at [`references/source/心智模型与交互框架.xlsx`](references/source/心智模型与交互框架.xlsx); the Markdown is a transcription and the workbook prevails.

---

## Three modes

| Mode | Object | Data | Voice | Focus |
|---|---|---|---|---|
| **A · self** | you | self-accounts, diaries, conversations | second person | what can actually change |
| **B · other** | one person | private chat + third-party accounts | third person | structural diagnosis |
| **C · group** | a group / a web of relationships | group chat (+ private chat for contrast) | third person, several people | interaction structure and relational dynamics |

**Self**: the interesting material is not what is said but *how* — where the account stalls, skips, changes key; which events get told three times and which never come up. It has to end at a loop that can be interrupted.

**Other**: read the private chat chronologically first, then the third-party accounts separately, then build a "how they see themselves vs how others see them" table. The bigger the gap, the bigger the blind self.

**Group**: the unit of analysis is the **relationship and the field**, not the person. Build three tables — members (`stats`), interaction (`network`: adjacent-speaker pairs and each person's primary counterpart), topics (working notes/entry only: who starts, who picks up, who ends) — then identify roles (centre / edge / mediator / agitator / information source), examine dyads and triads, and trace recurring interaction patterns and group cycles. Place all of this in the **four worlds** (reality / shadow / subjective / chaos), writing each world separately with its actual content, pattern deformation, position changes and limits. In the final report, roles, dyads and structural evolution are folded into "relationship and structure"; topics are not a separate chapter; patterns are defined once. The individual four-quadrant / composite-self / imbalance framework is not applied to the group as a whole, and growth paths are not added by default; analysing a specific member's quadrants moves to mode B.

Details, including role signatures, dyad analysis and privacy handling: [`references/modes.md`](references/modes.md).

---

## What it is / is not

**Is**: a pre-analysis confirmation and definitions step (`references/scope-confirmation.md`), a full-coverage reading protocol and coverage ledger (`references/full-coverage.md`), a model definition (`references/theory.md`), a required A/B analysis template (`references/analysis-template.md`), a dedicated C group-chat skeleton (`references/modes.md`), dependency-free scripts (`corpus.py`, `coverage.py`, `jsonl_chat.py`, `docx2txt.py`), and a writing quality bar.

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

## Getting the material out of WeChat

This skill reads and analyses — it does not extract data from WeChat. Two compatible exporters:

| Tool | What it does | Best for |
|---|---|---|
| [wechat-history-skill](https://github.com/cq-cq2333/wechat-history-skill) | Read-only WeChat 4.x access for agents: key recovery, SQLCipher decryption, sessions / history / search as JSON | an agent that fetches the data itself |
| [WeChatDataAnalysis](https://github.com/LifeArchiveProject/WeChatDataAnalysis) | WeChat 4.x database decryption and analysis: live updates, chat and Moments export, annual reports | bulk-exporting records to files first |

Preferred shape: **one line per message, `time speaker: content`** as txt or csv — that is what `stats` and `network` parse. Structured JSONL exports (such as wechat-history output) use `scripts/jsonl_chat.py`; docx works after `docx2txt.py`. When JSONL and TXT hold the same messages, pick one as the canonical source and treat the other as a reading view — never count both.

Privacy: both tools decrypt locally, nothing leaves the machine — but the plaintext is sensitive. Clean up intermediate files and anonymise before sharing any report.

---

## Quick start

```bash
# 1. put the material in place; inventory only (no close reading yet)
python scripts/corpus.py scan 素材/alex/
# or: python scripts/jsonl_chat.py overview 全部消息.jsonl

# 2. show the user the confirmation card (file type / object / scope / method / cost);
#    after confirmation write 分析确认单.md + 分析口径.md

# 3. default full coverage: block, read, write the ledger, mark the coverage
python scripts/corpus.py chunk 素材/alex/chat.txt --from 2025-11-01 --to 2025-11-30 --count 200
python scripts/coverage.py init 覆盖台账.csv
python scripts/coverage.py add 覆盖台账.csv --id B001 --start 1 --end 200 --chars 6000
python scripts/coverage.py mark 覆盖台账.csv B001 done

# 4. context before evidence (never quote a search hit alone)
python scripts/corpus.py context 素材/alex/chat.txt --line 42 --before 10 --after 10
python scripts/jsonl_chat.py context 全部消息.jsonl --seq 450338 --before 10 --after 10

# 5. refuse to say "full coverage" until this passes
python scripts/coverage.py check 覆盖台账.csv --total 240 --require-full

# 6. write the report by mode: A/B → references/analysis-template.md; C group → the C group skeleton in references/modes.md
#    and append the data-boundary section (actual coverage, what was not read, weakest quadrant for A/B / weakest field or evidence face for C)

# 7. generate the interactive HTML per references/html-report.md, using a _html_build/ builder
#    output a same-stem .html: single-file, self-contained, offline; never hand-edit the final HTML
python scripts/html_audit.py 产出/分析_alex_2026-01-01.html
```

Fields, block planning and the context rules: [`references/full-coverage.md`](references/full-coverage.md); confirmation card and definitions: [`references/scope-confirmation.md`](references/scope-confirmation.md); A/B skeleton: [`references/analysis-template.md`](references/analysis-template.md); C group skeleton: [`references/modes.md`](references/modes.md).

---

## Commands

| Command | Purpose |
|---|---|
| `scan` | file list: lines / encoding / date range / first line |
| `chunk` | bounded read; `--from/--to` slice by date, `--stride N` only for sampling mode (does **not** count as full coverage) |
| `context --line` | read the lines around a given line — required for quote verification |
| `sample` | evenly spaced samples across a whole file (sampling mode) |
| `search` | keyword hits with context (locate only; follow every hit with `context`) |
| `stats` | speaker counts, date span, message-length distribution |
| `network` | group interaction: adjacent-speaker pairs, each person's primary counterpart |
| `outline` | markdown headings or date separators |
| `coverage.py` | full-coverage ledger and check (init/add/mark/next/check) |
| `jsonl_chat.py` | structured chat JSONL: overview/chunk/search/context/seq |
| `docx2txt.py` | docx → markdown, merged-cell tables handled |
| `html_audit.py` | static audit for the interactive HTML: self-contained resources, TOC, evidence dialog, responsive CSS, placeholders |

Every command shares an output budget (8000 chars by default) and truncates with a hint on how to continue. Keep each output just below the host's truncation threshold (DSH clips around 8192 chars); a 1M-token context still does not let you fit the whole corpus at once.

---

## Reading workflow

```
inventory only (scan / overview)
  → confirmation: file type, object, scope, method, cost → 分析确认单.md
  → definitions (分析口径.md): canonical source, dedupe, units, timezone, coverage, evidence grade
  → default full coverage: message blocks → read → stage state + contextual evidence → 覆盖台账
  → context check: at least 2 messages before/after; whole day for conflict/relationship; search hits must be re-read
  → coverage.py --require-full passes (100%) → classify quadrants → find the tension → name the imbalance → write
  → build the single-file interactive HTML (evidence dialog, charts/switching, responsive) → content + HTML audit
```

Chronological on purpose: the thing this framework explains best is *change* — how the presented self drifts, how the shadow accumulates, how the same loop repeats. Jumping around by keyword yields quotable lines, not a trajectory.

**The ledger is the only memory**: once written to disk you may forget the raw text; no evidence without a ledger row. Without 100% coverage, state the actual percentage — never call it "read through" or "full coverage".

---

## Context capacity

Estimated at 1 char ≈ 1 token, 40 chars per chat line, with 20–30% reserved for the system prompt and writing:

| Context | Material | ≈ chat lines |
|---|---|---|
| 32K | 25k chars | 600 |
| 128K | 100k chars | 2,500 |
| 200K | 160k chars | 4,000 |
| 1M | 800k chars | 20,000 |

Beyond ~60% of those numbers you cannot read it in one go. The default is **multi-pass full coverage over message blocks** (`references/full-coverage.md`): read every block, record the coverage, keep the context, and count only 100% as done. Do not use `--stride` sampling and call it complete. Even a 1M-token context holds roughly 0.8–1M Chinese characters (one full window) — far short of a 27M-character corpus (about two dozen windows).

---

## Layout

```
SKILL.md                      # the skill file agents read
CHANGELOG.md                  # release history
assets/                       # two model diagrams used by the README
references/theory.md          # four worlds, four basic selves, four composite selves, 12 transformations
references/source/心智模型与交互框架.xlsx # original theory workbook (model frame / self / world)
references/analysis-template.md # A/B template: five sections + voice (not for C groups)
references/html-report.md      # default interactive-HTML contract: page, charts, evidence dialog, responsive, QA
references/source/分析模板.docx # revised template (v0.4.1)
references/source/分析模板_原始.docx # original analysis template
references/scope-confirmation.md # confirmation card + definition template
references/full-coverage.md   # multi-pass full coverage, coverage ledger, context rules
references/modes.md           # three modes: self / other / group (interaction); includes the C group-chat skeleton
scripts/corpus.py             # scan / chunk / sample / search / context / stats / outline
scripts/coverage.py           # coverage ledger and coverage-rate check
scripts/jsonl_chat.py         # streaming JSONL reader: overview/chunk/search/context
scripts/docx2txt.py           # docx -> markdown
scripts/html_audit.py         # static audit for the interactive HTML report
examples/                     # fictional chats, ledger with context, coverage sample, interactive HTML sample
```

---

## Design tradeoffs

- **Chronological reading over keyword jumping** — trajectories, not quotes.
- **Ledger before report** — context is lossy, the ledger is not; it also documents what was *not* read.
- **Mode-specific report skeletons** — A/B use a shared five-section personal template; C uses a fused group skeleton (group basics, core judgment, relationship/structure, interaction/loops, four worlds) and does not impose individual quadrants or composite selves on a group. Evidence decides the content; empty sections stay empty (say so).
- **Confirmation before reading, one set of definitions** — duplicate exports otherwise get counted twice, scope drifts, and "scanned" gets confused with "read".
- **Context before evidence** — search hits can be quotes, irony or someone else's words; always read at least two messages on both sides (a whole day for conflict/relationship topics).
- **Full coverage, not one-shot reading** — every message enters a model read block (multi-pass, overlapping context, a coverage ledger proves it); one-shot reading is not promised.
- **HTML by default, as a reading layer** — long reports are easier to navigate as a single-file interactive page; the Markdown source remains canonical, charts rest on checked data, and every citation returns to the ledger. The page must stay self-contained, offline and within the same evidence/diagnosis limits.

---

## License

MIT. Descriptive analysis only; no diagnosis; get consent; keep data local — the scripts never touch the network.
