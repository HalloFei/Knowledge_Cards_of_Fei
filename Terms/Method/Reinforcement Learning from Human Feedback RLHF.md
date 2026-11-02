---
term: RLHF
full_form: Reinforcement Learning from Human Feedback
folder: Method
definition: 用人类偏好训练奖励模型、再以强化学习优化语言模型的对齐方法
tags: [rlhf, alignment, reward-model, rl, post-training]
stage: post-training/alignment
year: 2022
problem: 因为「什么样的回答更好」写不成监督标签，所以单靠 SFT 无法让模型对齐人类偏好
relation:
  - type: requires
    target: PPO
    strength: hard
    confidence: high
    evidence: card
    note: RLHF 的在线阶段用 PPO 等策略梯度算法优化策略；PPO 是 InstructGPT 的标准实现
  - type: alternative_to
    target: DPO
    dimension: cost
    confidence: high
    evidence: card
    note: 两者同做偏好对齐；DPO 用离线偏好对直接优化，省掉奖励模型与在线采样，但失去在线探索
  - type: requires
    target: PLM
    strength: hard
    confidence: high
    evidence: inferred
    note: RLHF 需要一个可生成回复的预训练语言模型作为策略起点，没有基座就无从采样与优化
status: asserted
storage_path: Terms/Method/Reinforcement Learning from Human Feedback RLHF.md
aliases: [人类反馈强化学习, RL from Human Feedback]
---

## 📖 详细定义
- RLHF 分三步：先用人类偏好比较数据训练一个奖励模型（Reward Model）；再让语言模型采样多个回答；最后用 PPO 按奖励模型的打分优化策略，并加 KL 约束防止跑离原始分布。
- 核心洞察是把「人类想要什么」变成可优化的标量奖励——偏好排序比绝对打分更稳定，奖励模型又比人工逐条标注便宜。
- InstructGPT（2022）用「SFT → 奖励建模 → PPO」的三段式把 GPT-3 变成会遵循指令的对话模型，这套流程成为 LLM 对齐的工业模板。
- 代价也明确：要单独训奖励模型、要在线采样、要 PPO 训练，工程重、显存开销大，且存在 reward hacking 风险。

## 实际应用
- 当前主流对齐方案之一：ChatGPT、Claude、Gemini 等对话模型的对齐阶段普遍使用 RLHF 或其变体（GRPO、RLAIF 等）。
- 适用场景：主观质量、安全性、有用性这类难以用监督标签表达的目标；需要在线探索、持续迭代的场景仍偏好 RLHF。
- 竞争方案：DPO/IPO/KTO 等直接偏好优化用离线偏好对绕过奖励模型与 PPO，成本低很多，已成为开源社区的主流替代；但纯离线方法会失去在线探索能力。
- 工程实现：TRL、OpenRLHF、DeepSpeed-Chat 等框架把 SFT/RM/PPO 流水线封装成可复现配方。

## 🔬 前沿研究（2 项）
- `[2022] Training language models to follow instructions with human feedback (InstructGPT)`：确立 SFT + 奖励模型 + PPO 三段式，1.3B 模型在人类偏好上超过 175B 基座（检索关键词：InstructGPT RLHF human feedback）。
- `[2024] DeepSeekMath / GRPO: Group Relative Policy Optimization`：去掉 critic 网络，用组内相对奖励做基线，显著降低 RLHF 的显存与工程成本（检索关键词：GRPO group relative policy optimization）。

## 🔗 相关概念（3 个）
- `PPO`：核心优化器——RLHF 的「RL」部分通常就是 PPO，负责在奖励信号下更新策略。
- `DPO`：主要替代者——DPO 把 RLHF 的两阶段压缩成一步，用偏好对的闭式损失替代奖励模型与 PPO。
- `SFT`：前置阶段——RLHF 通常从 SFT 模型出发，SFT 决定「会不会按指令作答」，RLHF 决定「答得够不够好」。

## ⚖️ 优缺点
- **优点**：① 能直接优化难以标注的主观目标（有用、无害、语气），效果上限高；② 在线采样可持续纠偏，适合需要探索与迭代的对齐任务。
- **缺点**：① 流程重：奖励模型加在线采样加 PPO，显存与工程成本高、训练不稳定；② 容易被 reward hacking，奖励模型与真实人类偏好存在偏差。
