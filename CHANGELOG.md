# Changelog

## v0.6.0 — 2027-01-01

### Added

- **互动 HTML 报告成为默认交付**：A/B/C 以及个人组件报告默认同时生成 Markdown 底稿与同名、单文件、自包含、可离线的 `.html`。
  - 新增 [`references/html-report.md`](references/html-report.md)：页面结构、证据弹窗与编号内嵌、图表/切换/读值、A/B/C 页面重点、响应式、隐私与验收清单。
  - 新增 [`scripts/html_audit.py`](scripts/html_audit.py)：不依赖第三方包的静态审计，检查自包含资源、占位符、标题/主区/目录、响应式 CSS、证据按钮与 `#evidence-data` 对应、弹窗前后条、重复 id 等。
  - 新增虚构样例 [`examples/互动报告样例.html`](examples/互动报告样例.html)：四象限切换、证据弹窗与上下条、目录高亮、回到顶部、移动端适配与边界提示。

### Changed

- `SKILL.md`：工作流第 7 步改为“报告、HTML 与校验”；新增默认双交付、HTML 构建与审计要求；使用手册、最短路径和资源表加入 `html-report.md` / `html_audit.py` / 样例。
- `references/scope-confirmation.md`：确认卡和 `分析口径.md` 模板新增交付格式；默认写明“Markdown + 单文件互动 HTML”，用户明确不要 HTML 时才省略。
- `references/analysis-template.md`、`references/modes.md`：补充 A/B 与 C 模式的 HTML 交付重点与默认双交付规则；C 群级仍不写四象限/复合我。
- 中英文 README 增加“报告默认互动 HTML”的说明、构建与静态审计命令、目录条目；smoke workflow 增加样例 HTML 审计与文档契约检查。

### Notes

- HTML 是阅读层，不新增事实或诊断；若补写新的分析判断（例如锐评层），必须同步写回 Markdown；所有图表数据与引文须能回到台账/统计。
- 该功能沿用此前实际交付的交互形态：离线单文件、暖纸/墨色编辑部风格、可点证据编号、原生 `<dialog>`、响应式与可访问性检查。

## v0.5.0 — 2026-12-30

### Changed

- **C 群聊骨架融合为最终版**：`群基本盘 → 核心判断 → 关系与结构 → 互动与循环 → 四个世界 → 数据边界`。
  - **群基本盘在最前**；其后是 150–300 字的核心判断。
  - 角色位置、关键 dyad 与三角、结构演变并入「一、关系与结构」，不再各自成章。
  - 话题流转不再单列正文，只作工作底稿/模式入口；具体内容放进四个世界。
  - 反复出现的互动模式 P1…Pn 只在「二、互动与循环」定义一次；四个世界只引用编号并写内容、模式变形、位置变化与观察限制。
  - 成员速写只在可选附录；成长方向不默认写；群级仍不写四象限/四复合我/失衡类型。
- `SKILL.md`、`references/modes.md`、`references/analysis-template.md`、README（中英文）、CI 检查同步。

## v0.4.4 — 2026-12-30

### Changed

- C 群聊骨架的四个世界明确为**内容 + 关系结构 + 互动模式**：现实/影子/主观/混沌分别展开，每节都要有该世界的实际内容（典型话题/活动）、关系结构与互动模式；不能只给汇总表或只给关系指标。
- `SKILL.md` 第 6 步 C 骨架、C 群聊硬要求与交付校验、`references/modes.md` 第四步与 C 骨架、中英文 README、CI 检查同步。

## v0.4.3 — 2026-12-30

### Added

- **C 群聊专用骨架**（写在 `references/modes.md`）：
  - 先看关系结构（成员表、互动表、结构图、核心—边缘/次级核心、相邻度/引用指标），再看话题流转、角色位置、dyad/三角、反复出现的互动模式与群动力循环。
  - 以**四个世界**（现实/影子/主观/混沌）为场域，写关系结构与互动模式在各世界中的分布；群不是「一个自身」，不硬套「内居/沉潜/参与/守护」。
  - **群级不写四象限（展示我/盲点我/阴影我/沉睡我）、四复合我、失衡类型；不默认写成长方向**。成长建议只在用户明确要求时作为附录。
  - 分析某个成员的四象限/复合我时转 B 模式另做，不在群级报告里下判断。

### Changed

