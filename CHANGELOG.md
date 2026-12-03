# Changelog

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
