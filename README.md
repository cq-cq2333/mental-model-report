# 心智模型分析 Skill

[English](README.en.md) | **简体中文**

> 把聊天记录、日记、自述变成一份心智模型视角下的心理结构分析。
> An agent skill for psychological-structure analysis through a mental-model framework.

![smoke](https://github.com/cq-cq2333/mental-model-report/actions/workflows/smoke.yml/badge.svg)

适用于任何能读写文件、能跑 shell 的 agent（DeepSeek Harness / Claude Code / Codex CLI / Cursor / Cline）。

---

## 它解决两个具体问题

**1. 材料太大，读不完。** 一份三个月的私聊动辄几万行、几十万 token，整份塞进上下文就没了分析空间。这个 skill 把「读」拆成：按时间顺序分轮推进 + 每轮把证据落成台账，上下文可以丢，台账不能丢。

**2. 报告别套模板。** 只给理论坐标系和质量线（证据可溯、不贴诊断标签、数据不足就说不足），不为报告预设章节。最有解释力的象限是哪个，报告就从哪个长出来。

---

## 它是什么 / 不是什么

**是**：一套读料协议（`references/reading-protocol.md`）+ 一个模型定义（`references/theory.md`）+ 两个零依赖脚本（分块读取、docx 转换）+ 一份写作质量线。

**不是**：心理诊断工具。不输出人格障碍判断，不替代专业心理咨询。分析他人材料前应取得知情同意。

---

## 安装

### DeepSeek Harness

```bash
git clone https://github.com/cq-cq2333/mental-model-report.git \
  ~/.dsh/skills/mental-model-analysis
```

### Claude Code / Codex CLI / Cursor / Cline

把整个目录放进项目的 skills 目录，或直接放进项目根目录。脚本纯标准库，无需安装依赖。

### 只用 ChatGPT 网页版

不能跑本地脚本，但读法仍然成立：先让它出目录和分段，再逐段读，每段读完立刻把证据落成表格。详见 `references/reading-protocol.md` 第二节。

---

## 快速开始

```bash
# 1. 放材料
mkdir -p 素材/小林 && cp ~/Downloads/聊天记录.txt 素材/小林/

# 2. 先扫，不先读
python scripts/corpus.py scan 素材/小林/

# 3. 按时间顺序，逐段读（一轮一段）
python scripts/corpus.py chunk 素材/小林/聊天记录.txt --from 2025-11-01 --to 2025-11-30 --count 200

# 4. 每读完一段，把证据和「阶段状态」写进 证据台账.md
#    台账模板见 examples/证据台账_样例.md

# 5. 台账足够后写报告（结构自定）
```

---

## 命令速查

| 命令 | 作用 | 典型用法 |
|---|---|---|
| `scan` | 文件清单：行数/编码/时间范围/首句 | `scan 素材/小林/` |
| `chunk` | 分块读取，支持按日期、按步长 | `chunk f.txt --from 2025-11-01 --to 2025-11-30 --count 200` |
| `chunk --stride` | 保留时间轴、降低密度 | `chunk f.txt --count 200 --stride 3` |
| `sample` | 全文均匀抽样 | `sample f.txt -k 8` |
| `search` | 关键词检索（补缺用） | `search 素材/小林/ -q "小时候\|我妈" -w 2 -m 15` |
| `stats` | 说话人条数、时间跨度、消息长度 | `stats f.txt` |
| `outline` | Markdown 标题 / 日期分隔行 | `outline f.md` |
| `docx2txt.py` | docx → Markdown（含合并单元格表格） | `docx2txt.py 材料.docx` |

所有命令共享输出预算（默认 8000 字符），超出自动截断并提示如何继续。材料是 docx 时先跑 `docx2txt.py`。

---

## 核心工作流

```
scan（看清材料形状）
  ↓
按时序推进：切月/切事件 → chunk 逐段读 → 写台账（证据表 + 时间线表）
  ↓
时间线表告诉你「什么时候变了」；证据表告诉你「凭什么这么说」
  ↓
按象限归类 → 找张力 → 定失衡类型 → 写报告（结构自定）
```

**台账是唯一的记忆**：写盘之后允许忘掉原文；没进台账的证据不许进报告。

---

## 上下文容量参考

按 1 字 ≈ 1 token、聊天记录 40 字/行估算，已扣掉 20–30% 给系统提示和写作：

| 上下文 | 可装材料 | 约等于聊天行数 |
|---|---|---|
| 32K | 2.5 万字 | 600 行 |
| 128K | 10 万字 | 2,500 行 |
| 200K | 16 万字 | 4,000 行 |
| 1M | 80 万字 | 20,000 行 |

材料超过表里行数的 60%，就别指望一次读完——按时间分轮，`--stride` 降密度，或让子 agent 按月份分片读、只回报台账行。

---

## 目录结构

```
.
├─ SKILL.md                    # 技能主文件（agent 读这个）
├─ references/
│  ├─ theory.md                # 模型定义：四世界 / 四基础我 / 四复合我 / 12 条转化
│  ├─ reading-protocol.md      # 读料协议：容量表、时序推进、台账、反模式
│  └─ example-structures.md    # 两种历史版式（仅供参考，不是规定）
├─ scripts/
│  ├─ corpus.py                # 扫描 / 分块 / 抽样 / 检索 / 统计
│  └─ docx2txt.py              # docx → Markdown
└─ examples/
   ├─ 样例语料.txt              # 虚构对话，用来试跑
   ├─ 证据台账_样例.md          # 台账长什么样
   └─ 分析节选.md               # 报告片段的语气与密度
```

---

## 设计取舍

**为什么按时间顺序读，而不是按关键词跳读？** 这套模型分析的核心变量之一是变化：形象怎么漂移、隐秘面怎么累积、同一个循环重复了几次。跳读只能拿到金句，拿不到轨迹。

**为什么先写台账再写报告？** 上下文会丢，台账不会。台账同时也是"数据边界"的证据：哪一段没读、哪个象限没证据，一目了然。

**为什么不给报告模板？** 模板会让人把材料硬塞进章节。只保留质量线，让结构从材料里长出来。

---

## 示例

见 `examples/`。样例语料是虚构的，可直接用来跑通流程。

---

## 边界

- 描述性分析，不做诊断，不给病理标签。
- 分析他人材料应取得知情同意；公开分享前请脱敏。
- 所有处理都在本地完成，脚本不联网、不上传。

---

## License

MIT