- `references/analysis-template.md` 明确限定为 **A 自我分析 / B 他人分析**；开头说明 C 群聊不套用。
- `SKILL.md` 的阅读路径、子 agent 指引、第 6 步报告骨架、交付与质量校验按模式分支：A/B 走个人五节，C 走群聊专用骨架。
- 中英文 README 同步两种报告骨架与群聊模式说明。
- 原 A/B 个人模板与旧版报告保持兼容；群聊旧版报告可作为归档保留，不被新版覆盖。

## v0.4.2 — 2026-12-29

### Added

- `SKILL.md` 顶部新增「使用手册」：references 阅读顺序表、最短阅读路径、主 agent / 子 agent 各自读什么、必交文件与不适用边界。

### Changed

- 将 `references/reading-protocol.md` 独有内容并入 `references/full-coverage.md`：容量参考表、单次工具输出预算、阶段状态示例、抽样模式停止条件、反模式清单；删除重复的 `reading-protocol.md`。
- `full-coverage.md` 第一节改为「四个词」并补「单次通读」一行，与 SKILL / 口径统一。
- SKILL、CHANGELOG、中英文 README 的引用路径同步；references 核心文档从 6 份减到 5 份（theory / analysis-template / scope-confirmation / full-coverage / modes），`source/` 只作原文档案。

## v0.4.1 — 2026-12-29

### Changed

- 按《心智模型与交互框架.xlsx》原文校订分析模板：
  - 四个象限补属性与重合面：表征·镜中我（自我∩他我）／本能·忽视面（他我∩漠我）／本征·隐匿面（自我∩暗我）／象征·未知我（暗我∩漠我）。
  - 四个复合我改回原文顺序：自我 → 他我 → 暗我 → 漠我；暗我标「深我」。
  - 删除原文没有的「轻度/中度/重度」风险分级与「阴影我被过度压缩」等混用表述，改为原文的「正常健康基线 + 四种失衡类型 + 证据不足」，并区分证据强度。
  - 补入六组转化机制（12 方向）供循环步骤命名；补入原文的正常健康四条、四世界场域（内居／沉潜／参与／守护）与跨场域对照。
  - 存在恐惧不再当默认起点：只在证据指向存在被否定/消解时使用，经盲点我/沉睡我间接看。
  - **核心动力学循环不再限定 6–10 步**：步骤数按具体问题决定，不设上限。
  - 模板开头改为先读 `references/theory.md` 与原文工作簿（原先误指“附录”）。
- 修订版写回 `references/source/分析模板.docx`；用户提供的原始版保留为 `references/source/分析模板_原始.docx`。
- SKILL 第 6 步、README、CHANGELOG 同步本版措辞与目录。

## v0.4.0 — 2026-12-29

### Added

- **统一分析模板**：新增 `references/analysis-template.md`（`references/source/分析模板.docx` 的文字版，原文来自用户提供的《分析模板.docx》）。
- 模板固定报告骨架：数据来源说明 → 一、四象限图谱 → 二、四个复合我的动力学 → 三、失衡诊断与动力学 → 四、场域互动模式深度分析 → 五、成长路径与整合建议。
- SKILL 第 6 步改为「按分析模板分析」：Q1–Q4 的「本质概括 + 具体表现点 + `> *洞察句*`」、四复合我按 自我 → 漠我 → 他我 → 暗我、6–10 步循环、2–3 个成长方向；报告末尾另附本 skill 要求的「数据边界」。
- smoke workflow 增加分析模板 DOCX 的转换校验。

### Removed

- 删除旧版 `references/example-structures.md`（两种历史版式）与 `examples/分析节选.md`，避免和新模板冲突。

### Changed

- README 中英文版、SKILL 资源表、modes 的输出顺序说明全部改指向 `analysis-template.md`。
- 明确模板中的「角色设定」「括号提示」「附录」是给分析者的指令，不照抄进报告；「失衡诊断 / 风险等级」是描述性分类，不是临床诊断。

## v0.3.2 — 2026-12-29

### Changed

- 原始理论工作簿归档到 `references/source/心智模型与交互框架.xlsx`；所有文档路径已同步。
- 删除 `references/theory-source.txt`：它是工作簿的机械文本转储，信息已由 `references/theory.md` 与原始 xlsx 完整保留，不必再存一份。
- `references/theory.md` 顶部去掉本机绝对路径，只保留仓库内的来源路径与读取日期。

## v0.3.1 — 2026-12-29

### Changed

- 整理文档入口：修正中文 README 的“三个具体问题”标题，补齐示例目录说明。
- `examples/证据台账_样例.md` 升级为 v0.3 格式：每行带「上下文」「证据等级」，并说明 `原话` 不等于指向成立。
- 新增 `examples/覆盖台账_样例.csv`（两段 / 24 条，可直接用 `coverage.py check` 校验 100%）。
- 更新 README 目录结构与示例说明；无脚本行为变化。

