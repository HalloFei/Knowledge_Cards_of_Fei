---
term: Horn 子句
full_form: Horn Clause
folder: Concept
definition: 至多含一个正文字的子句，形如「若干前提 ∧ → 一个结论」
tags: [logic, clause, datalog, knowledge-representation]
stage: theory
year: 1951
problem: "因为一般一阶公式的推理是半可判定的，所以限制到「至多一个正文字」换取线性时间求解"
relation:
  - type: is_a
    target: "一阶谓词 wff"
    confidence: high
    evidence: card
    note: "Horn 子句是 FOL 公式的可判定子集；正文字数≤1 的限制换来单元传播与线性求解"
status: asserted
storage_path: Terms/Concept/Horn Clause.md
---

## 📖 详细定义

- **子句 (clause)** = 若干**文字 (literal)** 的析取。文字 = 原子公式 `P`（正文字）或其否定 `¬P`（负文字）。
- **Horn 子句** = 正文字数 ≤ 1 的子句。三种形态：**规则** `¬P₁∨…∨¬Pₙ∨Q` ≡ `P₁∧…∧Pₙ → Q`；**事实** `Q`（无前提）；**目标/约束** `¬P₁∨…∨¬Pₙ`（无结论，即 0 个正文字）。
- 直觉：**"前提合取 → 单个结论"**，不允许"一个前提推出两个互斥结论"（那是非 Horn 的 `P → Q∨R`）。

## 实际应用

- 主流且仍是基石：Prolog 的规则库、Datalog（程序分析、网络路由、知识图谱推理）、SQL 视图/递归 CTE、SAT/SMT 求解器的 CNF 输入大量为 Horn 片段。SAT 在 **Horn-SAT** 上可**线性时间**求解（单元传播），这是它被工程偏爱的根本原因。竞争方案：描述逻辑（OWL 2 EL/QL）、ASP（可表达非 Horn 但代价更高）。

## 🔬 前沿研究（2 项）

- `[2023] LLM + Prolog/Datalog 神经符号管线`：LLM 把自然语言译成 Horn 规则，交给 Datalog 引擎确定性求解（检索关键词：LLM Datalog reasoning）。
- `[2024] 可微分逻辑编程 (DeepProbLog / 可微 Datalog)`：给 Horn 子句赋概率权重，使规则可端到端学习。

## 🔗 相关概念（3 个）

- `一阶谓词 wff`：父——Horn 子句是 FOL 公式的可判定子集，牺牲表达力换求解可行性。
- `CNF 合取范式`：互补——任何 FOL 公式可转 CNF，但只有"每子句正文字≤1"的 CNF 才是 Horn。
- `归结原理 (Resolution)`：Horn 子句上的归结退化为 SLD 归结，正是 Prolog 的执行模型。

## ⚖️ 优缺点

- **优点**：1. 可判定且 Horn-SAT 线性可解，推理高效稳定；2. 规则形式贴近人类"如果…则…"直觉，可解释、可审计。
- **缺点**：1. 表达力受限，无法直接写 `P → Q∨R` 这类析取结论（需拆成多条规则或换 ASP）；2. 不支持否定即失败之外的经典否定，非单调场景需额外扩展。