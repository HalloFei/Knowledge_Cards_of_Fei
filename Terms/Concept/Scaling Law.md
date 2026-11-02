---
term: Scaling Law
full_form: Scaling Law
folder: Concept
definition: 描述模型损失随参数、数据与算力按幂律下降的经验规律
tags: [scaling-law, pretraining, compute, emergence]
stage: pretraining/scaling
year: 2020
problem: 因为大模型单次训练成本极高，所以只能靠小规模曲线外推结果，避免盲目烧钱
relation:
  - type: requires
    target: PLM
    strength: hard
    confidence: high
    evidence: paper
    note: 规律定义在语言模型的训练 loss 上；没有可训练的语言模型，就没有可拟合的 loss 曲线
  - type: requires
    target: FLOP
    strength: soft
    confidence: medium
    evidence: paper
    note: 计算量轴通常用 FLOP 计量；换成 token 数、参数量或 PF-days 也能表达，故为 soft
  - type: related_weak
    target: Transformer
    confidence: medium
    evidence: paper
    note: 首批可外推的曲线是在 Transformer LM 上拟合的，但规律本身不是架构知识，类型说不清
    status: proposed
status: asserted
storage_path: Terms/Concept/Scaling Law.md
aliases: [缩放定律, 规模定律, Scaling Laws]
---

## 📖 详细定义
- Scaling Law 描述语言模型的训练损失与三个量之间的幂律关系：参数量 N、训练 token 数 D、计算量 C。经验公式大致是 L = a·N^-α + b·D^-β + c，双对数坐标下接近直线。
- Kaplan 等（2020）给出「参数优先」的配比，Hoffmann 等（2022，Chinchilla）修正为参数量与数据量应同比例扩展——同样的算力下，小模型多喂数据反而更好。
- 它不是理论定理，而是从大量训练曲线拟合出来的经验规律；价值在于能外推：先训一批小模型，就能预测大模型的 loss 与最优算力分配。
- 「涌现能力」（emergence）是它的下游推论：某些任务指标在规模跨过阈值后突然跃升；这一点至今仍有争议。

## 实际应用
- 大模型训练的标准决策工具：Google、OpenAI、Meta 等在开训前用小规模实验定超参、估算力预算与数据配比；Chinchilla 之后「数据不够」成为新的共识瓶颈。
- 指导数据策略：当参数扩到万亿级，高质量 token 供不应求，合成数据、数据重复与多轮训练成为研究重点。
- 竞争与修正观点：部分研究认为涌现是评测指标不连续造成的假象，也有人主张数据质量与架构比单纯堆规模更重要——scaling law 给的是方向，不是保证。
- 工程影响：最优 batch size、学习率等超参也有各自的 scaling 规律，被用来做大规模训练的调参起点。

## 🔬 前沿研究（2 项）
- `[2022] Training Compute-Optimal Large Language Models (Chinchilla)`：用 400 多次训练实验修正 Kaplan 的配比，指出参数与数据应等比例扩展，70B Chinchilla 击败 280B Gopher（检索关键词：Chinchilla compute optimal scaling）。
- `[2024] Scaling Laws for Data-Constrained Language Models`：研究高质量数据枯竭后重复数据与合成数据的收益衰减，回答「数据不够时还能不能继续 scale」（检索关键词：data-constrained scaling laws）。

## 🔗 相关概念（3 个）
- `PLM (Pre-trained Language Model)`：研究对象——scaling law 拟合的是语言模型训练损失随规模的变化。
- `FLOP (Floating Point Operation)`：计量单位——算力轴以 FLOP 表达，训练成本与算力预算都靠它换算。
- `Transformer`：实证基础——现有可外推的曲线几乎都来自 Transformer 语言模型；换架构后规律是否仍成立尚未定论。

## ⚖️ 优缺点
- **优点**：① 能在开训前预测 loss 与最优配比，把「烧钱试错」变成可计算的预算问题；② 跨规模外推能力让学术研究用小模型研究大模型行为成为可能。
- **缺点**：① 是经验拟合而非理论，换架构、数据分布或训练配方后系数会漂移，外推有风险；② 只预测 loss，不直接预测下游能力，涌现等现象难以纳入同一框架。
