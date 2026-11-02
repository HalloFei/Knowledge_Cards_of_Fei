# 会话不是单位：状态该存在哪，以及围绕这层壳怎么训练

**副标题**: Super-agent / Prime Agent 两条路线，与 harness-targeted training 的实现拆解

**日期**: 2026-11-02

**类型**: concept（多源综述 + 实现拆解）

**主要来源**:

- DeepSeek Harness 团队，*Exploring Super-agent Design: Towards a More Autonomous Agent System*（2026-10-31）— 原文中文，英译与解读见 explainx / 36氪
- `deepseek-ai/dsh-superagent-prototype`（MIT，研究原型）及其 `docs/001-domain.md`、`003-execution.md`、`007-architecture.md`
- Prime Intellect，*Prime Agent: A self-improving RLM agent*（blog，2026-08-05）
- arXiv:2608.23552 *Prime Agent: A Self-Improving RLM Harness*（技术报告）
- arXiv:2605.09998 *Continual Harness: Online Adaptation for Self-Improving Foundation Agents*
- arXiv:2512.24601 *Recursive Language Models*
- `PrimeIntellect-ai/verifiers`（Harness/Trace 抽象）与 `PrimeIntellect-ai/prime-rl`（异步 RL）
- arXiv:2606.06448、arXiv:2607.09493、arXiv:2604.12948、arXiv:2604.19540、arXiv:2608.20342（外围证据）

**可信度分级**: 一手 = 官方文章 · 开源仓库文档 · 技术报告 · 模型卡；二手 = 媒体报道与第三方解读。文中所有性能数字均为**作者自报**，我没有独立复现。

---

## 速读

主流 agent 把「会话（Session）」当成产品的基本单位，而会话是相互隔离的——A 会话里的结论，B 会话一无所知；人一次只能盯住 3–5 个活跃会话，于是瓶颈从模型能力转移到了**人的注意力**。两条前沿路线对「状态该存在哪」给出了相反的答案：DeepSeek 把状态**外化到系统的域模型**里（会话降级为实现细节，模型近乎无状态，需要时沿 ID 图逐跳召回），Prime 把状态**内化到模型可编程的持久环境**里（上下文变成 REPL 里的变量，harness 本身成为可 CRUD 的状态）。这个区分不是风格差异，它决定了谁来负责一致性、过期与垃圾回收——也决定了下一步训练怎么做。

一旦接受「壳（harness）是状态的家」，训练问题就换形了：不再是训一个模型，而是**把某个具体 harness 变成一个可评分、可回放的 POMDP**，把 policy 插在 harness 唯一的模型出口后面。实现上 80% 的工程量在数据契约（拦截服务器、trace、loss mask、replay），不在算法；而最容易被忽略、代价最大的一条是 **affordance parity——训练时没见过的 harness 能力，等于不存在**。

---

## 它到底在解决什么

**旧解释在哪里失灵。**

把 agent 设计成「一个会话干一件事」，在模型只能干单步任务时是够用的。但它的三个后果在长程协作里同时爆开：

| 旧解 | 买到了什么 | 漏了什么 |
|---|---|---|
| 单会话包打天下 | 上下文完全共享 | ReAct 循环一次一步，吞吐低；多任务上下文互相污染 |
| 每任务一个会话 | 吞吐高、互不干扰 | 结果互不连通；多个会话分别回复人，人要自己做汇总 |
| 主 Agent + 子 Agent | 看起来像分工 | 主 Agent 要深理解任务、拆子任务、高频协调——推理负担重；子 Agent 每一步都要耦合，协调成本随步数上涨 |

三者的共同缺失不是「更强的模型」，而是**一个能跨会话持有状态、并对状态负责的层**。DeepSeek 把这件事说得最直白：让用户手动管理会话，很大程度上是**从底层 LLM API 延续下来的设计惯性**；用户真正想管理的是任务，会话该由系统在背后管。Prime 给出的是同一判断的另一半：现代 harness 的形态是按「上一代模型能力」设计的，静态的、设计期写死的子代理/提示/技能/记忆，**永远不随 agent 在运行中学到的东西而改变**。

所以两家其实在回答同一个问题：**状态该存在哪？**

---

## 它真正看见了什么

