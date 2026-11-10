---
term: EDA
full_form: Estimation of Distribution Algorithm (可能歧义：Electronic Design Automation)
folder: Method
definition: 用概率模型描述精英解分布、再采样生成新解的进化优化算法
tags: [optimization, evolutionary, probabilistic-model, black-box]
stage: theory/optimization
year: 1996
problem: 因为交叉与变异会破坏已学到的好结构，所以 GA 在强相关变量上收敛慢
relation:
  - type: alternative_to
    target: Simulated Annealing
    dimension: quality
    when: 变量之间存在可建模的依赖时
    confidence: medium
    evidence: inferred
    note: SA 只在邻域里游走，EDA 显式学变量联合分布，能利用结构一次生成整批好解；无结构可学时 SA 反而更省
  - type: alternative_to
    target: CMA-ES
    dimension: generality
    when: 解是离散或混合变量、需要显式模型解释时
    confidence: medium
    evidence: inferred
    note: CMA-ES 的协方差是高斯假设，EDA 可用贝叶斯网络/马尔可夫模型覆盖离散与混合空间，但连续域不如 CMA-ES
status: asserted
storage_path: Terms/Method/Estimation of Distribution Algorithm EDA.md
aliases: [分布估计算法, 估计分布算法, estimation of distribution algorithms, EDAs]
---

## 📖 详细定义

- 把「选择—重组—变异」里的重组换成「建模—采样」：每代选出精英解，用概率模型估计其分布，再从模型采样生成下一代。早期 UMDA/PBIL 假设变量独立，后续 BMDA/ECGA 用贝叶斯网络、马尔可夫网络捕捉变量依赖。
- 好处是把统计学习引入进化搜索：模型一旦学到变量间的强相关结构，就能一次生成大量高质量候选，而不是靠交叉碰运气；坏处是模型假设错了会系统性地误导采样。它也因此被看作「学习 linkage（building block）关系」的进化算法。

## 实际应用

- 组合优化：TSP、图划分、SAT、车间调度上的 UMDA/EDA 变体，常与局部搜索混合使用。
- 特征选择与结构学习：在离散变量空间做子集搜索，学到的模型本身还能读出变量依赖。
- LLM 语境（间接）：进化式提示优化（EvoPrompt 一类工作）里「按精英个体更新候选分布」的思想与 EDA 同源；连续域上 CMA-ES 常被当作 EDA 的强特例来用。

## 🔬 前沿研究（2 项）

- `[2023] 神经网络参数化 EDA`：用自回归模型/VAE 取代手工概率模型来估计解分布，把 EDA 推向高维与序列结构（检索关键词：neural estimation of distribution algorithm）。
- `[2024] EDA × 大模型`：把 LLM 当作候选解的先验与采样器，在提示、程序等离散空间做黑箱搜索（检索关键词：large language model as sampler evolutionary optimization）。

## 🔗 相关概念（3 个）

- `CMA-ES`：同任务替代——连续域上用协方差矩阵自适应，可视为「高斯 EDA」的强形式；两者常被并提，但建模能力与适用域不同。
- `Simulated Annealing`：同任务替代——不建模、单点游走；EDA 用显式分布换更少的盲目探索。
- `Genetic Algorithm`：父概念——EDA 可视为去掉交叉、把重组换成概率建模的 GA 变体（本库暂无该卡）。

## ⚖️ 优缺点

- **优点**：① 显式建模变量依赖，能缓解 GA 破坏 building block 的问题；② 模型可解释、可复用，领域先验容易注入。
- **缺点**：① 模型选择与学习开销大，变量独立假设过强时会退化；② 高维与连续问题上建模困难，通常不如 CMA-ES 或梯度方法。
