---
term: CMA-ES
full_form: Covariance Matrix Adaptation Evolution Strategy
folder: Method
definition: 用协方差矩阵自适应采样分布的无梯度连续优化进化策略
tags: [optimization, evolutionary, black-box, continuous]
stage: theory/optimization
year: 2001
problem: 因为梯度不可得或含噪，所以基于梯度的优化在仿真器与超参搜索上失效
relation:
  - type: alternative_to
    target: Simulated Annealing
    dimension: quality
    when: 连续中高维、评估预算足够时
    confidence: medium
    evidence: inferred
    note: 都做无梯度优化；CMA-ES 用群体样本估计协方差、沿相关方向缩放步长，连续问题上通常显著优于 SA
  - type: alternative_to
    target: EDA
    dimension: generality
    when: 变量是连续实数、需要协方差建模时
    confidence: medium
    evidence: inferred
    note: 同属「先建模分布再采样」的路线；EDA 面向离散与通用概率模型，CMA-ES 专攻连续域且协方差更新有理论保证
status: asserted
storage_path: Terms/Method/Covariance Matrix Adaptation Evolution Strategy CMA-ES.md
aliases: [CMAES, 协方差矩阵自适应进化策略, covariance matrix adaptation]
---

## 📖 详细定义

- (μ/μ_w, λ)-ES：每代从高斯分布 N(m, σ²C) 采样 λ 个候选，按适应度取前 μ 个加权平均更新均值 m；协方差 C 同时用 rank-μ（精英样本的分布）与 rank-one（成功步方向的 path）两条路径更新，使搜索沿有希望的方向拉长、沿无效方向收缩。
- 配套的步长控制是累积步长自适应（CSA）与 1/5 成功规则；默认种群 λ = 4 + ⌊3 ln n⌋，几乎不需要手调学习率，这是它在黑箱优化里被当作强基线的原因。它只用目标函数值的秩信息，因此对噪声、不可导、非凸目标都稳健。

## 实际应用

- 连续黑箱优化的默认强基线：BBOB/COCO 基准上长期名列前茅；用于超参搜索、控制器参数整定、仿真器校准、强化学习策略参数搜索。
- 机器人与控制：步态参数、电机控制参数的黑箱调参；单次评估昂贵时用小种群加代理模型加速。
- 与 LLM 的关系：不用于预训练本身，但出现在「用进化策略做无梯度提示搜索或权重扰动」一类工作里；评估昂贵、维度中等的场景仍是可靠选择。

## 🔬 前沿研究（2 项）

- `[2023] 噪声与多目标 CMA-ES 变体`：把协方差自适应扩到噪声目标与 Pareto 前沿（MO-CMA-ES），成为昂贵黑箱多目标优化的常用解（检索关键词：MO-CMA-ES noisy optimisation）。
- `[2024] 大规模与代理模型加速`：针对高维情形使用对角/低秩协方差并用代理模型减少评估次数，把 CMA-ES 推进到高维超参搜索（检索关键词：large-scale CMA-ES surrogate model）。

## 🔗 相关概念（3 个）

- `Simulated Annealing`：同任务替代——单点、更便宜，但高维连续问题上的搜索效率通常不及协方差自适应。
- `EDA`：同任务替代——同属分布估计思路，EDA 用显式概率模型、可覆盖离散变量，CMA-ES 专攻连续域的协方差结构。
- `Evolution Strategy`：父概念——CMA-ES 是 ES 家族里把协方差也纳入自适应的分支（本库暂无该卡）。

## ⚖️ 优缺点

- **优点**：① 几乎免调参，只用比较信息，对噪声与不可导目标稳健；② 显式利用变量相关性，连续中高维上样本效率高。
- **缺点**：① 每代的协方差运算代价约 O(λ·n²)，评估昂贵或维度极高时不可行；② 对离散与组合变量不友好，强多峰下仍会早熟收敛。
