---
term: SFT
full_form: Supervised Fine-Tuning
folder: Method
definition: 用标注的指令-回答数据继续训练预训练模型的后训练方法
tags: [sft, post-training, instruction-tuning, alignment]
stage: post-training/sft
year: 2021
problem: 因为预训练模型只会续写，所以直接问它得不到可用回答，必须先教会它按指令作答
relation:
  - type: requires
    target: PLM
    strength: hard
    confidence: high
    evidence: inferred
    note: SFT 的对象是预训练好的语言模型；没有预训练权重，监督微调就退化成从小数据从头训练
  - type: part_of
    target: RLHF
    confidence: medium
    evidence: card
    note: InstructGPT 式 RLHF 把 SFT 当作第一阶段，先得到指令跟随的初始 policy
  - type: contrasts_with
    target: PEFT
    dimension: cost
    confidence: high
    evidence: inferred
    note: 全参数 SFT 更新所有权重，PEFT 只训少量参数；两者常被笼统称为「微调」而混淆
  - type: related_weak
    target: CoT
    confidence: medium
    evidence: inferred
    note: SFT 数据里常塞入 CoT 推理轨迹，但 CoT 是提示或推理方法、SFT 是训练方法，类型说不清
    status: proposed
status: asserted
storage_path: Terms/Method/Supervised Fine-Tuning SFT.md
aliases: [指令微调, 监督微调, Instruction Tuning]
---

## 📖 详细定义
- SFT（监督微调）是在预训练模型之上，用「指令 → 期望回答」的标注数据继续做 next-token 交叉熵训练，把「会续写」的基座模型变成「会按要求回答」的模型。
- 与普通下游微调的区别在数据形态：SFT 学的是任务与对话格式（「你要按用户要求作答」），而不是某个分类标签。
- 它是后训练的第一步：SFT 定下输出风格与格式基线，之后的偏好优化（RLHF/DPO）才在它之上校准「哪个回答更好」。
- 常见做法是全参数 SFT；显存不够时改用 LoRA 等参数高效微调，效果接近但并非等价。

## 实际应用
- 所有主流对话模型的必经步骤：ChatGPT、Claude、Llama 一系都先在指令数据上做 SFT，再进入偏好对齐。
- 数据质量比数量重要：几万条高质量、多样化的指令-回答对，通常优于上百万条低质数据；数据来源包括人工标注、合成与蒸馏。
- 竞争方案：直接偏好优化（DPO/IPO/KTO）可以省掉显式奖励模型，但通常仍以 SFT 模型作为起点；「跳过 SFT、纯偏好优化」（如 ORPO）仍是验证中的路线。
- 与参数高效路线结合：LoRA/QLoRA + SFT 已成为消费级 GPU 上定制模型的默认组合。

## 🔬 前沿研究（2 项）
- `[2024] LIMA: Less Is More for Alignment`：用 1000 条精选指令做 SFT 即可得到可用对话模型，说明对齐收益更多来自数据质量而非规模（检索关键词：LIMA less is more alignment）。
- `[2024] ORPO: Monolithic Preference Optimization without Reference Model`：把 SFT 与偏好优化合并为单阶段训练，去掉参考模型与两阶段流程（检索关键词：ORPO monolithic preference optimization）。

## 🔗 相关概念（3 个）
- `PLM (Pre-trained Language Model)`：操作对象——SFT 的起点是预训练模型，没有它就无从微调。
- `RLHF (Reinforcement Learning from Human Feedback)`：后续阶段——SFT 只是 RLHF 流水线的第一步，负责让模型会按指令作答，不负责对齐偏好。
- `PEFT (Parameter-Efficient Fine-Tuning)`：替代路线——用少量参数完成同类适配，全参 SFT 与其在成本与效果上各有取舍。

## ⚖️ 优缺点
- **优点**：① 直接、稳定、可复现，是所有后训练路线的共同起点；② 能快速把格式、风格、领域知识灌进模型，小数据即可见效。
- **缺点**：① 只能模仿标注数据，学不会「好/坏」的细粒度排序，容易学到表面格式；② 全参数 SFT 显存与算力开销大，且小数据容易过拟合、损害基座能力。
