# 自动化科研 / Auto-Research 开源项目清单（GitHub）

> 整理日期：2026-12-15。Star 数为当日通过 shields.io / GitHub API 查询（个别来自 RISE 目录 2026-11 的评分记录）；增长很快，仅供参考。
> 注意：本领域 2026 年变化极快，很多项目是「研究原型」而非成熟工具，输出论文常有幻觉、数据不可复现等问题，建议先在小任务上试跑。

## 0. 先收藏这些「活目录」（持续更新，省得自己追）

| 目录 | 说明 |
|---|---|
| [bhanneke/RISE](https://github.com/bhanneke/RISE) | Research Information Systems Engineering：对 110+ 个 agentic-research 系统按生命周期覆盖、自主性、开放性、可复现性等 12 项打分，含逐项目 YAML 与对比矩阵（`docs/projects/index.md`）。查"有哪些系统 + 谁更靠谱"最快。 |
| [handsome-rich/Awesome-Auto-Research-Tools](https://github.com/handsome-rich/Awesome-Auto-Research-Tools) | 精选开源自动化科研项目，分 6 类（端到端系统 / deep research / 实验实现 / 写作 / 技能包 / 列表），star 数 2026-12-08 校准，有中文版 README_CN。 |
| [webfuse-com/awesome-autoresearch](https://github.com/webfuse-com/awesome-autoresearch) | 受 Karpathy `autoresearch` 启发的自动改进循环 / 科研 agent 索引（平台移植、领域适配、评测、案例）。 |
| [ai4s-research/awesome-ai-for-science](https://github.com/ai4s-research/awesome-ai-for-science) | AI for Science 工具、库、论文、数据集总览。 |
| [DavidZWZ/Awesome-Deep-Research](https://github.com/DavidZWZ/Awesome-Deep-Research) | Deep Research 产品、开源实现、论文、benchmark 合集。 |

---

## 1. 端到端 AI Scientist（想法 → 实验 → 论文 → 自审/评审）

| 项目 | Star | 做什么 / 特点 | 备注 |
|---|---|---|---|
| [karpathy/autoresearch](https://github.com/karpathy/autoresearch) | ~102k | Karpathy 的极简「自动研究」模板：外部 coding agent 按 `program.md` 反复改 `train.py`，每次跑固定 5 分钟 nanochat 单卡训练，按 val bits-per-byte 保留/丢弃改动。 | 这不是论文写作工具，而是整个 "autoresearch" 类别的起点/模板；无 orchestrator、无 license 文件、2026-03 后停止更新，但 star 与 fork 数说明其影响力。 |
| [wanshuiyin/Auto-claude-code-research-in-sleep (ARIS)](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | ~20.9k | Markdown-only 的科研技能包 + CLI；可挂到 Claude Code / Codex / Cursor / OpenClaw 等任意 agent；核心是「跨模型对抗评审」：执行模型与 reviewer 来自不同模型家族；含 Research Wiki 持久记忆、多阶段证据核查、5 轮科学编辑、数学证明检查、PDF 视觉检查。 | MIT；[arXiv:2605.03042](https://arxiv.org/abs/2605.03042)。当前最火的 Claude-Code 原生科研 harness 之一。 |
| [aiming-lab/AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw) | ~15k | 23 阶段自主/人在环科研管线：idea → 文献 → domain 实验 → 多 agent 评审 → LaTeX 论文；支持 Claude Code / Codex / Copilot / Gemini / Kimi 等 ACP 后端；6 种人类介入模式；VerifiedRegistry 反造假 + 实验诊断修复循环。 | UNC/aiming lab；MIT；[arXiv:2605.20025](https://arxiv.org/abs/2605.20025)。论文声称 ARC-Bench 上比 AI Scientist v2 高 54.7%（自报）。 |
| [SakanaAI/AI-Scientist](https://github.com/SakanaAI/AI-Scientist) | ~15k | 开山之作 v1：ideation、写代码、跑实验、写论文、自动评审，固定模板（NanoGPT / 2D Diffusion / Grokking）。 | [arXiv:2408.06292](https://arxiv.org/abs/2408.06292)；据 Sakana/awesome 列表，该工作 2026 年发表于 Nature。 |
| [SakanaAI/AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | ~7.6k | 模板无关版本：progressive agentic tree search（BFTS）+ 实验管理 agent，达到 workshop 级论文。 | [arXiv:2504.08066](https://arxiv.org/abs/2504.08066)。 |
| [SakanaAI/AI-Scientist-v3](https://github.com/SakanaAI/AI-Scientist-v3) | ~0.9k | 2026-10 发布：把现成 coding agent CLI（Claude Code、Codex、Cursor、OpenCode、Gemini、Pi）当作科学家，从 `task.md` + evaluator 出发，六阶段（任务草稿、调研、消融、密封 final eval、事后分析、写论文）。 | Apache-2.0；[arXiv:2610.18933](https://arxiv.org/abs/2610.18933)。Sakana 官方称其共同发现的 Error Diffusion 论文被 ALIFE 2026 oral 接收（宣传口径）。 |
| [HKUDS/AI-Researcher](https://github.com/HKUDS/AI-Researcher) | ~5.9k | 全自主研究系统：给定详细 idea 或一组参考论文（Level 1/2），从 arXiv/GitHub/HF 收集资源、生成 idea、设计算法、Docker 内实现与实验、迭代验证、分层写论文；配套 Scientist-Bench。 | NeurIPS 2025 Spotlight；[arXiv:2505.18705](https://arxiv.org/abs/2505.18705)。有商业版 novix.science。 |
| [samuelschmidgall/AgentLaboratory](https://github.com/samuelschmidgall/AgentLaboratory) | ~6k | 三阶段（文献综述、实验、报告撰写）的 LLM 多 agent 流程，支持 human-in-the-loop/co-pilot；集成 arXiv、HuggingFace、Python、LaTeX。 | [arXiv:2501.04227](https://arxiv.org/abs/2501.04227)；据 awesome 列表为 EMNLP 2025 Findings。论文宣称每篇约 $2.33（gpt-4o 后端，自报）。 |
| [EvoScientist/EvoScientist](https://github.com/EvoScientist/EvoScientist) | ~5.1k | 自进化 AI 科学家：6 个子 agent（plan/research/code/debug/analyze/write）+ 持久记忆 + 可安装技能/知识包；定位 human-on-the-loop 的 "vibe research"。 | Apache-2.0；[arXiv:2603.08127](https://arxiv.org/abs/2603.08127)；自报多项 DeepResearch/AstaBench 榜首。 |
| [ResearAI/DeepScientist](https://github.com/ResearAI/DeepScientist) | ~3.4k | 本地优先的自主研究工作室：论文/仓库/目标 → 复现 baseline → 长程「假设-验证-分析」循环；Git 分支保存竞争路线和失败结果，Findings Memory 跨会话；输出图、报告、LaTeX/PDF。 | ICLR 2026；[arXiv:2509.26603](https://arxiv.org/abs/2509.26603)。论文披露 funnel 很残酷：~5000 idea → ~1100 实验验证 → 21 个发现，约 20,000 GPU 小时（16×H800）。用 Codex/Claude Code 等作为 runner。 |
| [Technion-Kishony-lab/data-to-paper](https://github.com/Technion-Kishony-lab/data-to-paper) | ~0.8k | 从数据集出发生成透明、可追溯、可验证的论文（分析、解释、文献检索、写作 agent 全程可审计）。 | NEJM AI 2025；[arXiv:2404.17605](https://arxiv.org/abs/2404.17605)。更偏数据驱动实证研究。 |
| [IntologyAI/Zochi](https://github.com/IntologyAI/Zochi) | ~0.3k | 端到端 "artificial scientist"，据称有 ACL 2025 主会论文产出（CS-ReFT 等）。 | MIT；但公开的是早期版本，当前系统已商业化（后继产品 Locus），仓库基本停更；参考价值 > 直接可用性。 |
| [google-research/paper-orchestra](https://github.com/google-research/paper-orchestra) | ~7.7k | 只负责「写-up」：给定 idea + 实验日志 + LaTeX 模板，五个 agent（outline、literature review、section writing、refinement、plotting）产出投稿级手稿；开源了 autorater 评测栈。 | Apache-2.0；[arXiv:2604.05018](https://arxiv.org/abs/2604.05018)；不是官方支持产品，更新少，实验需自己做。 |
| [synthetic-sciences/openscience](https://github.com/synthetic-sciences/openscience) | ~4.5k | 本地自托管的开源科研 workbench（号称 Claude Science 开源替代）：研究/biomed/physics/ml 专门 agent、~292 个 markdown skills、~30 个科学数据库连接器、75+ LLM provider。 | Apache-2.0；2026-07 发布；无 benchmark 验证，runtime 与 OpenCode 相似度争议，非沙箱。 |

### 2026 年新出现、值得关注的端到端系统（其他）

- [InternScience/InternAgent](https://github.com/InternScience/InternAgent)（~1.5k）— 上海 AI Lab；假设生成、实验、论文复现、deep research，跨 run 持久记忆；[arXiv:2602.08990](https://arxiv.org/abs/2602.08990)。
- [PKU-DAIR/AutoSci](https://github.com/PKU-DAIR/AutoSci)（~1.8k）— 北大；记忆中心 + 知识图谱 + web dashboard；[arXiv:2605.31468](https://arxiv.org/abs/2605.31468)。
- [RUC-NLPIR/Arbor](https://github.com/RUC-NLPIR/Arbor)（~1.2k）— 人大 + MSRA；假设树（Idea Tree）+ git worktree 隔离实验 + dev/test 门槛；偏「优化代码/指标」而非写论文；[arXiv:2606.11926](https://arxiv.org/abs/2606.11926)。
- [AgentAlphaAGI/Idea2Paper](https://github.com/AgentAlphaAGI/Idea2Paper)（~1.5k）— Idea2Story 用文献知识图谱把 raw idea 精炼成研究 story；[arXiv:2601.20833](https://arxiv.org/abs/2601.20833)。
- [OpenRaiser/NanoResearch](https://github.com/OpenRaiser/NanoResearch)（~1.3k）— 九阶段 idea→paper，真实本地/SLURM 实验，Evo 模式（技能/记忆/路由跨 run 演化）；[arXiv:2605.10813](https://arxiv.org/abs/2605.10813)。
- [K-Dense-AI/k-dense-byok](https://github.com/K-Dense-AI/k-dense-byok)（~1.5k）— 本地 AI co-scientist：177 个科学 skills、hash-chained lab notebook；[arXiv:2610.00074](https://arxiv.org/abs/2610.00074)。
- [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar)（~6.2k）— 半自动学术助手（文献、编码、实验、写作、投稿、知识管理），多 coding agent 分支。

---

## 2. 实验自动化 / 研究工程（不写论文，擅长跑实验、优化指标）

| 项目 | Star | 说明 |
|---|---|---|
| [microsoft/RD-Agent](https://github.com/microsoft/RD-Agent) | ~16k | 微软 R&D-Agent：研究 agent 提假设 + 开发 agent 写代码执行，真实数据反馈驱动迭代；覆盖数据科学、量化因子/模型演化、Kaggle 自动化、paper-to-code、LLM 微调。 | [arXiv:2505.14738](https://arxiv.org/abs/2505.14738)。 |
| [WecoAI/aideml](https://github.com/WecoAI/aideml) | ~1.7k | AIDE（AI-Driven Exploration）：用树搜索搜索候选 ML 程序，按执行结果与用户指标剪枝；AI Scientist v2 的实验后端之一。 | [arXiv:2502.13138](https://arxiv.org/abs/2502.13138) |
| [Human-Agent-Society/CORAL](https://github.com/Human-Agent-Society/CORAL) | ~1.2k | COLM 2026；多 agent 并行实验，共享 findings/skills，grader 评估，多岛探索与迁移；支持 Claude Code/OpenCode/Codex 等。 | [arXiv:2604.01658](https://arxiv.org/abs/2604.01658) |
| [RUC-NLPIR/Arbor](https://github.com/RUC-NLPIR/Arbor) | ~1.2k | 见上：Idea Tree + worktree 隔离 + held-out 合并门槛。 | [arXiv:2606.11926](https://arxiv.org/abs/2606.11926) |
| [allenai/autodiscovery](https://github.com/allenai/autodiscovery) / [allenai/asta-autodiscovery](https://github.com/allenai/asta-autodiscovery) | ~0.2k / ~0.02k | Ai2 的数据驱动发现 agent：对结构化数据生成假设、写并执行 Python 分析，用 Bayesian surprise 排序发现（MCTS）；可自动跑上百实验。 | NeurIPS 2025；[arXiv:2507.00310](https://arxiv.org/abs/2507.00310)。偏 hypothesis discovery。 |
| [AutoResearch/AutoRA](https://github.com/AutoResearch/AutoRA) | ~0.1k | 行为/脑科学闭环实验框架：experimentalist 提议条件、runner 收集数据、theorist 拟合模型，循环迭代。 | 对「闭环实验科学」有参考价值，但社区小。 |
| [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) / [Aider-AI/aider](https://github.com/Aider-AI/aider) / [SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) | — | 通用 coding agent；现已成为 AI-Scientist-v3、ARIS、AutoResearchClaw、DeepScientist 等系统的执行后端。想自建科研 agent 时经常直接复用它们。 | 非科研专用 |

---

## 3. Deep Research / 文献综述 / 报告写作

| 项目 | Star | 说明 |
|---|---|---|
| [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | ~86k | 字节 DeerFlow 2.0：super-agent harness，研究/编码/报告，子 agent、持久记忆、技能、workspace、定时任务；不是纯论文工具，但常被当作 deep research 基础设施。 |
| [stanford-oval/storm](https://github.com/stanford-oval/storm) | ~32k | 斯坦福 STORM / Co-STORM：Wikipedia 风格长文 + 引用；NAACL 2024。 | [arXiv:2402.14207](https://arxiv.org/abs/2402.14207) |
| [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) | ~31.2k | 自主 web/本地文档深度研究，输出带引用报告（PDF/Word/MD），多 agent 工作流；LangGraph/AG2、MCP。 |
| [Alibaba-NLP/DeepResearch](https://github.com/Alibaba-NLP/DeepResearch) | ~20k | 通义 DeepResearch：开源权重 30B-A3B（30.5B total / 3.3B active），ReAct + IterResearch heavy 模式。 | [arXiv:2510.24701](https://arxiv.org/abs/2510.24701) |
| [Future-House/paper-qa](https://github.com/Future-House/paper-qa) | ~9.8k | PaperQA2：科学文献 agentic RAG，迭代检索、上下文总结、带引用；支持 PDF/表格/图/公式。 | [arXiv:2409.13740](https://arxiv.org/abs/2409.13740) |
| [AkariAsai/OpenScholar](https://github.com/AkariAsai/OpenScholar) | ~1.7k | UW + Ai2：检索增强科学问答 + 自反思 + 来源 grounding；开源 inference、retriever、OpenScholar-8B 训练代码。 | [arXiv:2411.14199](https://arxiv.org/abs/2411.14199)；据 awesome 列表 2026 年发表于 Nature。 |
| [AutoSurveys/AutoSurvey](https://github.com/AutoSurveys/AutoSurvey) | ~0.5k | 自动生成全面文献 survey（检索、大纲、分节、整合、评估迭代），NeurIPS 2024。 | [arXiv:2406.10252](https://arxiv.org/abs/2406.10252) |
| [IAAR-Shanghai/SurveyX](https://github.com/IAAR-Shanghai/SurveyX) | ~1.0k | 从标题 + 检索关键词自动生成领域 survey；[arXiv:2502.14776](https://arxiv.org/abs/2502.14776)。 |
| [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research) | — | LangChain 开源 deep research 框架，可配置 MCP 工具与搜索 API，适合二次开发。 |
| [TIGER-AI-Lab/OpenResearcher](https://github.com/TIGER-AI-Lab/OpenResearcher) | — | 开源 deep-research 训练+推理方案：OpenResearcher-30B-A3B、96K agent 轨迹、browser tools；[arXiv:2603.20278](https://arxiv.org/abs/2603.20278)。 |
| [LearningCircuit/local-deep-research](https://github.com/LearningCircuit/local-deep-research) | — | 本地优先 deep research：多搜索源、文档库、MCP、加密存储；支持 Ollama 等本地模型。 |
| [HKUDS/Auto-Deep-Research](https://github.com/HKUDS/Auto-Deep-Research) | — | AutoAgent 化的 deep research 助手（browser + file workflow）。 |

---

## 4. 领域科学 Agent（生物/化学/材料等）

| 项目 | Star | 说明 |
|---|---|---|
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | ~60.6k | 「把任何 AI agent 变成 AI Scientist」的技能库：177 个已验证 skills + 100+ 科学数据库（bio/chem/medicine/drug discovery），兼容 Cursor/Claude Code/Codex 等。 | [arXiv:2609.00065](https://arxiv.org/abs/2609.00065) |
| [snap-stanford/Biomni](https://github.com/snap-stanford/Biomni) | ~4.2k | 通用生物医学 AI agent：LLM 推理 + retrieval-augmented planning + code execution，覆盖大量 biomedical 子领域；相关论文发表在 Science。 |
| [mims-harvard/ToolUniverse](https://github.com/mims-harvard/ToolUniverse) | ~1.9k | 生物医学/化学/通用科学 API 的统一工具注册表 + MCP server，让 agent 调用；[arXiv:2509.23426](https://arxiv.org/abs/2509.23426)。 |
| [Future-House/robin](https://github.com/Future-House/robin) | ~0.8k | FutureHouse Robin：多 agent 科学发现，文献、数据分析、实验设计；据 awesome 列表 Nature 2026；[arXiv:2505.13400](https://arxiv.org/abs/2505.13400)。 |
| [zou-group/virtual_lab](https://github.com/zou-group/virtual_lab) | ~0.8k | 斯坦福 Virtual Lab：人类研究者 + LLM agent 团队开会式协作；Nature 2025 设计出新的 SARS-CoV-2 nanobodies。 |
| [lamm-mit/SciAgentsDiscovery](https://github.com/lamm-mit/SciAgentsDiscovery) | ~0.6k | MIT：通过多 agent 知识图谱推理自动化科学发现（SciAgents）。 |
| [ur-whitelab/chemcrow-public](https://github.com/ur-whitelab/chemcrow-public) | ~1.0k | ChemCrow：LLM + 化学工具（合成规划、文献、计算等）；Nature Machine Intelligence 2024。 |
| [AstroPilot-AI/Denario](https://github.com/AstroPilot-AI/Denario) | ~0.6k | 多 agent 科研助手（想法→文献→分析→写作），AG2 + LangGraph + cmbagent；天文学背景，跨学科可用；[arXiv:2510.26887](https://arxiv.org/abs/2510.26887)。 |

---

## 5. 论文复现 / 写作辅助 / 评审

| 项目 | Star | 说明 |
|---|---|---|
| [dwzhu-pku/PaperBanana](https://github.com/dwzhu-pku/PaperBanana) | ~8.1k | 学术插图自动化框架（Retriever/Planner/Stylist/Visualizer/Critic），从论文内容迭代生成示意图与图；ICML 2026 Spotlight。 |
| [going-doer/Paper2Code](https://github.com/going-doer/Paper2Code) | ~5.1k | PaperCoder：多 agent（planning/analysis/generation）把 ML 论文变成可运行代码仓库；ICLR 2026；[arXiv:2504.17192](https://arxiv.org/abs/2504.17192)。 |
| [jmiao24/Paper2Agent](https://github.com/jmiao24/Paper2Agent) | ~4.2k | 斯坦福：把论文+代码库变成 MCP servers / 可复用 skills，暴露论文方法为可调用工具；据 awesome 列表 Nature 2026；[arXiv:2509.06917](https://arxiv.org/abs/2509.06917)。 |
| [Paper2Poster/Paper2Poster](https://github.com/Paper2Poster/Paper2Poster) | — | 论文 PDF → 可编辑学术海报（.pptx）；NeurIPS 2025。 |
| [HKUDS/DeepCode](https://github.com/HKUDS/DeepCode) | — | HKU 的 coding agent for research reproduction / software engineering；Paper2Code workflow + 可恢复会话 + 并行 agent。 |
| [AgentRxiv](https://agentrxiv.github.io/)（Agent Laboratory 的协作子项目） | — | 「自主研究协作」：agent 上传/检索彼此的研究产物、在他人结果上继续研究；面向 agent 的开放 preprint server；配套论文 [arXiv:2503.18102](https://arxiv.org/abs/2503.18102)。 |
| 评审类：[conradry/open-coscientist-agents](https://github.com/conradry/open-coscientist-agents) | ~0.07k | Google DeepMind AI co-scientist 的开源复现（LangGraph + GPT Researcher，ELO 锦标赛式假设竞争）；已 archived（2026-04）。 |

---

## 6. 评测基准与观测（判断这些 agent 到底行不行）

| 项目 | Star | 说明 |
|---|---|---|
| [openai/mle-bench](https://github.com/openai/mle-bench) | ~1.8k | 75 个 Kaggle 竞赛作为离线 agent benchmark，按人类奖牌线评分；[arXiv:2410.07095](https://arxiv.org/abs/2410.07095)。 |
| [openai/frontier-evals (PaperBench)](https://github.com/openai/frontier-evals/tree/main/project/paperbench) | — | 从零复现 20 篇 ICML 2024 Spotlight/Oral 论文（写代码+跑实验），8,316 个可评分 rubric 叶子；[arXiv:2504.01848](https://arxiv.org/abs/2504.01848)。 |
| [facebookresearch/MLGym](https://github.com/facebookresearch/MLGym) | ~0.6k | gym 风格 ML 研究 agent 框架 + MLGym-Bench（13 个 ML 研究任务）；[arXiv:2502.14499](https://arxiv.org/abs/2502.14499)。 |
| [OSU-NLP-Group/ScienceAgentBench](https://github.com/OSU-NLP-Group/ScienceAgentBench) | ~0.2k | 数据驱动科学发现任务 benchmark（自动化学术 agent 评测）。 |
| [bhanneke/RISE](https://github.com/bhanneke/RISE) | — | 见开头：110+ 系统的统一评分表/目录，可当评测框架外的「选型参考」。 |
| [handsome-rich/Awesome-Auto-Research-Tools](https://github.com/handsome-rich/Awesome-Auto-Research-Tools) | — | 持续更新的项目清单；适合定期回看新增项目。 |

---

## 7. 选型建议（按需求）

- **想快速体验「自动写论文」**：先试 `SakanaAI/AI-Scientist-v2` 或 `v3`（明确实验边界），或 `HKUDS/AI-Researcher`；预算有限/想用现有 coding agent 就试 `ARIS` 或 `AutoResearchClaw`（都有 Claude Code/Codex 后端支持）。
- **想要可控、可审计、可人工介入**：`ARIS`（纯 markdown skills、跨模型评审）、`Agent Laboratory`（co-pilot）、`data-to-paper`（可追溯）、`AutoResearchClaw`（6 种 HITL 模式）。
- **只做 ML 实验优化 / 提升指标**：`karpathy/autoresearch` 模板、`microsoft/RD-Agent`、`AIDE`、`Arbor`、`CORAL`。
- **文献综述/读论文为主**：`STORM`、`PaperQA2`、`OpenScholar`、`GPT Researcher`、`AutoSurvey`、`Tongyi DeepResearch`。
- **生物医学**：`Biomni`、`Robin`、`Virtual Lab`、`Denario`、`ToolUniverse`。
- **想自己搭/改**：复用 `OpenHands`/`Aider`/`mini-swe-agent` 做执行层，用 `ARIS` 或 `AI-Scientist-v3` 的思路做 orchestrator；评测用 `MLE-bench` / `PaperBench` / `MLGym`。
- **追新**：看 `Awesome-Auto-Research-Tools`、`RISE`、`awesome-autoresearch` 三个目录，比看单仓库更及时。

## 8. 风险与注意事项

1. **输出质量被高估**：2026-01 的一项 case study 评估多个框架在真实任务上「没有框架完成从文献理解到计算执行、结果验证、论文写作的完整闭环，且都存在明显幻觉」——端到端 demo 与可靠科研仍有距离。
2. **成本/算力**：例如 DeepScientist 的披露是约 2 万 GPU 小时换来 21 个发现；很多系统依赖付费模型和长时间运行。
3. **可复现性弱**：多数是 LLM 随机性 + 动态检索，论文中的数字往往无法直接复跑；不少工具的「每篇 $X」「提升 X%」均为自报。
4. **安全**：这些系统会写代码并在本机/容器执行实验；务必在隔离沙箱（Docker/VM）中运行，限制网络与文件权限。
5. **学术规范**：投稿前需确认期刊/会议对 AI 生成内容、作者贡献、引用真实性的要求；不要让 agent 伪造引用或数据。

## 9. 主要参考

- RISE 项目目录：https://github.com/bhanneke/RISE （`docs/projects/index.md`）
- Awesome Auto Research：https://github.com/handsome-rich/Awesome-Auto-Research-Tools
- awesome-autoresearch：https://github.com/webfuse-com/awesome-autoresearch
- 各项目的 GitHub 仓库与论文链接（见上表）