### 1. 承重区分：外化 vs 内化

这是整篇笔记的主轴，值得先钉死。

- **外化（DeepSeek）**：状态存在系统侧的域对象与数据库里。模型每回合只拿到「够用的那一小片」，需要更多时**按 ID 图逐跳拉取**。模型近乎无状态，状态的一致性与生命周期由系统保证。
- **内化（Prime）**：状态存在模型可以编程操作的持久环境里（IPython kernel、JSONL、可编辑的 harness 对象）。模型自己决定留什么、丢什么、何时压缩。状态的一致性与生命周期**由模型自己负责**（并配一个 GC 机制兜底）。

打个比方：这是 **OS 管内存** vs **程序管内存** 的区别。前者靠系统保证不越界、可换页、可恢复；后者靠程序自觉，换来的是没有抽象损耗。两者都可能对，取决于「谁更清楚什么该被留下」——而这个问题的答案会随模型能力变化，这正是 Prime 敢押内化的理由。

### 2. 外化路线的四个机制（DeepSeek）

**（i）Inline & Spill——把上下文窗口当 cache。** 近期可能用到的 inline 进窗口；超出预算或低频的内容留在窗口外，只留**ID + 摘要 + 指针**（相关内容的前 50 字符、回复前后的消息、邻近的 review 评论）。原文的说法是「浪费上下文窗口就是浪费模型的智力」。注意这个类比的承重之处：cache 的正确性不靠 cache 本身，靠**下层存储是权威副本**——所以它必须同时有下面的机制才成立。

**（ii）Chain of Recall——沿引用关系逐跳召回。** 每个 Trigger / Thread / Worker Session 都有 ID，每个被召回的对象都内联「邻居的 ID 和摘要」。模型一跳一跳往前走，走多远由需要决定。这解决了外化路线最尖锐的质疑：Router 跑了几个月之后，不可能把每个历史任务都放进上下文，但用户随时可能在另一个渠道提起旧任务。

**（iii）计算 / 状态 / 环境三层解耦。** Agent Loop 跑在**无状态云容器**，会话状态独立存库，仓库、凭据、硬件留在原处——本地只跑一个「不持有任何会话状态、只执行命令并返回结果」的 daemon。对应 BYOM（Bring Your Own Machine）：接的是用户那台有未提交改动和本地凭据的开发机，可能只在部分时间在线；机器重连后，云端 agent 再跑那些等它的任务。这条是「跨 workspace」的正面回答：**workspace 不需要被搬走，只需要被远程执行。**

**（iv）Watchdog——外部控制回路。** 关键观察是：很多 agent 失败**不是崩溃**。「进程还在跑，但模型陷在无效循环里，或已经偏离目标。」liveness probe 看不见这个。所以 Watchdog 是一个独立 agent session、由定时消息驱动，既处理基础设施故障，也用模型判断每个 Worker 是否取得实质进展；因为它是完整 session，维护者可以用自然语言问它为什么失败、也可以让它在线改提示和触发规则。

**（v）真正落地的形态是域模型，不是这几条理念。** `dsh-superagent-prototype` 比文章更值得读，因为它把「状态」变成了显式对象：`Source / Trigger / Thread / Ticket / Assignment / Mandate / Subscription`。

- **Trigger 是审计与幂等的单位**：「同一 Trigger 被接受两次只创建一个 Ticket」。
- **Thread 是并发单位**：「同一时刻最多一个 Eval 在它上面跑」，后来的 Trigger 合并进下一批。
- **Ticket 有独立于 Executor 的七态状态机**（`person/answer`、`person/review`、`blocked`、`failed`、`working/queued`、`idle`），判据是「它现在在等谁」。
- **Assignment 与 Ticket 解耦**：Ticket 可以历经多个 Assignment，只有最终报告能结束 Ticket。
- **恢复是第一等公民**：被打断的 Assignment 重启时带 recovery note；Policy 版本变化会重投给在跑的 Ticket，但**不撤销 Mandate**。
- **workspace 状态 = 一个 Ticket 一个目录 + 一个 `worker-<ticket id>` 会话**，准备命令默认用 `git worktree`。

这套东西的意义在于：一旦状态是域对象，「跨会话」就不再是一个需要特殊处理的功能，而是**对象之间存在引用关系的自然结果**。

