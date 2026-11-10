---
term: SMBO
full_form: Sequential Model-Based Optimization
folder: Method
definition: 用代理模型替代真实评估、按采集函数序贯选点的优化框架
tags: [optimization, hyperparameter-optimization, black-box, surrogate-model, sample-efficiency]
stage: theory/optimization
year: 2011
problem: 因为每次评估都要训一次模型或做一次实验，所以网格搜索与随机搜索把有限预算花在无信息的点上
relation:
  - type: alternative_to
    target: CMA-ES
    dimension: cost
    when: 单次评估极贵、维度中低时
    confidence: medium
    evidence: inferred
    note: 同为无梯度黑箱优化；SMBO 每次真评估前先用历史数据挑点，评估越贵越省，高维连续或可并行时 CMA-ES 更强
  - type: contrasts_with
    target: EDA
    dimension: other
    confidence: medium
    evidence: inferred
    note: 两者都叫 model-based optimization，但 EDA 建模「好解的分布」再采样，SMBO 建模「目标函数本身」再用采集函数挑点
  - type: related_weak
    target: MCTS
    confidence: medium
    evidence: inferred
    note: 都序贯决定下一次评估花在哪；MCTS 在决策树上做模拟估计动作价值，SMBO 在参数空间拟合一个全局目标函数
    status: proposed
status: proposed
storage_path: Terms/Method/Sequential Model-Based Optimization SMBO.md
aliases: [Sequential Model-Based Global Optimization, 序列模型优化, 序贯模型优化, sequential model-based optimization]
---

## 📖 详细定义

- 它是模板，不是某个具体算法：用已评估的点集拟合代理模型（surrogate model），再用采集函数（acquisition function，如期望改进 Expected Improvement, EI；置信上界 Upper Confidence Bound, UCB）在代理模型上挑出最值得真评估的点；真评估一次后把结果并回历史，循环到预算耗尽。换代理模型与采集函数，就得到不同实例。
- 因此它是个「框架」：高斯过程（Gaussian Process, GP）作代理 + 期望改进 = 经典贝叶斯优化（Bayesian Optimization, BO）；随机森林作代理 = SMAC（Sequential Model-based Algorithm Configuration）；树结构 Parzen 估计器（Tree-structured Parzen Estimator, TPE）= Hyperopt / Optuna 的默认路线。Hutter 等 2011 年把这套流程写成通用形式并取名 SMBO，贝叶斯优化成为它的著名特例，两者常被当同义词。

## 实际应用

- 超参搜索是主战场，仍是主流：SMAC、Optuna、BoTorch、Ax 都是 SMBO 的实现；训练一次数小时的模型时，它用几十次实验替代网格/随机搜索的几百上千次。
- 昂贵实验的序贯设计：材料与药物湿实验选点、芯片与编译器参数调优、数据库配置调参（OtterTune）——一次评估贵到不能批量跑的场景都适用；多保真场景配 Hyperband / BOHB，先低保真筛、再高保真确认。
- LLM 时代的位置：提示与 agent 流程的自动调参也用它（空间小、评估贵时）；但高维离散、评估便宜时遗传算法或随机搜索更省——信号里没有 LLM 独有的信息，就不必请 LLM 当优化器。

## 🔬 前沿研究（2 项）

- `[2023] PFNs4BO: In-Context Learning for Bayesian Optimization`：用预训练的 prior-data fitted network（PFN）当代理，可模仿 GP / 贝叶斯神经网络甚至直接学采集函数，新任务不必重新拟合 GP（检索关键词：PFNs4BO in-context Bayesian optimization）。
- `[2024] Large Language Models to Enhance Bayesian Optimization`：把 BO 的代理模型与候选点采样器用自然语言表示交给 LLM，做零样本热启动与候选生成，补低预算下 GP 的冷启动短板（检索关键词：LLAMBO LLM Bayesian optimization）。

## 🔗 相关概念（3 个）

- `贝叶斯优化（Bayesian Optimization）`：特例/近似同义——经典 BO 就是 GP 代理 + EI/UCB 采集函数的 SMBO；本库暂无该卡。
- `EDA`：易混淆——都叫 model-based，EDA 估计「好解的分布」再从其采样，SMBO 估计「目标函数本身」再用采集函数挑点。
- `CMA-ES`：同任务替代——都是无梯度黑箱优化；评估越贵、维度越低 SMBO 越占优，评估便宜或高维连续时 CMA-ES 更稳。
- `MCTS`：易混淆——都「序贯」分配评估预算；MCTS 在决策树上做模拟，SMBO 在参数空间拟合全局目标函数。

## ⚖️ 优缺点

- **优点**：① 样本效率高——每次真评估前都先用全部历史信息选点，预算紧张时通常显著优于网格或随机搜索；② 框架化、可换零件——代理模型与采集函数可按离散/连续、噪声、维度替换，也能接多保真与并行扩展。
- **缺点**：① 强依赖代理模型假设——高维、离散或强非平稳时代理不准，GP 的 O(n³) 拟合与采集函数优化本身也变贵；② 串行循环难并行，对代理与采集函数的选择敏感，调参和复现成本高，只有渐近保证。
