---
term: MoE
full_form: Mixture of Experts
folder: Method
definition: 每层只激活少数专家的稀疏架构，用门控按 token 路由
tags: [moe, sparse, architecture, pretraining, routing]
stage: pretraining/architecture
year: 1991
problem: 因为稠密模型每加一个参数就多一份推理算力，所以扩容量时成本线性上涨，没法只买容量不买算力
relation:
  - type: part_of
    target: Transformer
    confidence: medium
    evidence: inferred
    note: 现代 MoE 就是把 Transformer 的 FFN 子层换成"门控 + N 个专家 FFN"，骨干仍是注意力堆叠
  - type: requires
    target: All to All
    strength: soft
    confidence: medium
    evidence: card
    note: 专家分片到不同 GPU 后 token 要跨卡计算，all-to-all 是专家并行的通信底座；单卡放得下时可不用
  - type: related_weak
    target: Scaling Law
    confidence: medium
    evidence: inferred
    note: MoE 把 scaling 的参数轴拆成总参数与激活参数，用更大总参数买容量、只用小激活参数买算力
status: proposed
storage_path: Terms/Method/Mixture of Experts MoE.md
---

## 📖 详细定义
把一层 FFN 换成 N 个并列的专家 FFN + 一个门控（router），每个 token 只被路由到 top-k 个专家，输出按门控权重加权求和。总参数随 N 增长，每 token 算力只随 k 增长——这是它与稠密模型的核心差别。源头是 1991 年 Jacobs 等人的 adaptive mixture of local experts；2017 年 Shazeer 的 sparsely-gated MoE 把它带进深层网络；2024 年后 DeepSeekMoE 的细粒度专家 + 共享专家成为主流配方。

## 实际应用
2026 年主流大模型（DeepSeek-V3 671B 总参 / 37B 激活、Mixtral 8x7B 46.7B / 12.9B、Qwen 的 MoE 变体）普遍采用，是"同等算力下更大容量"的主流路线。代价从算力转到显存与通信：训练要 expert parallelism + all-to-all 和负载均衡损失，推理要专家调度且按总参数占显存。竞争方案是稠密模型（部署简单、无路由不稳定）和"小模型 + 超量数据"的 over-training 路线。

## 🔬 前沿研究（2 项）
- `[2024] DeepSeekMoE`：细粒度专家分割 + 共享专家隔离，同等算力下专业化与性能更强；16B 匹敌 LLaMA2 7B、只用约 40% 算力。
- `[2024] Mixtral 8x7B`：8 专家 top-2 路由，多项基准逼近更大的稠密模型，证明 MoE 在开源生态可行。

## 🔗 相关概念（3 个）
- `Transformer`：宿主架构，MoE 只替换其中的 FFN 子层，注意力与残差不变。
- `All to All`：专家并行的通信原语，也是 MoE 扩到多卡后最先撞上的瓶颈。
- `Scaling Law`：MoE 改写了"参数—算力"的对应关系，让容量与算力分开买。

## ⚖️ 优缺点
- **优点**：同算力下参数容量大得多；专家计算可并行，与通信重叠后吞吐更高。
- **缺点**：显存按总参数算，部署贵；路由不均会拖垮负载均衡，训练需辅助损失与容量因子调参。