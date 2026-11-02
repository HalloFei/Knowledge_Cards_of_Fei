---
term: Transformer
full_form: Transformer
folder: Method
definition: 全部用自注意力堆叠、可并行训练的序列建模架构
tags: [transformer, attention, architecture, pretraining]
stage: pretraining/architecture
year: 2017
problem: 因为 RNN/LSTM 必须串行处理序列，所以长程依赖训得慢、记不牢，难以扩展
relation:
  - type: part_of
    target: PLM
    confidence: high
    evidence: inferred
    note: PLM 把 Transformer 骨干与自监督预训练目标、大规模语料拼在一起，Transformer 只是其中的架构部分
  - type: requires
    target: BPE
    strength: soft
    confidence: medium
    evidence: inferred
    note: 文本要先切成子词 token 才能进 Transformer；BPE 是最常见选择，换成 WordPiece/SentencePiece 也能工作
  - type: related_weak
    target: VLM
    confidence: medium
    evidence: inferred
    note: 生成式 VLM 的语言部分就是 Transformer LLM，但一个是架构一个是多模态模型，类型说不清
    status: proposed
  - type: related_weak
    target: LoRA
    confidence: medium
    evidence: inferred
    note: LoRA 的低秩旁路只挂在 Transformer 的线性层上，但一个讲架构一个讲微调，类型说不清
    status: proposed
status: asserted
storage_path: Terms/Method/Transformer.md
---

## 📖 详细定义
- Transformer 是 2017 年《Attention Is All You Need》提出的序列建模架构，完全抛弃循环与卷积，只用多头自注意力（Multi-Head Attention）加前馈网络（FFN）堆叠，配合残差连接与 LayerNorm。
- 关键变化是并行性：一句话里所有位置的注意力可以同时算，训练不再被时间步串行锁死，这才让千亿参数级别的预训练成为可能。
- 代价是注意力对序列长度是平方复杂度（O(n²)），长上下文、KV cache 与推理成本问题都由这一项派生。

## 实际应用
- 当前几乎所有主流 LLM 的骨干架构：GPT、Llama、Qwen、Claude、Gemini 一系都是 decoder-only Transformer 的变体。
- 除语言外还外溢为通用序列架构：ViT 用于视觉，Whisper 用于语音，VLM/VLA 的语言部分也仍然是 Transformer。
- 竞争方案主要是把注意力换成线性或稀疏变体（Mamba、线性 Attention 等）；它们在超长序列上更省，但迄今没有在通用大模型上取代标准 Transformer。
- 工程上围绕它长出一整层生态：FlashAttention、KV cache、量化 GEMM、张量并行与流水并行，都是为了让 Transformer 跑得更快更省。

## 🔬 前沿研究（2 项）
- `[2024] Mamba: Linear-Time Sequence Modeling with Selective State Spaces`：用选择性状态空间替换注意力，训练与推理都做到线性复杂度，是 Transformer 最有力的架构级挑战者（检索关键词：Mamba selective state space）。
- `[2025] 混合 Transformer-Mamba 与长上下文架构`：把注意力与线性层交替堆叠，在超长上下文上兼顾质量与成本，多家厂商已在长上下文模型中采用（检索关键词：hybrid attention linear sequence model）。

## 🔗 相关概念（3 个）
- `PLM (Pre-trained Language Model)`：下游范式——PLM 用 Transformer 做骨干，再用自监督目标和大规模语料把它预训练成通用模型。
- `BPE (Byte-Pair Encoding)`：前置环节——文本先被 BPE 这类分词器切成子词，Transformer 只处理 token 序列。
- `VLM / VLA`：多模态延伸——视觉 token 拼进 Transformer 上下文就是 VLM；再让输出变成动作就是 VLA。

## ⚖️ 优缺点
- **优点**：① 训练可并行，算力喂得进去，是第一个能随规模持续变强的通用架构；② 迁移性好，同一套骨干稍加改造就能覆盖文本、图像、语音与多模态。
- **缺点**：① 注意力对序列长度是平方复杂度，长上下文与 KV cache 成本高；② 结构本身不编码位置与顺序，位置编码、因果掩码等工程细节多。
