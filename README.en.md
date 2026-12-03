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

Full definitions — 12 transformations, four imbalances, field comparison table — in [`references/theory.md`](references/theory.md).

---

## Three modes

| Mode | Object | Data | Voice | Focus |
|---|---|---|---|---|
| **A · self** | you | self-accounts, diaries, conversations | second person | what can actually change |
| **B · other** | one person | private chat + third-party accounts | third person | structural diagnosis |
| **C · group** | a group / a web of relationships | group chat (+ private chat for contrast) | third person, several people | interaction structure and relational dynamics |

**Self**: the interesting material is not what is said but *how* — where the account stalls, skips, changes key; which events get told three times and which never come up. It has to end at a loop that can be interrupted.

**Other**: read the private chat chronologically first, then the third-party accounts separately, then build a "how they see themselves vs how others see them" table. The bigger the gap, the bigger the blind self.

**Group**: the unit of analysis is the **relationship**, not the person. Build three tables — members (`stats`), interaction (`network`: adjacent-speaker pairs and each person's primary counterpart), topics (manual) — then identify roles (centre / edge / mediator / agitator / information source), then examine dyads, then compare the same person across group chat, another group, and private chat.

Details, including role signatures, dyad analysis and privacy handling: [`references/modes.md`](references/modes.md).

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

## Getting the material out of WeChat

This skill reads and analyses — it does not extract data from WeChat. Two compatible exporters:

| Tool | What it does | Best for |
|---|---|---|
| [wechat-history-skill](https://github.com/cq-cq2333/wechat-history-skill) | Read-only WeChat 4.x access for agents: key recovery, SQLCipher decryption, sessions / history / search as JSON | an agent that fetches the data itself |
| [WeChatDataAnalysis](https://github.com/LifeArchiveProject/WeChatDataAnalysis) | WeChat 4.x database decryption and analysis: live updates, chat and Moments export, annual reports | bulk-exporting records to files first |

Preferred shape: **one line per message, `time speaker: content`** as txt or csv — that is what `stats` and `network` parse. docx works too after `docx2txt.py`.

Privacy: both tools decrypt locally, nothing leaves the machine — but the plaintext is sensitive. Clean up intermediate files and anonymise before sharing any report.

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
| `network` | group interaction: adjacent-speaker pairs, each person's primary counterpart |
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
CHANGELOG.md                  # release history
assets/                       # two model diagrams used by the README
references/theory.md          # four worlds, four basic selves, four composite selves, 12 transformations
references/modes.md           # three modes: self / other / group (interaction)
references/reading-protocol.md# capacity, chronological passes, ledger, anti-patterns
references/example-structures.md # two historical layouts (optional, not prescribed)
scripts/corpus.py             # scan / chunk / sample / search / stats / outline
scripts/docx2txt.py           # docx -> markdown
examples/                     # fictional private chat + group chat, ledger, excerpt
```

---

## Design tradeoffs

- **Chronological reading over keyword jumping** — trajectories, not quotes.
- **Ledger before report** — context is lossy, the ledger is not; it also documents what was *not* read.
- **No report template** — templates make people stuff material into chapters.

---

## License

MIT. Descriptive analysis only; no diagnosis; get consent; keep data local — the scripts never touch the network.
