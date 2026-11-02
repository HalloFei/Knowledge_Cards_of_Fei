---
term: CoT
full_form: Chain of Thought
folder: Method
definition: 让模型逐步推理的提示方法，将复杂问题分解为中间步骤
tags: [prompting, reasoning, llm]
stage: inference/decoding
year: 2022
problem: 因为单步给答案不允许模型展开中间计算，所以多步推理题准确率低且过程不可查
relation:
  - type: alternative_to
    target: ToT
    dimension: cost
    when: 任务不需要回溯时
    confidence: medium
    evidence: card
    note: 同为推理提示：CoT 单链便宜，ToT 树搜索更贵但能评估回溯，按任务难度二选一
  - type: requires
    target: PLM
    strength: hard
    confidence: high
    evidence: inferred
    note: 提示方法本身不训练模型，必须有能续写多步推理的预训练语言模型
  - type: contrasts_with
    target: RAG
    confidence: medium
    evidence: inferred
    note: 都在推理时补信息：RAG 补外部知识、CoT 补推理步骤，常被当二选一，实际可叠加
  - type: related_weak
    target: Rubric Prompt
    confidence: medium
    evidence: card
    status: proposed
    note: 评分前先做 CoT 推理可提升一致性；但一个是评估协议、一个是推理提示，九类关系都不贴切
status: asserted
storage_path: KB/Method/chain-of-thought.md
---

📖 详细定义
Chain of Thought 是一种提示技术，通过在输入中展示推理步骤的示例（few-shot）或直接指示"逐步思考"（zero-shot），引导大语言模型生成中间推理链后再给出最终答案，显著提升多步推理任务的准确率。

🔬 前沿研究（2 项）
[2022] Chain-of-Thought Prompting Elicits Reasoning in Large Language Models：首次系统提出 CoT 概念，证明其在算术、常识和符号推理上的效果。检索关键词：chain-of-thought prompting reasoning。
[2023] Tree of Thoughts：将线性推理链扩展为树状搜索结构，结合回溯与规划提升复杂问题求解能力。检索关键词：tree of thoughts deliberate search。

🔗 相关概念（3 个）
Few-shot Prompting：CoT 常以 few-shot 形式呈现推理示例，是 CoT 的载体；普通 few-shot 只给答案示例，CoT 额外提供推理过程。
Self-Consistency：CoT 的增强版本，通过多次采样推理路径并取多数投票提升鲁棒性，父概念为 CoT。
ReAct：互补方法；CoT 侧重纯语言推理链，ReAct 将推理与外部工具调用交替进行，弥补知识盲区。

⚖️ 优缺点
优点：① 显著提升多步推理任务表现，无需修改模型参数；② 推理过程可解释，便于调试与错误定位。
缺点：① 推理链越长生成延迟和 token 开销越大；② 模型可能生成看似合理但逻辑错误的推理链（幻觉推理）。