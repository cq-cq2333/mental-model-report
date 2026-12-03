# 心智模型四象限报告 · Mental Model Report

把一个 Agent Skill，把聊天记录、日记、自我描述等材料，生成一份「心智四象限」深度分析报告。

它只解决一件事：**材料太长、模型一次读不完**。切块、去噪、给索引、分块读，剩下的分析交给模型。

跑在 DSH、Claude Code，或任何读 `SKILL.md` 的 Agent 上。纯 Python 脚本，无第三方依赖。

## 它解决什么

- 几万条聊天记录塞不进上下文 → 自动切成每块约 4 万字，附时间范围与发言分布
- 大量"嗯""好的""哈哈"淹没有效信息 → 去噪，纯表情和单词应答直接丢弃
- 模型只看了开头结尾 → 索引 + 块清单逼它按时间覆盖读完整份材料

## 它不解决什么

- 不做判断。四象限怎么归纳、洞察句怎么写、风险怎么定级，全部交给模型和 `references/` 里的判断依据。
- 不替你确认材料完整性。语音、图片、缺时段这些缺口，脚本只会如实记录，不会补。

## 安装

**DSH**

```bash
cp -r mental-model-report ~/.dsh/skills/
```

Windows：`Copy-Item -Recurse .\mental-model-report "$env:USERPROFILE\.dsh\skills\"`

**Claude Code**

```bash
cp -r mental-model-report ~/.claude/skills/
```

**其他 Agent**

把 `SKILL.md` 放进该 Agent 的 skills 目录并保留 `references/` 同级；没有 skills 机制的，直接把 `SKILL.md` + `references/` 内容拼进系统提示，或作为工具说明注入。

## 快速开始

```bash
# macOS / Linux
python3 scripts/digest.py --in ./你的材料目录 --out build
```

```powershell
# Windows
python scripts\digest.py --in .\你的材料目录 --out build
```

得到：

```
build/index.md      总量、发言人分布、时间跨度、块清单
build/part_01.md    第一块内容（带每条的日期与发言人）
build/part_02.md    ...
```

然后把 `build/` 交给模型，按 `SKILL.md` 的读法读，按 `references/template.md` 的结构写报告。

## 参数

| 参数 | 默认 | 说明 |
|---|---|---|
| `--in` | 必填 | 文件或目录，支持 `.txt` `.md` `.docx` `.log` |
| `--out` | `build` | 输出目录 |
| `--chunk-chars` | `40000` | 单块字数，约等于 2.7 万 tokens |
| `--chunk-msgs` | `1500` | 单块消息数上限 |
| `--keep-noise` | 关 | 保留纯表情、单词应答、系统提示 |

想让块更贴合你的模型窗口，把它设成**窗口的 1/4**。窗口 128k tokens ≈ 20 万字，可传 `--chunk-chars 60000`。

## 目录

```
SKILL.md              Agent 入口：切块、读法、硬约束
references/model.md   四象限模型定义（世界、象限、复合我、机制、场域）
references/template.md 报告结构模板
references/style.md   语言风格要点
scripts/digest.py     解析 / 去噪 / 切块 / 索引
examples/sample-chat.txt 合成样例，用于验证脚本是否正常
```

## 硬约束

1. **引文逐字**。压缩体积只能丢消息，不能改写、不能合并、不能编。
2. **切块边界不要动**。不要为了"更完整"把两块拼进一次阅读，那正是溢出发生的地方。
3. **材料里没有的不要补**。缺口写缺口。

## 许可

代码（`scripts/`）MIT。理论与模板文档（`references/`）保留权利，详见 [NOTICE.md](NOTICE.md)。