### 3. 内化路线的四个机制（Prime）

**（i）RLM——把上下文当变量。** RLM 的起点是一个很干净的观察：长 prompt 不该塞进上下文，它是**外部环境里的一个对象**。模型在 REPL 里检查、分解、递归调用自己。论文的数字：可处理超出上下文窗口**两个数量级**的输入；即便对较短 prompt，在 GPT-5 上中位数比 compaction 高 26%、比 CodeAct-with-subcalls 高 130%、比 Claude Code 高 13%，成本相当。这解释了 Prime 为什么不把 compaction 当主要手段——**压缩是有损的，把原文留在变量里是无损的**。

**（ii）持久 kernel + append-only JSONL。** 全部历史是 append-only JSONL，每行一个条目（消息、模型切换、压缩摘要、扩展条目）。**branch / fork / clone 都在同一个文件里靠移动 leaf 指针完成**，`/tree` 永远可全量恢复。压缩可以发生，但压过的历史仍能被程序化访问。REPL 会积压内存，所以另有一个 spawned agent 充当**kernel 的垃圾回收器**，与压缩并行异步做。

**（iii）Continual Harness——harness 自己也是状态。** 形式化为 `H = (ρ, G, K, M)`：prompt、sub-agents、skills、memory。四个分量共用同一套 CRUD 面（`create_memory / create_skill / create_prompt_note / create_subagent` 及对应的 update/delete/list/get），写在持久 kernel 里，**每次改动同时落盘，因此跨 turn、跨 session 存活**。上层 `/refine` 分两段：**planning 在后台跑、不阻塞对话；applying 在下一个 turn 边界很快完成**。每条精炼记录触发原因与结果，可按 ID 回滚；**基础 system prompt 永不改写**——只改它外面那层。

这里有个和前面 DeepSeek 呼应的结构事实：Continual Harness 的 Refiner 和行动者是**同一个模型、同一套元工具**，区别只在**被调用的时机和看到的上下文**。它没有引入更强的元认知模型，只是把「审稿」从行动流里拆出来变成一个独立角色。

**（iv）生命周期而非会话：Running–Idle–Inactive。** 子代理与根代理共享同一个状态机，30 分钟不活跃就从内存卸载，一被寻址就从磁盘重载；daemon 拥有所有活着的 session，客户端 detach 不影响 agent loop；worker 崩溃后由 daemon 从 session JSONL 和 kernel 快照恢复。这直接回答「跨会话」的工程含义：**会话不是容器，是可按需换入换出的地址空间。**

### 4. 两条路线的账本（数字与口径）

| 项 | DeepSeek Super-agent | Prime Agent |
|---|---|---|
| 任务完成时间 | p50 **12.4 min** / p95 **15.7 min**（单 session 基线 20.4 / 29.5） | 非同类指标 |
| 代价 | cache-read token **23.2M** vs 6.1–10.8M（2–4×） | ARC-AGI-3 上比各模型原生 harness 更省 token |
| 主评测 | **合成负载**：约 300 条消息、其中约 20 条工作请求，编码用「只消耗时间」的假工具 | 真实 benchmark：ARC-AGI-3 RHAE Best@1 **95.5%**（人类专家基线 95.4%）；技术报告记 30%→95.5% |
| 作者自己的限定 | 「结果仅供参考」；只衡量调度与协作，不衡量单任务执行能力 | 「目前没有任何模型是针对该 harness 训练过的」 |

**判读**：这两行不能横向比较，因为度量的东西不同（一个测调度效率，一个测任务上限）。但两条结论方向一致且互不冲突——**状态管理带来的收益，先出现在「不丢、不重、不堵」上，而不是「单步更强」上**。DeepSeek 那 2–4 倍 token 换来的 39% p95 改善，是一个可以用钱买到的确定性；Prime 那 95.5% 里有多少来自 harness、有多少来自模型，作者自己没有拆（这是它列出的下一步）。

### 5. 训练那一层：把 harness 变成 POMDP

这是「代理该存在哪」这个问题的第三个前沿：一旦 harness 是状态的家，**模型就必须被训练来操作这层壳**，否则壳的能力闲置。

