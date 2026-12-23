---
term: Distributivity
full_form: Distributivity（分配律）
folder: Concept
definition: 一个运算对另一个运算可逐项分配、且反向合并等值的代数律
tags: [logic, lattice, boolean-algebra, distributivity, semantics]
stage: other
year: null
problem: 因为 Kripke 语义预设世界可细化，所以分配律被当成普遍律；非分配逻辑在这种语义里拿不到构造性完备性
relation:
  - type: related_weak
    target: 一阶谓词 wff
    confidence: medium
    evidence: inferred
    note: 把公式化成 CNF/DNF 的每一步都在用分配律；非分配逻辑里这套改写不成立
    status: proposed
  - type: related_weak
    target: Horn 子句
    confidence: low
    evidence: inferred
    note: 两者都在限制命题结构换可计算性：Horn 限制子句形状，分配律限制 ∧/∨ 的互穿方式
    status: proposed
status: proposed
storage_path: Terms/Concept/Distributivity 分配律.md
---

## 📖 详细定义

两条方向相反的等式：`a∧(b∨c) ≡ (a∧b)∨(a∧c)`，以及它的对偶 `a∨(b∧c) ≡ (a∨b)∧(a∨c)`。它不是某个运算的定义，而是两个运算之间的配合条件——外层运算可以逐项「发」进去，内层结果又能合回来。

它在布尔代数、集合代数（∩ 对 ∪）、算术（× 对 +）里成立；在一般格、量子逻辑、以及部分子结构逻辑里不成立。容易混淆的是结合律与交换律：那两个说的是单个运算自身的性质，分配律说的是两个运算如何互相穿透。

关键是不对称：一个方向几乎总成立。格里有 `a∧(b∨c) ≥ (a∧b)∨(a∧c)`，集合里有 `A∩(B∪C) ⊆ (A∩B)∪(A∩C)`；真正强的是反向的「合并」——把被分配出来的两块重新并回一项。分配律失效，失效的总是这个方向。

## 实际应用

- **公式规范化**：CNF / DNF 转换靠它，SAT 求解、规则引擎、逻辑形式化的预处理都在用。非分配逻辑里没有等价的范式可转。
- **查询与编译优化**：关系代数里选择对并、连接可分配，优化器据此把过滤下推；程序变换里的循环融合也常引用同一形状的定律。
- **自然语言与 prompt**：「A 且（B 或 C）」和「（A 且 B）或（A 且 C）」不总能互换——量词辖域、预设、指代会随改写变化。把 and/or 展开是一个改写假设，不是恒等式。
- **程序演算**：求和类型的 commuting conversions 形状相同；今天那篇论文在去掉函数类型之后，才把这条转换单独隔离出来看。

## 🔬 前沿研究（2 项）

- `[2011] Cover semantics for quantified lax logic (Goldblatt, J. Log. Comput. 21(6))`：用覆盖系统给量化 lax 逻辑做代数表示，完备性走表示定理，而不是构造性的 Henkin 证明。
- `[2026] Cover semantics beyond distributivity (de Groot & Valliappan, CSL 2027)`：删掉前序，用覆盖关系给非分配格逻辑构造性证明完备性与正规化，并嵌入经典单调模态逻辑 MS4。[卡片](../../Cards/Paper/2612.07785--cover-semantics-beyond-distributivity.md)

## 🔗 相关概念（3 个）

- `Boolean Algebra`：分配律是它的定义性条件之一；拿掉它只剩一般格，∩/∪ 不再互相分配。
- `CNF / DNF`：范式化的可行性直接依赖分配律；非分配逻辑里没有「把所有公式化成子句集」这一步。
- `Kripke semantics`：前序（世界可细化）这个假设把分配律写死；覆盖语义正是为了绕开前序才设计出来的。
