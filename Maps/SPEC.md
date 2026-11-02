# 知识图谱 v2 规范：术语卡字段与关系

> 分支 feat/learning-map · 状态 FROZEN v2.0 · 适用：Terms/ 全部卡片 · scripts/migrate_cards.py · scripts/build_graph.py

## 0. 这份规范在解决什么

仓库现有 70 张术语卡，每张都完整，但任何一张都回答不了新手最想问的三个问题：

1. 我该先学哪个？（没有顺序）
2. 它替代了谁、为什么会出现？（没有方向）
3. 它和同类比，在什么条件下更好？（没有条件）

现象层的原因是：卡片之间只有「相关概念」这样的自由散文（276 条 bullet，措辞各异：父概念 / 替代方案 / 互补 / 易混淆 / 同层竞争 / 血统来源 / 结构前提），既不可查询也不可校验。

本规范做三件事：给卡片补 stage / problem / relation 三个字段；把关系收敛成一个**小而准的词表 + 条件限定符**；让全部关系可被脚本校验、被图/矩阵/学习页面直接消费。

---

## 1. 设计原则

**P1 主线优先于网络。** 先有 8 个主阶段的骨架，边只是挂在骨架上的约束。没有骨架的网（Obsidian graph view）对新手是迷宫。

**P2 一条边只回答一个问题。** 若要表达两件事（既替代又易混淆），就连两条边，不要发明混合关系。

**P3 边表达约束，tag 表达共现。** 同属 RL、同一篇论文、都很火、同作者 —— 一律用 tags，不连边。边只表达：归属、依赖、演化、替代、混淆。

**P4 边必须带条件。** 绝大多数「A 优于 B」只在某个维度、某个前提下成立。因此 supersedes 强制带 dimension，所有边允许带 when。

**P5 边数上限，防止 spaghetti。** 每卡最多 8 条关系；主图（学习页面默认视图）只渲染 requires / is_a / part_of / supersedes 四类，其余折叠到侧栏与矩阵视图。连了 15 条边的节点，学习价值为零。

**P6 不确定就显式标注，不硬猜也不删。** 用 confidence + status: proposed + 复核队列，让「关系不明显」成为一等公民。

---

## 2. 卡片 frontmatter（schema v2）

现状是卡片顶部一个**裸 JSON 块**（Obsidian Properties / Dataview 不解析），迁移为 YAML frontmatter（三条横线包裹），JSON 中已有字段原样保留、不改名。正文四节（详细定义 / 实际应用 / 前沿研究 / 相关概念 / 优缺点）**不动**。

| 字段 | 类型 | 必填 | 取值 / 约束 | 说明 |
| --- | --- | --- | --- | --- |
| term | string | Y | 原值 | 节点 id 的唯一来源 |
| full_form | string | - | 原值 | |
| folder | enum | Y | Method / Concept / Tool | 原值 |
| definition | string | Y | <= 30 字 | 原值，不重写 |
| tags | string[] | Y | 1-6 个小写标签 | 共现只进这里 |
| **stage** | string | Y | 见 §3 | 主阶段，可带子阶段：主/子 |
| **year** | int | 建议 | 1800-2100 | 方法首次公开年（arXiv v1 / 会议年） |
| **problem** | string | Y | <= 60 字，写成「因为 X，所以 Y 失效/变贵/变慢」 | 它要解决的旧方案失效点，新手最需要的一句 |
| **relation** | object[] | Y | 0-8 条，见 §4 | 无关系写 []，但会触发 G6 |
| **status** | enum | Y | asserted / proposed / rejected | 迁移期一律 proposed |
| storage_path | string | Y | 原值 | |

### relation 单条结构

| 键 | 类型 | 必填性 |
| --- | --- | --- |
| type | enum | 必填，见 §4 |
| target | string | 必填，必须是另一张卡的 term 或其 alias |
| dimension | enum | supersedes 必填；alternative_to / contrasts_with 建议 |
| when | string | 选填，<= 40 字：这条边成立的前提 |
| strength | enum | 仅 requires：hard / soft |
| confidence | enum | 必填：high / medium / low |
| evidence | enum | 必填：card / paper / inferred |
| note | string | 必填，<= 80 字，一句话说清为什么连这条边 |
| external | bool | 选填，target 不在仓库时置 true |
| status | enum | 选填，覆盖卡级状态（单条边待复核） |

### 完整示例（Method 类注释标准）