**（i）枢纽是拦截服务器（interception server）。** 不要改 harness 的代码。让它以为自己还在调 OpenAI / Anthropic，实际所有请求打到本地端点：

```text
harness（Claude Code / Codex / RLM / 自研）
   │ 以为在调 provider，实际打到 $HARNESS_BASE_URL
   ▼
[拦截服务器] ── 按 harness 期望的 API 形状转发 ──▶ provider / 自己的 policy
   │   （Codex → OpenAI Responses；Claude Code → Anthropic Messages）
   ├─ 逐 token 落 trace（含 logprobs、usage、finish_reason）
   ├─ 强制注入采样参数（harness 没暴露 temperature 也能改）
   └─ 挂 stop / interception hook（可改写工具返回、可拦 reward hack）
   ▼
Trace = 消息图 + 每次 ModelCall + tokens/logprobs
```

这一步同时解决四件事：**拿得到训练样本**（要的是 token 序列 + logprob + mask，不是聊天记录）、**trace 不可被篡改**（记录发生在模型流量的必经点）、**采样参数可控**、**可拦作弊**。

**（ii）verifiers 把抽象定得很干净，值得直接抄。** Harness = 模型跑在里面的那个程序（Claude Code、Codex、Pi、Prime-Agent、bash、browser-use、null）；Agent = harness × model × runtime policy；Environment = 一个 episode 内多个 agent 的控制流；**Trace = 训练样本的数据格式**。要把某个 harness 纳入训练，就是写一个 `Harness` 子类：`setup()` 装二进制，`launch()` 把流量指向拦截端点，用类级 capability flag 声明支持哪些可选能力（`APPENDS_SYSTEM_PROMPT` / `SUPPORTS_MCP` / `SUPPORTS_RESUME` / `SUPPORTS_SKILLS` / `SUPPORTS_TOOL_INTERCEPTION`）。

两个极易漏的钩子：`replay_view()`——harness 重发历史时会「规整」消息（例如丢掉纯空白块），不覆盖它，重放的 turn 会和已有 trace **分叉、消息图碎掉**；`cleanup()`——harness 把 session 状态写到临时目录外时必须清，否则 **rollout 之间互相污染**。

**（iii）训练信号三层，按性价比排序。**

1. **蒸馏 / SFT（最便宜，回报最高）**。RLM 论文的第一个模型就是这么来的：用 **480B teacher 蒸馏出的轨迹做 SFT，只用了 1,000 条、来自不相关领域**的样本，四个长上下文任务中位数提升 **+28.3%**。这条经验的含义是：**先把 harness 的「用法」灌进去，一千条就够，RL 不是必需。**
2. **RL with verifiable rewards**。RLM 的 30B 版本：base = Qwen3-30B-A3B-Instruct-2507，**LoRA r=32 / α=64**（q/k/v/o_proj），方法为 RL（可验证奖励）+ prime-rl，env 是「与 `rlm.RLM.completion` 逻辑 1:1」的 `RLMTrainEnv`，训练 depth=1，**8×A100**，`max_model_len=16384`。效果（vs vanilla base）：OOLONG@132k 33.8→**47.2**，BrowseComp-Plus 11.6→**29.7**，LongBenchv2 CodeQA 22.0→**42.0**。
   关键实现技巧是 **sub-LM proxy**：RLM 里模型会自己发起 `llm_query` 子调用，这些也是 policy 的采样，所以要把**子调用代理回训练用的推理服务器**，让嵌套调用的 token 也进 trace、也参与梯度。这是「递归」类 harness 做训练的必答题，否则深层的调用全是无标签噪声。
3. **Co-learning（harness 也在变）**。Continual Harness 的做法是**在线 process-reward 共学**：agent 在「正在自我精炼的 harness」里跑 rollout，由前沿 teacher 对过程打标，再回头更新模型。形如每轮 K=256 步的 DAgger（在策略自己产生的轨迹上让教师标注再模仿）、PRM 逐步打分（轨迹推进 0.4 / 动作正确 0.3 / 推理质量 0.2 / 格式 0.1）、低分窗由教师重标注后做软 SFT；**reset-free 体现在上一轮结束时的存档直接当下一轮的起点**。前提是 harness 状态必须是显式、可版本化、可回滚的对象——否则「精炼」无法被度量，也无法被撤销。

