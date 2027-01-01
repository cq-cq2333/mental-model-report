# 心智模型分析 Skill

[English](README.en.md) | **简体中文**

> 把聊天记录、日记、自述变成一份心智模型视角下的心理结构分析。
> An agent skill for psychological-structure analysis through a mental-model framework.

![smoke](https://github.com/cq-cq2333/mental-model-report/actions/workflows/smoke.yml/badge.svg)

适用于任何能读写文件、能跑 shell 的 agent（DeepSeek Harness / Claude Code / Codex CLI / Cursor / Cline）。

---

## 它解决四个具体问题

**1. 材料太大，读不完。** 一份三个月的私聊动辄几万行、几十万 token，整份塞进上下文就没了分析空间。这个 skill 把「读」拆成：按时间顺序分轮推进 + 每轮把证据落成台账，上下文可以丢，台账不能丢。

**2. 报告骨架按模式。** **A/B 个人分析**使用 `references/analysis-template.md`（你提供的《分析模板.docx》，已按《心智模型与交互框架》原文校订）：数据来源说明 → 四象限图谱 → 四个复合我的动力学 → 失衡类型与动力学 → 场域互动 → 成长路径。**C 群聊分析**使用 `references/modes.md` 的群聊专用骨架（最终版）：群基本盘 → 核心判断 → 关系与结构（含角色、dyad、结构演变）→ 互动与循环（P1–P7 只定义一次）→ 四个世界（每节写内容、模式变形、位置变化、限制）→ 数据边界；不套用个人四象限/复合我/失衡类型，也不默认写成长方向。模板定骨架，每个判断仍必须回到证据。

**3. 先确认，默认全覆盖。** 分析前先确认文件类型和范围；默认按消息切块、多轮读完并记覆盖台账，100% 才算全覆盖。每条引文回看上下文，不把搜索命中或抽样说成通读。

**4. 报告默认以互动 HTML 阅读。** 同时交付可核对的 Markdown 底稿与单文件、可离线的互动 HTML：有结构的 hero、目录高亮、四象限/复合我切换、群聊图表与关系网络、模式与四世界切换、可点击的证据弹窗、响应式布局与数据边界。不是把 Markdown 倒进网页，也不是用花哨界面替代证据；具体规范见 [`references/html-report.md`](references/html-report.md)，可打开 [`examples/互动报告样例.html`](examples/互动报告样例.html) 试读。

---

## 理论基础

这套 skill 用的是一套**四象限 + 复合我**的心智模型。它不给人分型打分，只提供一个坐标系，用来回答"这个人的某个行为，是从哪个世界长出来的"。

![心智模型四象限图](assets/quadrants.jpg)

横轴两端是意识维度（主观世界 / 混沌世界），纵轴两端是存在维度（现实世界 / 影子世界）；四个复合我（自我、他我、暗我、漠我）落在轴线上，是相邻两个象限的共同产物。

### 两个轴 → 四个世界

- **横轴 · 个体 / 意识**：主观世界（有意识的反思、计划、叙事）↔ 混沌世界（本能冲动、原型、躯体感受）
- **纵轴 · 群体 / 存在**：现实世界（公开互动、被评价）↔ 影子世界（独处、密友、不愿公开）

### 四个基础我（象限）

| 象限 | 名称 | 世界交叉 | 一句话 |
|---|---|---|---|
| Q1 | 展示我 | 主观 × 现实 | 镜中我，在互动中确认的自己。**表层真实**——是一部分，不是全部 |
| Q2 | 盲点我 | 混沌 × 现实 | 自动运行的程序，被自己忽视，却在互动中显现 |
| Q3 | 阴影我 | 影子 × 主观 | 意识到但不愿公开；比表层更接近"你是谁" |
| Q4 | 沉睡我 | 混沌 × 影子 | 原型与意象，潜意识最深处；**未显化的有**，也是最大的成长空间 |

### 四个复合我

| 复合我 | 组成 | 核心驱动力 |
|---|---|---|
| 自我 | 展示我 + 阴影我 | 意义与同一性 |
| 他我 | 展示我 + 盲点我 | 归属需求 |
| 暗我 | 阴影我 + 沉睡我 | 安全与防御 |
| 漠我 | 盲点我 + 沉睡我 | **存在恐惧**（最底层的原动力） |

矩阵版把四个世界、四个基础我和四个复合我放在同一张表里，适合对照着看：

![心智模型与交互框架（矩阵版）](assets/framework-matrix.png)

### 动力学

象限之间不是静态分区，而是持续转化：压抑（展示 → 阴影）、否认（阴影 → 盲点）、反馈内化（盲点 → 展示）、涌现（沉睡 → 展示）、潜抑深化（阴影 → 沉睡）等十二个方向。转化失衡就有四种典型形态：**展示我过度扩张**（讨好、假我）、**阴影我膨胀**（内耗、抑郁倾向）、**盲点我过大**（频繁冲突、缺乏共情）、**沉睡我主宰**（被冲动控制、重复错误）。

完整定义见 [`references/theory.md`](references/theory.md)——包含 12 条转化机制、四种失衡、场域对照表。原文工作簿保存在 [`references/source/心智模型与交互框架.xlsx`](references/source/心智模型与交互框架.xlsx)，读本是按原文整理的；有出入以原文表为准。

---

## 三种分析模式

| 模式 | 对象 | 数据 | 人称 | 输出重心 |
|---|---|---|---|---|
| **A 自我分析** | 本人 | 自述 / 日记 / 对话 | 第二人称 | 可执行的改变方向 |
| **B 他人分析** | 一个具体的人 | 私聊 + 第三方评价 | 第三人称 | 结构诊断 |
| **C 群聊分析** | 一个群 / 关系网络 | 群聊记录（+ 私聊对照） | 第三人称多人 | 互动结构与关系动力学 |

**自我分析**：重点不在"他说了什么"，而在讲述本身——在哪停顿、跳过、改口，哪些事讲三遍、哪些一次没提。结论必须落到"哪个循环可以打断"。

**他人分析**：先按时序读完私聊，再单独过一遍第三方评价，最后做「自认为 vs 他人观察」对照表。断裂越大，盲点我越大。警惕把"他声称的"当成"他是的"。

**群聊分析**：分析单位是**关系与场域**，不是人。先建三张表——成员表（`stats`）、互动表（`network`，相邻发言对强度 + 每人首要对话对象）、话题表（只作工作底稿/入口：谁发起、谁接、谁终结）；再认角色（中心 / 边缘 / 调解者 / 挑事者 / 信息源）、看关系对与三角；核心是反复出现的互动模式与群动力循环；最后放回**四个世界**（现实/影子/主观/混沌），每个世界分别写实际内容、模式变形、位置变化与观察限制。**最终报告把角色、dyad、结构演变并入「关系与结构」，话题不单列，P 模式只定义一次**；群级不写四象限/复合我/失衡类型，不默认写成长方向；分析某个成员时转 B 模式。

具体做法（含群聊的角色识别表、dyad 分析、隐私处理）见 [`references/modes.md`](references/modes.md)。

---

## 它是什么 / 不是什么

**是**：分析前确认/统一口径（`references/scope-confirmation.md`）+ 全覆盖读料协议与覆盖台账（`references/full-coverage.md`）+ 一个模型定义（`references/theory.md`）+ 一份 A/B 分析模板（`references/analysis-template.md`）+ C 群聊骨架（`references/modes.md`）+ 零依赖脚本（`corpus.py`、`coverage.py`、`jsonl_chat.py`、`docx2txt.py`）+ 一份写作质量线。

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

不能跑本地脚本，但读法仍然成立：先让它出目录和分段，再逐段读，每段读完立刻把证据落成表格。详见 `references/full-coverage.md`。

---

## 配套：先把聊天记录导出来

本 skill 只管"读和分析"，不管从微信里取数据。导出这一步推荐搭配下面两个工具，任选其一：

| 工具 | 说明 | 适合 |
|---|---|---|
| [wechat-history-skill](https://github.com/cq-cq2333/wechat-history-skill) | 只读的微信 4.x 读取 skill：自动取密钥、解密 SQLCipher、按会话 / 历史 / 搜索返回 JSON | 已经在用 agent，想让 agent 自己去读、自己导出 |
| [WeChatDataAnalysis](https://github.com/LifeArchiveProject/WeChatDataAnalysis) | 微信 4.x 数据库解密与分析：实时更新、聊天记录与朋友圈导出、年度总结 | 想先在本地把记录批量导成文件，再交给分析 |

导出格式建议：**每行「时间 说话人: 内容」的 txt 或 csv**——`corpus.py stats` / `network` 就是按这个格式识别说话人的；若是结构化 JSONL（如 wechat-history 导出），用 `scripts/jsonl_chat.py`。docx 导出也没问题，先用 `scripts/docx2txt.py` 转一次。同一批消息同时有 JSONL 和 TXT 时，指定一个为正式源、另一个只作阅读视图，**不重复计数**。

隐私：这两个工具都在本地解密，数据不出机器；但解密后的明文同样敏感——分析完清理中间文件，公开报告前脱敏。

---

## 快速开始

```bash
# 1. 放材料，只做只读盘点（不开始细读）
python scripts/corpus.py scan 素材/小林/
# 或：python scripts/jsonl_chat.py overview 全部消息.jsonl

# 2. 把 scope-confirmation.md 的确认卡给用户：文件类型 / 对象 / 范围 / 读法 / 预计轮次
#   用户确认后写 分析确认单.md + 分析口径.md

# 3. 默认全覆盖：切块、读块、写台账、记覆盖
python scripts/corpus.py chunk 素材/小林/聊天记录.txt --from 2025-11-01 --to 2025-11-30 --count 200
python scripts/coverage.py init 覆盖台账.csv
python scripts/coverage.py add 覆盖台账.csv --id B001 --start 1 --end 200 --chars 6000
python scripts/coverage.py mark 覆盖台账.csv B001 done

# 4. 引文取证：回看上下文（不是只读关键句）
python scripts/corpus.py context 素材/小林/聊天记录.txt --line 42 --before 10 --after 10
python scripts/jsonl_chat.py context 全部消息.jsonl --seq 450338 --before 10 --after 10

# 5. 全覆盖校验：--require-full 通过才写「全覆盖」
python scripts/coverage.py check 覆盖台账.csv --total 240 --require-full

# 6. 按模式写报告：A/B → references/analysis-template.md；C 群聊 → references/modes.md 的 C 群聊专用骨架
#    末尾附数据边界：实际覆盖率、没读什么、最弱象限（C 写最弱场域/证据面）

# 7. 生成互动 HTML：按 references/html-report.md 搭 _html_build/ 并用构建脚本注入模板
#    输出同名 .html，单文件、自包含、可离线；不要手工改最终 HTML
python scripts/html_audit.py 产出/分析_小林_2026-01-01.html
```

台账字段、切块和上下文硬规则见 [`references/full-coverage.md`](references/full-coverage.md)；确认卡与统一口径见 [`references/scope-confirmation.md`](references/scope-confirmation.md)；A/B 骨架见 [`references/analysis-template.md`](references/analysis-template.md)，C 群聊骨架见 [`references/modes.md`](references/modes.md) 的 C 部分；HTML 页面契约、模式对应模块与验收见 [`references/html-report.md`](references/html-report.md)。

---

## 命令速查

| 命令 | 作用 | 典型用法 |
|---|---|---|
| `scan` | 文件清单：行数/编码/时间范围/首句 | `scan 素材/小林/` |
| `chunk` | 分块读取，支持按日期、按步长 | `chunk f.txt --from 2025-11-01 --to 2025-11-30 --count 200` |
| `chunk --stride` | 保留时间轴、降低密度（**只用于抽样模式，不算全覆盖**） | `chunk f.txt --count 200 --stride 3` |
| `context --line` | 看某一行前后上下文（引文取证必用） | `context f.txt --line 42 --before 10 --after 10` |
| `sample` | 全文均匀抽样（抽样模式） | `sample f.txt -k 8` |
| `search` | 关键词检索（只定位，命中后回 `context`） | `search 素材/小林/ -q "小时候\|我妈" -w 2 -m 15` |
| `stats` | 说话人条数、时间跨度、消息长度 | `stats f.txt` |
| `network` | 群聊互动强度：相邻发言对 + 每人首要对话对象 | `network 群聊.txt --top 15` |
| `outline` | Markdown 标题 / 日期分隔行 | `outline f.md` |
| `coverage.py` | 全覆盖台账与覆盖率校验（init/add/mark/next/check） | `coverage.py check 覆盖台账.csv --total 240 --require-full` |
| `jsonl_chat.py` | 结构化聊天 JSONL：overview/chunk/search/context/seq | `jsonl_chat.py context 全部消息.jsonl --seq 123 --before 10 --after 10` |
| `docx2txt.py` | docx → Markdown（含合并单元格表格） | `docx2txt.py 材料.docx` |
| `html_audit.py` | 互动 HTML 静态验收：自包含、目录、证据弹窗、响应式、占位符 | `html_audit.py 报告.html` |

所有命令共享输出预算（默认 8000 字符），超出自动截断并提示如何继续。材料是 docx 时先跑 `docx2txt.py`。工具输出必须略低于宿主的裁剪阈值（DSH 默认约 8192 字符）；1M 上下文不代表一次能塞下全部原文。

---

## 核心工作流

```
只读盘点（scan / overview）
  ↓
分析前确认：文件类型、对象、范围、读法、预计代价 → 分析确认单.md
  ↓
定口径（分析口径.md）：正式源、去重、单位、时区、覆盖定义、证据等级
  ↓
默认全覆盖：切消息块 → 逐块读 → 阶段状态 + 带上下文的证据 → 覆盖台账
  ↓
上下文取证：引文前后各 2 条起；冲突/关系读整天；search 命中必须回看
  ↓
coverage.py --require-full 通过（100%）→ A/B 按 analysis-template 五节 / C 按 modes.md C 骨架分析并写报告
  ↓
按 html-report.md 生成单文件互动 HTML（证据弹窗、图表/切换、响应式）→ 内容 + HTML 审计
```

**台账是唯一的记忆**：写盘之后允许忘掉原文；没进台账的证据不许进报告。**没有 100% 覆盖，只能写实际覆盖率，不能写「通读 / 全覆盖」。**

---

## 上下文容量参考

按 1 字 ≈ 1 token、聊天记录 40 字/行估算，已扣掉 20–30% 给系统提示和写作：

| 上下文 | 可装材料 | 约等于聊天行数 |
|---|---|---|
| 32K | 2.5 万字 | 600 行 |
| 128K | 10 万字 | 2,500 行 |
| 200K | 16 万字 | 4,000 行 |
| 1M | 80 万字 | 20,000 行 |

材料超过表里行数的 60%，就别指望一次读完。默认做法是**按消息切块的多轮全覆盖**（`references/full-coverage.md`）：每块都要读、记覆盖、带上下文，100% 才算读完；不是用 `--stride` 抽样充数。1M 上下文按可支配预算约装 80–100 万字（一个满窗），装不下 2,764 万字这种量级（约二十几个满窗）。

---

## 目录结构

```
.
├─ SKILL.md                    # 技能主文件（agent 读这个）
├─ CHANGELOG.md                # 版本记录
├─ assets/                     # 两张模型图（README 引用）
├─ references/
│  ├─ theory.md                # 按原文整理的模型定义：四世界 / 四基础我 / 四复合我 / 12 条转化
│  ├─ analysis-template.md     # A/B 个人分析模板（必读）：五节结构 + 语言风格；C 不套用
│  ├─ scope-confirmation.md    # 分析前确认卡 + 统一口径模板
│  ├─ full-coverage.md         # 全覆盖多轮读、覆盖台账、上下文取证
│  ├─ html-report.md           # 互动 HTML 报告默认规范：页面、图表、证据弹窗、响应式与验收
│  ├─ modes.md                 # 三种模式：自我 / 他人 / 群聊（互动关系）；C 内含群聊专用骨架
│  └─ source/
│     ├─ 心智模型与交互框架.xlsx # 理论原文工作簿（模型框架 / 自身 / 世界）
│     ├─ 分析模板.docx          # 修订版（按原文校订）
│     └─ 分析模板_原始.docx     # 你提供的最初版本
├─ scripts/
│  ├─ corpus.py                # 扫描 / 分块 / 抽样 / 检索 / context / 统计
│  ├─ coverage.py              # 全覆盖覆盖台账 / 覆盖率校验
│  ├─ jsonl_chat.py            # JSONL 流式读取：overview/chunk/search/context
│  ├─ docx2txt.py              # docx → Markdown
│  └─ html_audit.py            # 互动 HTML 静态验收
└─ examples/
   ├─ 样例语料.txt              # 虚构私聊，用来试跑
   ├─ 群聊样例.txt              # 虚构群聊，用来试跑 network / stats
   ├─ 证据台账_样例.md          # 带「上下文」「证据等级」列的台账样例
   ├─ 覆盖台账_样例.csv         # coverage.py 用的两段全覆盖示例
   └─ 互动报告样例.html         # 虚构样例：四象限切换、证据弹窗、目录与响应式
```

---

## 设计取舍

**为什么按时间顺序读，而不是按关键词跳读？** 这套模型分析的核心变量之一是变化：形象怎么漂移、隐秘面怎么累积、同一个循环重复了几次。跳读只能拿到金句，拿不到轨迹。

**为什么先写台账再写报告？** 上下文会丢，台账不会。台账同时也是"数据边界"的证据：哪一段没读、哪个象限没证据，一目了然。

**为什么报告骨架按模式？** A/B 个人分析使用《分析模板.docx》的五节骨架，并按原文补入四象限的重合面、六组转化机制、正常健康基线、四世界场域与「循环步数不限」；C 群聊使用 `modes.md` 的群聊专用骨架（关系结构 + 互动模式 + 四世界），不套用四象限/复合我/失衡类型，也不默认写成长方向。模板只定位置，不替材料下结论；没有证据的小节要写「证据不足」或「数据中未发现明显信号」。

**为什么要先确认、要统一口径？** 同一批消息常有 TXT/JSONL 多份导出；口径不先钉死，就会重复计数、范围漂移、把「全量统计」说成「读过」。确认单是分析范围的合同，口径表是全篇数字的唯一来源。

**为什么坚持只看上下文、不认孤句？** 搜索命中的一句可能是在引用、反讽、转述别人的话，或者上下文里说的根本不是同一件事。至少回看前后各 2 条；冲突/关系类读整天；`search` 只负责定位。

**为什么说「全覆盖」而不是「通读」？** 全覆盖 = 范围内每条消息至少进入过一次模型读取块，可以多轮、可重叠上下文，用覆盖台账证明；单次通读 = 一个窗口塞下全部原文，通常做不到，也不承诺。

**为什么默认 HTML 而不是只看 Markdown？** 长报告里的结构、证据与边界光靠线性文本不容易扫读；互动 HTML 让四象限、关系网络、模式切换和证据回查可以按读者的路径展开。但 HTML 只是展示层：底稿仍是 Markdown，图表来自已核对的数据，每个引文都能回到台账，所有动效不得越过证据与诊断边界。自包含、离线、响应式是交付条件，不是附加装饰。

---

## 示例

见 `examples/`。样例语料是虚构的，可直接用来跑通流程；`群聊样例.txt` 用来试 `network`（谁会看到 老王↔小林 的互动占了五成以上）；`证据台账_样例.md` 展示带上下文的证据表，`覆盖台账_样例.csv` 可直接校验；`互动报告样例.html` 是虚构的互动网页样例，用浏览器打开可试四象限切换、证据弹窗、目录高亮和响应式。A/B 分析模板在 [`references/analysis-template.md`](references/analysis-template.md)（修订版 DOCX：`references/source/分析模板.docx`；原始版：`references/source/分析模板_原始.docx`）；C 群聊骨架在 [`references/modes.md`](references/modes.md)：

```bash
python scripts/coverage.py check examples/覆盖台账_样例.csv --total 24 --require-full
python scripts/html_audit.py examples/互动报告样例.html
```

---

## 边界

- 描述性分析，不做诊断，不给病理标签。
- 分析他人材料应取得知情同意；公开分享前请脱敏。
- 所有处理都在本地完成，脚本不联网、不上传。

---

## License

MIT
