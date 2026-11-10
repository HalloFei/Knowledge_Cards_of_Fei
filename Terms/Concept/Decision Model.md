---
term: Decision Model
full_form: System One Decision Model（别名：System One / JEV）
folder: Concept
definition: 输出固定标签集上校准概率、不生成文本的判定模型
tags: [decision-model, calibration, system-one, inference, post-training]
stage: inference/serving
year: 2026
problem: 因为 LLM 说的置信度只是文本、token logprob 不是归一化概率，所以阈值化与审计失效
relation:
  - type: requires
    target: PLM
    strength: soft
    confidence: medium
    evidence: inferred
    note: 主流路线都在预训练语言模型上换受限 readout 或加决策头，冻结编码器路线也依赖预训练表征
  - type: contrasts_with
    target: CoT
    dimension: cost
    confidence: high
    evidence: card
    note: 都为用模型做判断，但 CoT 生成推理链且可多步，决策模型只做一次受限 readout，没有推理文本
  - type: alternative_to
    target: Rubric Prompt
    dimension: cost
    when: 判定规则能用文字写清且调用量大时
    confidence: medium
    evidence: inferred
    note: RP 用生成式 LLM 按 rubric 打分、无需训练；决策模型要训练但推理 0 token、概率可校准
  - type: related_weak
    target: SFT
    confidence: high
    evidence: card
    note: 决策模型的训练循环本质是单点交叉熵的 SFT/KL 蒸馏，无 rollout、无 reward model
    status: proposed
  - type: related_weak
    target: Logits
    confidence: medium
    evidence: inferred
    note: 它读的是 readout 位置在标签 token 上的 logits，softmax 后才成为可比较的概率
    status: proposed
status: proposed
storage_path: Terms/Concept/Decision Model.md
aliases: [System One, JEV]
---

## 📖 详细定义
- 别名 System One / JEV。把 LLM 的答案位限制在 K 个标签 token 上，一次前向只取这些 token 的 softmax，输出 choice、probabilities 与 confidence，不生成任何文本。训练目标是标签分布（软标签 KL/CE，Score 题加 RPS），训后按题型拟合温度做校准。三条实现路线：预训练 LLM 加受限 readout/决策头、换词表的全参模型、冻结编码器加小头。

## 实际应用
- 当前主要用于路由、分类、闸门、评分等"代码要直接消费概率"的场景；TypeSafe 的 Jev 是首个商用的 System One 模型，开源的 train-jev、Kev、VTX-JEV-1 已可自训与自部署。与"让 LLM 输出 JSON 再解析"相比，它把概率变成可校准的一等输出；与微调小分类器相比，它保留底座的世界知识；代价是输出空间被标签集锁死、不能拒答、也没有多步推理。

## 🔬 前沿研究（2 项）
- `[2026] Typed Decision Models under Prevalence Shift`（arXiv:2610.26325）：在类别先验漂移下比较 Jev 与各自基座、微调分类器的 ECE 与阈值风险，并给出无标签的 EM 先验校正。
- `[2026] VTX-JEV-1 / train-jev 开源复刻`：公开 655,806 行教师蒸馏概率语料的完整训练流程与 4-bit 量化部署配方。

## 🔗 相关概念（3 个）
- `PLM`：前提关系——主流路线都在预训练语言模型上换受限 readout 或加决策头，冻结编码器路线也依赖预训练表征。
- `CoT`：易混淆——都为"用模型做判断"，但 CoT 生成推理链、可多步，决策模型只有一次前向、没有推理文本。
- `Rubric Prompt`：同任务竞争——RP 用生成式 LLM 按 rubric 打分、无需训练；决策模型需要训练，但推理 0 token、概率可校准。

## ⚖️ 优缺点
- **优点**：① 所有选项共享一次 softmax，概率可比、可分题型校准，能直接阈值化与路由；② 一次前向、0 输出 token，延迟是 prefill 级，比自回归判定便宜一个量级。
- **缺点**：① 输出空间被标签集锁死，不能拒答、不能生成解释、不能多步推理，标签集外的输入只能落 other；② 依赖高质量软标签与选项集，换业务要重训并重做校准，类别先验漂移时阈值会失灵。