---
term: Boids
full_form: Bird-oids
folder: Method
definition: 三条局部规则生成群体涌现行为的分布式 flocking 算法
tags: [flocking, multi-agent, swarm, simulation]
stage: other
year: 1987
problem: "因为集中式编排需要全局状态与中心控制器，群体规模一大就难以实时生成群体动画与编队"
relation:
status: asserted
storage_path: Terms/Method/Boids.md
---

## 📖 详细定义
Boids（bird-oids，鸟形对象）是 Craig Reynolds 在 1986 年提出、1987 年发表于 SIGGRAPH 的分布式群体行为模型。每个 boid 只根据视野内邻居的位置和速度计算转向力，不依赖中央控制器，却能在群体层面涌现出类似鸟群、鱼群的 flocking 行为。

三条核心规则：

- **Separation（分离）**：远离过近的邻居，避免碰撞。
- **Alignment（对齐）**：朝邻居的平均速度方向调整。
- **Cohesion（聚合）**：朝邻居的平均位置靠拢。

每个时间步把三个转向力加权求和，再更新速度与位置：

```text
v_i(t+1) = v_i(t) + w_s·a_sep + w_a·a_ali + w_c·a_coh
x_i(t+1) = x_i(t) + v_i(t+1)·Δt
```

实际实现还会加最大速度、最大转向力、邻居感知半径、视野角，以及可选的避障/追目标项。关键不是这三条规则本身，而是**全局秩序来自局部交互**：没有头鸟，也没有全局规划。

## 实际应用
Boids 是计算机图形学、游戏和影视中群体动画的经典基线，也常被用于人群仿真、无人机/机器人集群的分布式编队，以及多智能体强化学习的可控环境。它的工程价值在于便宜、可扩展、行为可解释；局限在于参数敏感、没有碰撞保证，也不具备学习或任务规划能力。2026 年的 FlockWorld 把它反过来用：用 Boids 生成可控的多智能体视频数据，作为视频世界模型的 testbed。

## 🔬 前沿研究（2 项）
- `[1987] Flocks, Herds, and Schools: A Distributed Behavioral Model`：Boids 的原始论文，给出三条局部规则与分布式行为模型。
- `[2026] FlockWorld: Toward Population-Scale Multi-Agent Video World Models through Artificial Life Simulation`：用 Boids 构造群体规模、多视角同步的人工生命环境，训练多智能体视频世界模型。

## 🔗 相关概念（3 个）
- `Flocking`：群体保持同向、聚集且不碰撞的宏观现象；Boids 是生成它的经典微观模型。
- `Swarm intelligence`：由大量简单个体局部交互涌现出的集体智能；Boids 是“无优化目标”的纯行为学例子。
- `Vicsek model`：统计物理中的自驱动粒子模型，同样研究局部对齐如何产生全局有序，但更抽象，关注相变与序参量。

## ⚖️ 优缺点
- **优点**：
  - 规则少、计算便宜、天然并行，个体数增加时仍可扩展。
  - 无需中央控制，行为直观可解释，适合群体动画、集群编队和可控仿真。
- **缺点**：
  - 对分离/对齐/聚合权重和感知半径敏感，参数一变行为可能从“聚拢”跳到“散开”。
  - 只有反应式局部规则，不保证无碰撞、最优性或多目标任务，也不会从数据中学习。