~~~yaml
---
term: DPO
full_form: Direct Preference Optimization
folder: Method
definition: 用偏好对直接优化策略、无需显式奖励模型与在线 RL 的对齐方法
tags: [alignment, llm, preference-optimization, post-training]
stage: post-training/alignment
year: 2023
problem: RLHF-PPO 要单独训 reward model 且在线采样，工程重、训练不稳、易被 reward hack
relation:
  - type: alternative_to
    target: PPO
    dimension: cost
    confidence: high
    evidence: paper
    note: 同为偏好对齐，但 DPO 把 RL 问题改写成分类式损失，去掉 reward model 与在线采样
  - type: requires
    target: Pre-trained Language Model
    strength: hard
    confidence: high
    evidence: inferred
    note: 损失定义在策略对偏好对的似然上，必须先有一个能产出两段回复的 PLM
  - type: requires
    target: Preference Data
    strength: hard
    confidence: medium
    evidence: inferred
    note: 没有偏好对就构造不出损失；效果高度取决于偏好数据质量
  - type: contrasts_with
    target: IPO
    dimension: stability
    confidence: high
    evidence: paper
    note: 都直接吃偏好对，但 IPO 显式约束偏好概率比、对强偏好过拟合更少，二者常被混为一谈
status: asserted
storage_path: Terms/Method/Direct Preference Optimization DPO.md
---
~~~

---

## 3. stage 词表（受控）

主阶段 8 个，用于分层图与一级导航；子阶段用于二级分组，写法「主/子」，子可缺省。

| 主阶段 | 中文 | 子阶段建议值 |
| --- | --- | --- |
| data | 数据 | collection / cleaning / synthesis / labeling |
| pretraining | 预训练 | objective / architecture / scaling / continued-pretraining |
| post-training | 后训练 | sft / alignment / efficiency |
| inference | 推理 | decoding / optimization / serving |
| agent | 智能体 | planning / tooling / memory / evaluation |
| evaluation | 评测 | benchmark / metric / methodology |
| infra | 基础设施 | framework / hardware / distributed |
| theory | 理论 | optimization / generalization / learning-theory |
| other | 其他 | 与 LLM/Agent 训练无关（FOMO、CRUD、SLA 等）一律 other，不进学习页面 |

> stage 只描述「它在训练-推理流水线的哪一段发挥作用」，不描述学科归属。

---

## 4. 关系词表（9 类）

词表刻意小。加类型前必须先证明现有 9 类表达不了（P2：一条边一件事）。

| type | 判定问题 | 方向 | 对称 | 必填限定 | 正例 | 反例 |
| --- | --- | --- | --- | --- | --- | --- |
| is_a | A 是 B 的一种吗？ | 子->父 | 否 | - | PPO is_a 策略梯度方法 | 用 is_a 表达「相关」 |
| part_of | A 是 B 的组成部分，或 B 把 A 与别的模块拼起来？ | 部分->整体 | 否 | - | Multi-Head Attention part_of Transformer | 方向不成立时改用 alternative_to |
| requires | 没有 A，B 在概念上是否根本无法成立？ | 依赖方->被依赖方 | 否 | strength: hard/soft | DPO requires 偏好数据 | 有帮助但非必需必须是 soft |
| derives_from | B 的思想/结构是否明确来自 A？ | 后代->先祖 | 否 | - | RoPE derives_from 绝对位置编码 | 用它表达「时间上更晚」 |
| supersedes | B 是否在指定维度上明确取代 A（提出者主张）？ | 新->旧 | 否 | **dimension + note 必填** | FlashAttention supersedes 标准 attention（speed） | 只写「更好」不写维度 |
| alternative_to | 同一任务上可互换、且无绝对优劣？ | - | 是 | dimension 建议 | DPO alternative_to PPO | 不可替换却用它（PPO 与 BPE） |
| contrasts_with | 层面不同但**经常被搞混**，必须并置才能区分？ | - | 是 | - | QAT contrasts_with PTQ | 表达「敌对/竞争」 |
| implements | A（工具/卡）是 B 的一个具体实现？ | 实现->方法 | 否 | - | vLLM implements PagedAttention | 概念卡之间用它 |
| related_weak | 以上都不满足，但值得连着看？ | - | 是 | **必须 status: proposed** | - | 每卡 <= 2 条，默认不进主图 |

**硬规则：**

- 不得以「同一篇论文 / 同一作者 / 同一个 tag」为连边理由（P3）。
- supersedes 不得双向同时存在（除非 note 写明局部回潮且 status: proposed）。
- is_a / part_of / requires(hard) 构成的有向图必须无环（G4）。发现环通常意味着用错类型。

---

