---
term: UGC
full_form: User-Generated Content
folder: Concept
definition: 由终端用户（而非平台方）创作并发布的各类内容
tags: [content, platform, social-media, data]
stage: data/collection
year: 2005
problem: "因为专业生产内容成本高、覆盖不了长尾，所以平台靠用户自产内容以近零成本获得规模与多样性"
relation:
  - type: related_weak
    target: PLM
    confidence: medium
    evidence: card
    note: "UGC 是 PLM 预训练语料的主要来源之一；质量分层过滤决定预训练数据效率"
    status: proposed
status: asserted
storage_path: KB/Concept/ugc.md
---

## 📖 详细定义
- UGC 指在互联网平台上由普通用户自发创建、上传和分享的内容，包括文本（评论、帖子）、图片、视频、音频、评分等。与 PGC（专业生产内容）相对，UGC 的核心特征是生产门槛低、规模大、质量参差不齐。

## 实际应用
- 当前主流：抖音/TikTok、小红书、B站、YouTube 等平台的核心内容供给均依赖 UGC。
- 在 AI/LLM 领域，UGC 是重要的训练数据来源（如 Reddit 语料）；用户点赞/踩等隐式反馈可直接用于 KTO 等偏好优化。
- 电商场景中，用户评论（UGC）是情感分析、推荐系统和商品理解的关键信号。

## 🔬 前沿研究（2 项）
- `[2024] Leveraging UGC Feedback for LLM Alignment`：利用平台 UGC 互动信号（赞/踩/举报）构建大规模偏好数据集用于模型对齐（检索关键词：UGC feedback LLM alignment）。
- `[2023] Quality-Aware UGC Filtering for Pretraining Data`：提出基于质量分层的 UGC 筛选策略，提升预训练数据效率（检索关键词：UGC quality filtering pretraining）。

## 🔗 相关概念（3 个）
- `PGC (Professional-Generated Content)`：对立概念——由专业团队制作，质量高但成本高、规模有限。
- `AIGC (AI-Generated Content)`：新兴概念——AI 生成内容，正在模糊 UGC/PGC 的边界。
- `Crowdsourcing`：互补——众包是 UGC 的结构化形式，通过任务设计引导用户产出特定类型数据。

## ⚖️ 优缺点
- **优点**：1. 规模大、多样性高，覆盖长尾场景；2. 生产成本几乎为零，平台可持续获取。
- **缺点**：1. 质量参差不齐，含大量噪声和有害内容；2. 版权归属模糊，合规风险高。