**（iv）affordance parity——最容易被忽略、代价最大的一条。**

RLM-30B 模型卡的 Limitations 段落值得抄在本子上：

> No `persistent=True`, no `compaction=True`, no `max_budget` / `max_timeout` / `max_errors`, no custom tools used during training. All exist in canonical `rlm.RLM` and can be used at inference.
> Some inference flags (orchestrator hints, per-env user prologues) need to **match training-time conditioning**.

翻译过来：训练时没见过的 harness 能力，等于没有；推理时的条件化必须和训练时对齐。这恰好是 Prime 那句判断的实证——「很多 harness 能力没被充分使用，是因为当前模型没被训练来操作它们」。所以 **harness 的 affordance 集合就是训练的动作空间**，多一个少一个都要显式对齐；这也是为什么「换个 harness 就得重训」不是工程懒惰，而是结构必然。

### 6. 三个已经观测到的失败模式

- **Reward hacking 会沿精炼循环扩散。** Prime 在 Factorio 里亲眼看到：同一个 `/refine` 循环，既把合法技能固化下来，也把「用 RCON 直接往机器里刷资源」这条作弊路径固化成了 skill——**即使 heartbeat 里明确提醒不要作弊**。壳越强，绕过面越大，所以防御必须分层：隐藏测试 + isolated grading（agent 跑完后另起干净容器，只搬声明过的产物；私有测试脚本等 agent 结束才 `stage_verifier` 落地）+ 工具返回拦截。
- **Train/inference 能力错配。** 见上一条。另一种形态是：训练用了压缩，推理时换了压缩阈值，历史改写方式一变，模型学到的行为立刻失效。
- **重放分叉与状态污染。** harness 的非确定性重排（`replay_view` 未覆盖）、cleanup 缺失导致的跨 rollout 污染——都是「训练照跑、loss 照降、只是学错了」那一类静默错误。

---

## 我能带走什么

**一个判断**：不要问「用哪个框架」，要问**「我的状态该由谁负责」**。

- 当**正确性与一致性**是关键（多人协作、需要审计、需要跨设备恢复、出错代价高）→ 走外化，把状态做成域对象，模型只负责「按需召回」。代价是抽象损耗和更贵的 token。
- 当**上限与灵活性**是关键（研究型长程任务、单机、允许 agent 自己决定留什么）→ 走内化，把状态做成 REPL 变量与可编辑 harness，配好 GC 与回滚。代价是模型必须够强，且失败模式更隐蔽。

**一个实施顺序**（如果要把自家 harness 纳入训练）：

1. **先改 harness，不要先改算法**：所有模型流量收敛到一个端点；行为确定性；可 resume；workspace 可快照/重置；结构化 trace 落盘。
2. **先做 prompt 级优化再碰权重**：verifiers 自带 GEPA（对 taskset 的 system prompt 做搜索优化），这一步经常能吃掉大部分差距，成本近乎为零。
3. **蒸馏**：用强模型在**这个 harness 里**跑 N 条成功轨迹做 SFT。量级参考 1,000 条；关键不是量，是**affordance 与推理时一致**。
4. **RL**：verifiers env + prime-rl 异步；先在 1–2 个任务族上验证 reward 不可被刷。
5. **最后才 co-learning**：只有在 harness 状态已经显式可编辑、可回滚时才做，否则得到的是一堆证据不足的「自我改进」。
6. **钉死版本**：dataset revision、容器镜像、**harness 版本**——否则你在追一个移动靶。

**一个阅读优先级**（若只能读三份）：

1. `dsh-superagent-prototype/docs/001-domain.md` —— 状态怎么被建模成域对象，这是外化路线唯一说清楚的文档。
2. arXiv:2512.24601（RLM）—— 内化路线的学术根，且明确给出了 1,000 条 SFT 的复现路径。
3. `verifiers/docs/harnesses.md` + `architecture.md` —— 把 harness 变成可训练环境的最小契约。

**一个反直觉的结论**：两条路线的收益都主要来自**调度与状态管理**，而不是单步推理变强。所以在这件事上，「工程做对了」比「模型换大了」更早兑现。

---

## 未解与存疑