## 5. 判定流程（annotator 按序走完再看下一张）

对每一对「看起来有关」的 A、B 依次问，**命中即停**：

1. A 是 B 的一种吗？-> is_a
2. A 是 B 的组成部分，或 B 把 A 与别的模块拼起来吗？-> part_of
3. 没有 A，B 是否概念上不成立？-> requires（必需 hard / 有帮助 soft）
4. B 的思想或结构是否明确来自 A？-> derives_from
5. 是否在某个明确维度上 B 取代了 A？-> supersedes + dimension
6. 是否同一任务可互换、无绝对优劣？-> alternative_to
7. 是否层面不同但极易混淆？-> contrasts_with
8. 是否「某工具实现了某方法」？-> implements
9. 都不是但值得连着看？-> related_weak + status: proposed

一张卡注释完，回答三个自检问题：

- 几条边能直接回答「为什么会有它」？（应 >= 1）
- 几条边能支撑「它和谁二选一」？（Method 卡尽量 >= 1；确实没有同库竞争对手时按 G6 豁免处理，不要硬造 alternative_to）
- 把正文全删只留 frontmatter，新手能否说出「解决什么问题、和谁竞争」？

---

## 6. 「关系不明显」的 4 种情形（本规范的核心）

1. **只在某个维度上成立** -> 不写「A 比 B 好」，写 supersedes + dimension + note 说明适用场景。dimension 词表：quality / cost / speed / memory / stability / data / generality / control / interpretability / adoption / other。
2. **取决于前提** -> 用 when 写出前提，例：alternative_to + when: 有高质量偏好对时。
3. **谱系性（谁影响谁）而非替代性** -> derives_from，note 写「继承了什么、改掉了什么」。
4. **强相关但类型说不清** -> related_weak + status: proposed + note 写清为什么不明确；脚本收进 Maps/review-queue.md，人工复核后升级或删除。

> 判断标准：**能说出这条边在什么条件下为真，就算确定；说不出条件，就是情形 4。**

---

## 7. confidence / evidence / status

- confidence: high —— 论文原文或教科书明确主张，或正文已写明。
- confidence: medium —— 领域共识但无单一出处，或正文暗示。
- confidence: low —— 推断 / 有争议 / 强依赖场景。low 一律配 status: proposed。
- evidence 三值必须诚实：card（正文里就有）/ paper（原文主张）/ inferred（推断）。学习页面把 inferred 画成虚线，避免读者误以为有出处。

---

## 8. 质量门（scripts/build_graph.py 逐条检验）

| 编号 | 规则 | 级别 |
| --- | --- | --- |
| G1 | YAML 可解析；必填字段齐；stage/type/dimension/confidence/evidence 枚举合法 | error |
| G2 | target 能解析到现有卡片 term 或 alias；否则必须 external: true | error |
| G3 | alternative_to / contrasts_with 双向一致（脚本自动补反向边并标 generated: true） | warning |
| G4 | is_a / part_of / requires(hard) 子图无环 | error |
| G5 | supersedes 必带 dimension 与 note；同一对节点不得双向 supersedes | error |
| G6 | stage != other 的卡至少 1 条出边 | warning |
| G7 | related_weak <= 2 条/卡；全局 proposed 占比 <= 25% | warning |
| G8 | 同一对节点同类型边唯一 | error |
| G9 | problem 含因果线索（因为/导致/只在/使得/否则/一旦），且 <= 60 字 | lint |
| G10 | 每卡 relation <= 8 条 | warning |

error 阻断构建；warning / lint 写入 Maps/review-queue.md。

**G6 豁免（实测得出）：** "每张卡都要有同类竞争对手"不是硬门。BPE、CBRNG、SWA Bounded Replay、Split-K、TbE 在本库里没有对应的竞争方案卡（WordPiece / Mersenne Twister / 精确重算 KV / stream-K / outcome-based eval 都还没有卡）。正确做法是用 requires / part_of / related_weak 表达真实关系并在 note 里写明"无同库对照"，或用 external: true 指向库外方案；**不要**为了过门硬造 alternative_to —— 假边的代价远大于一条缺失的边。

---

## 9. 产物契约 Maps/graph.json