## v0.3.0 — 2026-12-29

### Added

- **分析前确认**（`references/scope-confirmation.md`）：先确认文件类型、分析对象/模式、时间/会话范围、是否含群、读法与预计轮次，确认前只做只读盘点；确认结果写 `分析确认单.md`，改范围要重确认。
- **统一口径**：新增 `分析口径.md` 模板与术语表——全量统计 / 全覆盖阅读 / 抽样精读 / 单次通读；统一正式源、去重、计数单位、时区、覆盖率、证据等级。
- **全覆盖多轮读**（`references/full-coverage.md`）：按消息切块，逐块读、逐块记；新增 `scripts/coverage.py`（init / add / mark / next / check），`--require-full` 校验覆盖率是否 100%。
- **上下文取证**：引文前至少回看前后各 2 条；冲突、关系、反讽、转述读整天/整段（前后 10 条起）。`search` 只做定位，命中后必须 `context` 回看。证据台账新增「上下文」「证据等级」列。
- **`corpus.py context`**：`context --line N --before 10 --after 10`，按行看引文上下文。
- **`scripts/jsonl_chat.py`**：结构化聊天 JSONL 的流式读取器（overview / chunk / search / context / seq），支持 `--fields` / `--me`。
- **理论原文快照**：`references/心智模型与交互框架.xlsx` 与 `references/theory-source.txt`。

### Changed

- `references/theory.md` 按《心智模型与交互框架.xlsx》原文重写：补齐四象限的交叉与重合（镜中我 / 忽视面 / 隐匿面 / 未知我）、四复合我的原定义、正常健康四条、每组转化的「病理状态」、场域典型情境 / 互动模式表、存在恐惧完整表述；原文没有的旧整理者推断（某些边界判据、三层焦虑层级）不再当原文。
- `references/reading-protocol.md`、`references/modes.md` 对齐新流程：默认**全覆盖多轮读**，不能用 `--stride` / `sample` / 信息饱和提前停（抽样模式除外）；信息饱和停读只适用于用户明确选择的抽样。
- `SKILL.md`：工作流改为 0 分析前确认 → 1 定模式 → 2 读理论 → 3 定口径 → 4 默认全覆盖读料 → 5 上下文取证 → 6 分析 → 7 报告与校验。
- `references/example-structures.md` 去掉旧「驱动力层级」措辞；`corpus.py` 的预算说明改为默认 8000。
- 明确「全覆盖 ≠ 单次通读」：1M 上下文也装不下 2,764 万字（约二十几个满窗）；覆盖 100% 才可写「通读 / 全覆盖」。

## v0.2.0 — 2026-12-03

### Added

- **三种分析模式**：自我分析（第二人称，看叙述的断裂）、他人分析（第三人称，私聊 + 第三方对照）、群聊分析（分析单位是关系，不是人）——见 `references/modes.md`
- **`corpus.py network`**：群聊相邻发言对强度、每人首要对话对象，用来快速看清群结构
- **README 理论基础**：四个世界、四个基础我、四个复合我、12 条转化、四种失衡
- **两张模型图**：`assets/quadrants.jpg`（四象限图）、`assets/framework-matrix.png`（矩阵版）
- **配套工具推荐**：`wechat-history-skill`、`WeChatDataAnalysis`，说明导出格式与隐私边界
- **英文 README**（`README.en.md`）
- **GitHub Actions smoke test**：py3.9 / py3.12 跑全部子命令，另跑一次 docx 转换
- `examples/群聊样例.txt`：用于试跑 `stats` / `network`

### Changed

- skill 更名为 `mental-model-analysis`（原名 `four-quadrant-mental-model`）
- 读料协议默认改为**按时序推进**，`search` 降级为补缺工具
- `chunk` 支持 `--from` / `--to`（按日期切片）与 `--stride`（保留时间轴、降低密度）

## v0.1.0 — 2026-12-03

首个公开版本。

### Added

- `SKILL.md`：触发条件 + 两条硬规则（上下文纪律、报告不预设结构）
- `references/theory.md`：模型定义
- `references/reading-protocol.md`：容量表、分轮读取、证据台账、反模式
- `references/example-structures.md`：两种历史版式（仅供参考）
- `scripts/corpus.py`：scan / chunk / sample / search / stats / outline
- `scripts/docx2txt.py`：docx → Markdown（含合并单元格）
- `examples/`：虚构私聊语料、证据台账、分析节选
