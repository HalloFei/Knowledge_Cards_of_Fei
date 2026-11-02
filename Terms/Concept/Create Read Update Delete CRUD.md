---
term: CRUD
full_form: Create Read Update Delete
folder: Concept
definition: 对数据资源进行增、查、改、删的四类基础操作
tags: [crud, api-design, persistence, database]
stage: other
year: null
problem: "因为增删改查把业务行为压平成字段操作，所以撤销、审批与状态机语义在持久化层无处安放"
relation: []
status: asserted
storage_path: Terms/Concept/Create Read Update Delete CRUD.md
aliases: [增删改查, CRUD 操作]
---

## 📖 详细定义

- CRUD 是 Create（创建）、Read（读取）、Update（更新）、Delete（删除）四个动作的首字母缩写，描述一个数据实体从生到灭被操作的完整生命周期，是持久化层与接口设计的**最小完备操作集**：Read 不改变状态，C/U/D 覆盖所有状态变更。
- 注意 `R = Read`（读取），不是 Retrieval（检索）——那是 RAG 里的 R。该词源自 1970 年代数据库文献中的 CRUD matrix，随 SQL 与 REST 成为后端通用语。
- 它是一组语义约定而非实现规范：`PUT` 全量替换与 `PATCH` 局部更新都算 Update，`upsert` 是 C+U 的融合，软删除是 Delete 的延迟实现。

## 实际应用

- 后端接口与 ORM/SDK 的默认骨架：REST 映射为 `POST / GET / PUT·PATCH / DELETE`，GraphQL 对应 `Query / Mutation`，管理后台几乎等价于「CRUD 页面生成」。
- 当前主流但非唯一：Event Sourcing、append-only 日志与 CQRS 用不可变事件替代原地 U/D，在审计与回放要求高的系统里逐步替代纯 CRUD。
- Agent / harness 语境下，「可 CRUD 的 harness」指把 memory、知识库条目、工具、任务状态等对象开放为可增删改查的资源，运行时即可维护而无需改代码；评测侧则有 CRUD 式基准考察模型/agent 对数据库的读写能力。

## 🔬 前沿研究（2 项）

- `[2024] CRUD-RAG`：面向中文 RAG 的综合基准，按增/删/改/查四类知识库操作组织问答任务，显式检验检索增强在知识变更下的鲁棒性（检索关键词：CRUD-RAG benchmark）。
- `[2023] BIRD`：大规模真实数据库上的 text-to-SQL 基准，直接考察模型生成可执行 SQL（含增删改查语句）的能力，推动「让模型/DB agent 正确操作数据」的评测（检索关键词：BIRD text-to-SQL benchmark）。

## 🔗 相关概念（3 个）

- `REST`：把 CRUD 映射到 HTTP 方法，是 CRUD 最常见的 Web 封装；REST 还管资源标识、超媒体与无状态，CRUD 只管四类操作。
- `ORM`：以对象方法（create / find / update / delete）封装 CRUD，屏蔽 SQL 细节，但操作语义不变。
- `Event Sourcing`：用 append-only 事件流取代原地 Update/Delete，是 CRUD 的替代范式——状态由事件回放重建，牺牲读写简单性换取审计与可重放。

## ⚖️ 优缺点

- **优点**：1. 最小完备、心智模型通用，SQL / HTTP / ORM / SDK 生态全部按它对齐；2. 权限、审计、缓存、限流等横切能力可以按四类操作统一切面治理。
- **缺点**：1. 把领域行为压平成「改字段」，容易催生贫血模型，撤销、审批、状态机等业务语义无处安放；2. Delete 不可逆、Update 丢历史，需软删除 / 审计日志 / 事件流等额外机制补救。