~~~json
{
  "meta": {"schemaVersion": 2, "generatedAt": "...", "source": "Terms/", "gitCommit": "..."},
  "stages": [{"id": "pretraining", "label": "预训练", "order": 2, "subs": ["objective", "architecture"]}],
  "nodes": [{
    "id": "dpo", "term": "DPO", "label": "DPO", "folder": "Method",
    "stage": "post-training", "substage": "alignment", "year": 2023,
    "definition": "...", "problem": "...", "pros": ["..."], "cons": ["..."],
    "tags": ["..."], "path": "Terms/Method/Direct Preference Optimization DPO.md", "degree": 4
  }],
  "edges": [{
    "from": "dpo", "to": "ppo", "type": "alternative_to", "dimension": "cost",
    "when": null, "strength": null, "confidence": "high", "evidence": "paper",
    "note": "...", "status": "asserted", "generated": false
  }]
}
~~~

pros / cons 由正文「优缺点」节机械抽取，失败置 null（页面显示「暂无」），**不要求 annotator 手写**。

学习页面另需手策展文件 Maps/pipeline.yml：

~~~yaml
lanes:
  - id: pretrain
    label: 预训练
    question: 这一卷在解决什么
    steps: [plm, bpe, transformer, scaling-law]   # 必须是合法 node id，按学习顺序
~~~

---

## 10. 目录与产物

| 路径 | 内容 | 负责人 |
| --- | --- | --- |
| Maps/SPEC.md | 本规范 | lead |
| scripts/migrate_cards.py | JSON->YAML + 字段脚手架，幂等，支持 --dry-run | migrator |
| Terms/{Concept,Method,Tool}/*.md | 70 张卡补 stage/year/problem/relation | annotator-a/b/c（文件集互斥） |
| .agents/term-card-generation.md | 更新为 schema v2，新卡直接产出完整字段 | migrator |
| scripts/build_graph.py | 校验 G1-G10 + 生成 graph.json + review-queue.md | lead |
| Maps/pipeline.yml | 4 条主线的手策展顺序 | lead |
| Maps/graph.json | 机器产物 | build_graph.py |
| Maps/learning-map.drawio / .png | 演进主线图（可编辑） | lead |
| Maps/learn.html | 交互式学习页（自包含、离线） | web-builder |

---

## 11. 验收标准

1. build_graph.py 全绿：0 error；warning <= 10；proposed 占比 <= 25%。
2. stage != other 的卡 100% 有 stage / problem / >= 1 条 relation。
3. 任取一张卡，只看 frontmatter 能回答「解决什么 / 替代谁 / 先学什么」。
4. drawio 图上每个时代节点写的是失败条件，不是功能列表。
5. learn.html 离线双击可开，无 CDN 依赖；键盘可达；三条读法（时间轴 / 学习路径 / 对比矩阵）均可交互。
6. pipeline.yml 每个 lane 的 steps 全是合法 node id，顺序与「先学什么」一致。

---

## 12. 已知局限

- 关系是**教学用近似**，不是学术分类法：同一对概念在不同语境下类型可能不同，规范选择「记录最有教学价值的一个类型 + 用 note 补充」。
- problem 一句话必然丢失边界条件，只用于引导，不用于论证。
- 边数上限（8）以完整性换可读性；被牺牲的关系在正文「相关概念」里仍保留。

---

## 13. 首次落地结果（v2.0）

| 指标 | 数值 |
| --- | --- |
| 卡片 | 74（69 张原有 + Transformer / SFT / RLHF / Scaling Law 4 张补建 + Agent 1 张从空文件重建） |
| 关系边 | 142（另有构建器为对称边自动补的反向边，generated: true） |
| error | 0 |
| warning | 35（其中 33 条是对称边自动补反向的 G3，1 条是 APO 重名回落，另 1 条个别） |
| proposed 比例 | 约 12% |
| 学习主线 | Maps/pipeline.yml 5 条 |

已知偏差与处理：

- **APO 重名**：Anchored Preference Optimization 与 Automatic Prompt Optimization 两张卡的 term 都是 APO。构建器按文件名回退 id（automatic-prompt-optimization-apo），引用时用 full_form。彻底解决需人工改其中一张卡的 term，本次不动 term。
- **对称边双向写**：部分 annotator 为保证每张卡 frontmatter 自洽，把对称边在两侧各写一条（G3 不告警）；跨文件集的对称边仍只写一次、由构建器补反向。两种都合法，图里用 generated 标记区分。
- **正交手段被写成 contrasts_with**：LoRA / PTQ、PEFT / QAT、Rubric Prompt / Automatic APO 本质是"不同层面、可组合"，不是竞品；annotator 已把 confidence 降为 medium、evidence 置 inferred，并在 note 写明层面差异。这暴露了词表的一个真实张力：**"同一阶段的两件正交工具"没有专门的关系类型**，当前用 contrasts_with 兜底，是 v2.1 需要回答的问题。
