---
term: Simulated Annealing
full_form: Simulated Annealing
folder: Method
definition: 按温度衰减概率接受劣解、跳出局部最优的随机搜索优化算法
tags: [optimization, metaheuristic, sampling, combinatorial]
stage: theory/optimization
year: 1983
problem: 梯度方法一旦落入局部最优就出不来，导致非凸与离散组合优化卡在次优解
relation:
  - type: alternative_to
    target: CMA-ES
    dimension: cost
    when: 目标不可导、只能黑箱查询、评估次数有限时
    confidence: medium
    evidence: inferred
    note: 都是无梯度黑箱优化；SA 单点游走、每步只要一次评估，CMA-ES 群体采样、样本效率更高但单步更贵
  - type: alternative_to
    target: EDA
    dimension: quality
    when: 解空间离散、结构可被显式建模时
    confidence: medium
    evidence: inferred
    note: EDA 先用概率模型给精英解建模再采样，SA 不建模、只按温度接受劣解；解结构越规整，EDA 越占优
status: asserted
storage_path: Terms/Method/Simulated Annealing SA.md
aliases: [SA, 模拟退火, 退火算法, 退火优化, annealing]
---

## 📖 详细定义

- 把「退火」搬进优化：高温时以较大概率接受更差的解，温度按冷却表（geometric / logarithmic）逐级下降，接受劣解的概率趋于 0，搜索从全局探索收敛到局部精修。接受准则即 Metropolis：ΔE > 0 时仍以 exp(-ΔE/T) 的概率接受。
- 不依赖梯度，只要目标函数可评估；解空间可以是离散（TSP、排班、VLSI 布局）也可以是连续。理论收敛性要求足够慢的冷却表与无限次迭代，实践中始终是启发式：冷却表、初温与邻域算子决定成败。

## 实际应用

- 组合优化与调度：TSP、作业车间调度、布局布线等 NP-hard 问题的经典基线，工程上常被专用启发式或 MIP 求解器取代，但仍是快速原型的默认选项。
- 超参与架构搜索：作为黑箱优化器用于离散超参搜索，与贝叶斯优化、进化算法竞争；搜索空间大而单次评估便宜时仍常用。
- LLM 语境（间接）：softmax 采样温度、学习率退火（cosine / linear decay）都借用了「退火」这个名字，但机制不同——它们让后期分布更尖锐、学习率更小，而不是接受劣解。这是最容易被混为一谈的一点。

## 🔬 前沿研究（2 项）

- `[2023] 量子退火对比经典 SA`：量子退火器用隧穿替代热跃迁，理论上能跨过更高势垒，经典 SA 仍是其对照基线（检索关键词：quantum annealing benchmark simulated annealing）。
- `[2024] 学习型冷却调度`：用学习曲线或强化学习预测冷却表与温度调度，把手工调参换成数据驱动策略（检索关键词：learned cooling schedule simulated annealing）。

## 🔗 相关概念（3 个）

- `CMA-ES`：同任务替代——连续域上做协方差自适应采样，样本效率通常高于单点 SA，但每次迭代更贵。
- `EDA 分布估计算法`：同任务替代——先给精英解建概率模型再采样，把「随机游走」换成「学一个分布」。
- `MCTS`：易混淆——两者都是随机化搜索、都能逃出局部最优；MCTS 在序贯决策树上用 UCT 分配预算，SA 在单个解的邻域里按温度接受劣解。

## ⚖️ 优缺点

- **优点**：① 无梯度、实现极简，对目标函数形式几乎没有假设；② 允许暂时变差，天然跳出局部最优，适合非凸与离散问题。
- **缺点**：① 冷却表与邻域算子靠调参，收敛慢、评估次数多；② 有限时间内没有收敛保证，高维连续问题上不如 CMA-ES 或梯度方法。
