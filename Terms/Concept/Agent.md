---
term: Agent
full_form: LLM Agent
folder: Concept
definition: 以大模型为决策内核、带工具与状态的执行循环
tags: [agent, llm, tool-use, planning, autonomy]
stage: agent
year: 2023
problem: "因为单次 LLM 调用无法在环境反馈中修正，所以需要「循环+工具+状态」把生成变成可闭环执行"
relation:
  - type: requires
    target: PLM
    strength: hard
    confidence: high
    evidence: inferred
    note: "Agent 的决策内核是语言模型；没有 LLM 驱动，循环就退化成规则脚本"
  - type: requires
    target: MCP
    strength: soft
    confidence: medium
    evidence: inferred
    note: "工具接入可走 MCP 标准化，但原生 function calling 亦可，故为 soft"
  - type: requires
    target: CoT
    strength: soft
    confidence: medium
    evidence: inferred
    note: "Agent 的 ReAct 循环把 CoT 推理链与工具动作交替；CoT 提示非必需，但显著影响多步推理质量"
  - type: contrasts_with
    target: TOC
    confidence: medium
    evidence: card
    note: "都叫 AI 对话产品：Agent 以完成任务为目标，TOC 以拟人陪伴为目标，评测口径相反"
  - type: related_weak
    target: PDDL
    confidence: medium
    evidence: inferred
    note: "经典规划的状态-动作-目标模型是 Agent 循环的思想源头；LLM agent 用语言与工具替代符号搜索"
    status: proposed
status: asserted
storage_path: Terms/Concept/Agent.md
---

## 📖 详细定义

- **Agent（智能体）** 以大语言模型为决策内核，把「观察 → 推理 → 调用工具 → 观察结果」串成一个可持续的循环，并在循环之外维护目标、状态与记忆。
- 和一次普通 LLM 调用（prompt → 回答）相比，差别不在模型，而在外面那层控制结构：**循环**（多步、可重试、能根据反馈改计划）、**工具**（能读环境、能改变环境）、**状态**（跨步保存中间结果与记忆）、**目标**（自己判断何时停）。
- **ReAct** 是这一形态最经典的实现：CoT 的推理链与 tool call 交替展开，用观察结果修正下一步。没有这层循环，模型只能"说"而不能"做"，也无法在错误发生后自我纠正。

## 实际应用

- 编码/运维助手（读写文件、跑命令、提 PR）、研究型 agent（检索 → 阅读 → 汇总）、流程自动化（工单、RPA 的 LLM 版）。
- 工程上 agent = 模型 + 工具 schema + 循环控制（步数预算、终止条件、错误恢复）+ 沙箱；工具接入协议层是 MCP，框架层有 Agents SDK、LangGraph、AutoGen 等。
- 关键取舍：循环越长能力越强，延迟与成本越不可控；评测也要从「答案对错」转向轨迹，见轨迹导向评测。

## 🔬 前沿研究（2 项）

- `[2022] ReAct: Synergizing Reasoning and Acting in Language Models`：推理与动作交替，确立 agent 循环范式（检索关键词：ReAct reasoning acting）。
- `[2024] Model Context Protocol`：工具发现与调用的标准化，让工具层一次封装、多客户端复用（检索关键词：MCP tool use protocol）。

## 🔗 相关概念（3 个）

- `PLM`：内核——agent 每一步决策都由语言模型给出，模型能力决定循环质量。
- `MCP`：工具层标准化——一次封装、多客户端复用；没有它也能用原生 function calling。
- `PDDL / 经典规划`：思想源头——状态-动作-目标的形式化早于 LLM；agent 用语言与工具替代了符号搜索。

## ⚖️ 优缺点

- **优点**：① 能用外部工具突破模型的知识与权限边界；② 多步循环可自我纠错，完成单次调用做不到的长任务。
- **缺点**：① 延迟、成本与不确定性随步数放大；② 错误会沿轨迹累积，需要沙箱、预算与可观测性兜底。
