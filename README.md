# 知识卡片 · Knowledge Cards of Fei

个人文献精读与术语沉淀仓库：读过的论文落成长文笔记，遇到的术语整理成卡片。
内容以中文书写，术语与论文原名保留英文。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](LICENSE-CC-BY-4.0.txt)

## 目录结构

| 目录 | 内容 | 是否入库 |
| --- | --- | --- |
| `Notes/` | 论文精读笔记（`__paper`）与概念长文（`__concept`） | ✅ |
| `Terms/` | 术语卡片库，按 Concept / Method / Tool 三类归档 | ✅ |
| `Cards/` | 论文卡片（`Paper/`）与技术卡片（`Tech/`） | ✅ |
| `Digests/` | 每日论文雷达候选清单与编辑判断 | ✅ |
| `Maps/` | 学习地图：演化主线与流水线图、离线交互学习页、关系规范与生成脚本 | ✅ |
| `Automation/` | arXiv 采集、排序脚本与研究方向 profile | ✅ |
| `Papers/` | 论文 PDF 原文与少量附件，体积大，本地留存 | ❌ 默认忽略 |


## 笔记约定

文件名沿用时间戳前缀，便于按时间排序：

```
Notes/YYYYMMDDTHHMMSS--<slug>__<type>.md
# type: paper | concept
```

笔记按 **ljg-paper** skill 的流程产出：先承认自己缺哪些概念，再把这些概念接成能解释现象、能被证据约束的模型，而不是把论文压缩成一份摘要（见文末[致谢](#致谢)）。

每篇笔记的结构：

- **头部元信息**：一句话主标题 + 副标题 / 日期 / 来源 / 作者 / 发表场所
- **速读** —— 问题、洞见、带走三句话，串成一条因果链
- **它到底在解决什么** —— 原锚点：旧解释在哪里失灵
- **它真正看见了什么** —— 承重概念按依赖顺序接成能解释现象的模型
- **我能带走什么** —— 一个以后能直接拿去用的判断

## 术语卡片约定

```
Terms/{Concept,Method,Tool}/<Term>.md
```

- **Concept**：抽象概念、范式、理论构造、任务定义，不含具体实现
- **Method**：可实现的算法、学习算法、模型架构
- **Tool**：软件库、框架、SDK、语言或平台

分类边界与判例见 [Terms/README.md](Terms/README.md)。

卡片内容：YAML frontmatter（`term` / `full_form` / `folder` / `definition` / `tags` / `stage` / `year` / `problem` / `relation` / `status` / `storage_path`）+ 📖 详细定义 / 实际应用 / 🔬 前沿研究 / 🔗 相关概念 / ⚖️ 优缺点。字段定义与关系词表见 [Maps/SPEC.md](Maps/SPEC.md)。

## 术语卡片生成 Agent

`Terms/` 下的卡片由同一份 agent 设定生成，随仓库版本化，换台机器也能复现同样的产出：

- [`.agents/term-card-generation.md`](.agents/term-card-generation.md) —— 术语卡片生成：输入术语，输出 schema v2 卡片（YAML frontmatter + stage/problem/relation）+ 精简 Markdown，并直接写入 `Terms/<分类>/`
- [`.agents/term-card-generation-feedback.md`](.agents/term-card-generation-feedback.md) —— 反馈约束：卡片要落盘成文件，而不是只在回复里输出

## 学习地图（Maps/）

术语卡回答"这个词是什么"，`Maps/` 回答"它们之间怎么演化、我该按什么顺序学"。

| 文件 | 说明 |
| --- | --- |
| [Maps/SPEC.md](Maps/SPEC.md) | 关系规范：卡片 schema v2、9 种关系、判定流程、质量门 G1–G10 |
| [Maps/learning-map.drawio](Maps/learning-map.drawio) | 两页可编辑图：① 演化主线（8 个时代，每层写上一层为什么失效）② 训练-推理流水线 |
| [Maps/learn.html](Maps/learn.html) | 离线交互学习页：时间轴 / 学习路径 / 对比矩阵 / 关系探索，双击即开，无网络依赖 |
| [Maps/graph.json](Maps/graph.json) | 由卡片自动生成的图数据，学习页面消费它 |
| [Maps/pipeline.yml](Maps/pipeline.yml) | 手策展的 5 条学习主线顺序 |

重新生成：

```bash
python scripts/migrate_cards.py --verify    # 校验 70 张卡的 frontmatter
python scripts/build_graph.py              # 校验 G1-G10，生成 graph.json + review-queue.md
python scripts/gen_learning_map.py         # 重新生成 learning-map.drawio
```

卡片新增的三个字段（`stage` / `problem` / `relation`）的写法见 SPEC，新增卡片时按 schema v2 产出即可。

## 论文卡片与每日雷达

`Cards/` 存放比术语卡更长、比精读笔记更短的论文/技术卡片；`Digests/` 是每日候选与编辑判断。格式见 [Cards/README.md](Cards/README.md)。

```bash
python Automation/radar.py --profile embodied --days 2 --limit 10
python Automation/radar.py --profile semantics --days 2 --limit 10
```

- **采集**：arXiv `cs.RO` / `cs.CV` / `cs.LG` / `cs.AI` / `cs.CL`
- **排序**：方向相关性 + 顶会/顶刊信号 + 代码/项目页 + HF Daily Papers 热度 + 新近度
- **输出**：`Digests/YYYY-MM-DD.md` + `Automation/out/YYYY-MM-DD.json`
- **写卡**：按 [`.agents/paper-card-generation.md`](.agents/paper-card-generation.md)，默认每天 5 张；每周可用 `--days 7 --include-seen` 回看。

Profile 与 topic 选择见 [`Automation/profile.md`](Automation/profile.md)，配置在 [`Automation/profiles/`](Automation/profiles/)，用法见 [Automation/README.md](Automation/README.md)。分数是筛选代理，不是引用影响力；新论文的引用要 2–4 周后才可用。

`.joycode/` 只是本地工具的运行时目录，由 `.gitignore` 忽略。

## 致谢

`Notes/` 的读法与写法来自 **ljg-paper** —— 一个面向非专业读者的 paper reading skill。它不满足于「知道论文说了什么」，而是要求先找出自己缺的承重概念，再让这些概念按依赖关系接成一个能解释原问题、能区分邻近情况、能被证据约束的模型；本仓库笔记的命名、四段结构与「不把承重概念压缩掉」的取舍，都沿用它。

感谢 ljg 公开分享这份 skill。

## 许可证

本仓库采用双许可：

- **代码与 agent 设定**（`.agents/`、配置与脚本）—— [MIT](LICENSE)：可自由使用、修改、分发，保留版权声明即可。
- **文字内容**（`Notes/`、`Terms/`、`Cards/`、`Digests/` 下的笔记与卡片）—— [CC BY 4.0](LICENSE-CC-BY-4.0.txt)：可共享、改编（含商业用途），但须署名、注明是否修改，且不得暗示作者为你的使用背书。

Copyright © 2026 HalloFei