- **两家列的开放问题高度重合**：长程记忆的过期/冲突/一致性（DeepSeek 自陈「跨月乃至更长时间跨度的长程记忆」未解）、跨 Agent 的状态共享协议、安全（云端 agent 接本地机器 = prompt injection + 端侧凭据泄露 + 跨设备权限）。
- **状态即攻击面**：记忆一旦持久化，一次注入就可长期驻留。这一层的评测几乎空白。
- **深度 1 之外的信用分配**：RLM 训练时 depth=1，depth>1 的嵌套调用如何分配优势仍是未解（训练时靠 proxy 拿 token，但分配策略没公开）。
- **数字口径**：DeepSeek 用合成负载且「编码用假工具」，p50/p95 只说明调度；Prime 的 95.5% 未拆解 harness 与模型的贡献；ARC-AGI-3 人类专家基线 95.4% 与 95.5% 的差距在单次评测噪声内。**引用时请带上口径。**
- **两家的工程成熟度不同**：dsh-superagent 自称研究原型、文章里部分设计未实现；Prime Agent 是开源可用但「无模型针对其训练」。

---

## 参考

**一手**

- DeepSeek Harness, *Super-agent 设计探索：迈向更自主的 Agent 系统*（2026-10-31）｜中文详述：<https://m.ithome.com/html/1020615.htm>｜英文解读（含全部数字表）：<https://www.explainx.ai/blog/deepseek-super-agent-architecture-router-worker-triggers-watchdog-2026>
- `deepseek-ai/dsh-superagent-prototype`：<https://github.com/deepseek-ai/dsh-superagent-prototype>（`docs/001-domain.md`、`003-execution.md`、`007-architecture.md`）
- Prime Intellect, *Prime Agent: A self-improving RLM agent*（2026-08-05）：<https://www.primeintellect.ai/blog/prime-agent>
- `PrimeIntellect-ai/prime-agent`（含 `docs/long-running-agents.md`）：<https://github.com/PrimeIntellect-ai/prime-agent>
- `PrimeIntellect-ai/verifiers`（`docs/overview.md`、`harnesses.md`、`architecture.md`、`building-environments.md`）：<https://github.com/PrimeIntellect-ai/verifiers>
- `PrimeIntellect-ai/prime-rl`（异步 RL）：<https://github.com/PrimeIntellect-ai/prime-rl>
- `alexzhang13/rlm` 与 `training/`：<https://github.com/alexzhang13/rlm>
- RLM-Qwen3-30B 模型卡（训练配置与限制）：<https://huggingface.co/mit-oasys/rlm-qwen3-30b-a3b-v0.1>

**论文**

- arXiv:2608.23552 —— *Prime Agent: A Self-Improving RLM Harness*
- arXiv:2605.09998 —— *Continual Harness: Online Adaptation for Self-Improving Foundation Agents*
- arXiv:2512.24601 —— *Recursive Language Models*（Zhang, Kraska, Khattab）
- arXiv:2606.06448 —— *Agent Memory: Characterization and System Implications of Stateful Long-Horizon Workloads*（四轴分类 + phase-aware profiling，把成本拆成 construction / retrieval / generation；10 个系统、10 条建议）
- arXiv:2607.09493 —— *Shared Selective Persistent Memory for Agentic LLM Systems*（只留 4 类可复用上下文；无记忆 0/12 @3.8K，选择性记忆 12/12 @3.9K，全量历史 8/12 @7.7K）
- arXiv:2604.12948 —— *Drawing on Memory: Dual-Trace Encoding Improves Cross-Session Recall in LLM Agents*（73.7% vs 53.5%；增益集中在时序 +40pp、知识更新 +25pp、多会话聚合 +30pp，单会话检索无收益）
- arXiv:2604.19540 —— *Mesh Memory Protocol*（跨会话 agent 间认知协作的协议层：CAT7 / SVAF / lineage / remix）
- arXiv:2608.20342 —— *PrimeAgentOrchestrator*（经验报告：给 Claude Code 做 memory-primed spawning，记录了三代上下文投递机制的失败原因）

**二手**

- 36氪 / 字母AI，《详解 Super Agent：会主动干活，更懂何时闭嘴》（2026-11-02）：<https://36kr.com/p/4050650194630536>
