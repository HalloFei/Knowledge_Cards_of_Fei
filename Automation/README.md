# Paper Radar

每日论文雷达：从 arXiv 抓取候选，按“方向相关性 + 录用信号 + 代码/社区热度”排序，产出可读的候选清单；由 agent 进一步写成 Cards/Paper/ 卡片。

Profile 说明见 [profile.md](profile.md)；机器配置在 [profiles/](profiles/)。

## 定位

- **不是**“引用榜”。新论文没有引用，分数只是筛选代理。
- **每日**：--days 2，最多 10 篇。
- **每周**：--days 7 --include-seen，用于回看和选精读。
- **会议论文**：不在日常流里；每年放榜时用 --include-seen 或单独导入。

## 快速开始

    # 默认：具身 / CV / agent
    python Automation/radar.py --profile embodied --days 2 --limit 10

    # 语义 / 逻辑 / prompt 优化
    python Automation/radar.py --profile semantics --days 2 --limit 10

输出：

- Digests/YYYY-MM-DD.md：候选清单（自动生成）
- Automation/out/YYYY-MM-DD.json：完整候选数据，供 agent 写卡片
- Automation/state/seen.json：加 --commit 或 --mark-seen 时更新

确认当天候选后，让 agent 按 [.agents/paper-card-generation.md](../.agents/paper-card-generation.md) 写卡片；写完再用 --mark-seen Automation/out/YYYY-MM-DD.json --mark-limit 5 记录已处理。

## Profile 与 Topic

    python Automation/radar.py --list-profiles
    python Automation/radar.py --profile semantics --list-topics

--topics 用逗号选择 topic；不传则用 profile 的 default_topics：

    python Automation/radar.py --profile semantics --topics semantics,logic
    python Automation/radar.py --profile semantics --topics prompt,neurosymbolic

## 常用参数

| 参数 | 说明 |
| --- | --- |
| --profile NAME | embodied / semantics，或 JSON 路径 |
| --topics a,b | 只启用这些 topic group |
| --days N | 回看天数，默认 2 |
| --limit N | 入选数量，默认 10 |
| --date YYYY-MM-DD | 指定“今天”，默认本地日期 |
| --include-seen | 不排除已处理论文，周报用 |
| --commit | 把本次入选写入 state/seen.json |
| --mark-seen JSON | 把已有 out JSON 的入选写入 state，不重新抓取 |
| --mark-limit N | 配合 --mark-seen，只标记前 N 篇 |
| --no-hf | 不请求 Hugging Face Daily Papers |
| --source auto,api,rss | arXiv 源；auto 在 API 429 时回退 RSS |
| --max-per-track N | 每个主方向最多几篇，默认读 profile |

## 打分口径

总分约 0–133：

| 分项 | 上限 | 说明 |
| --- | ---: | --- |
| relevance | 45 | topic 关键词命中，标题权重是摘要的 2 倍 |
| venue | 25 | arXiv comment / journal_ref 中的顶会或顶刊；workshop/challenge 不算 |
| code | 10 | GitHub 仓库 +8，项目页 +2 |
| community | 43 | HF Daily Papers upvotes，100 票封顶；被收录 +3 |
| recency | 10 | 越新越高 |

这些权重都在对应 profile JSON 里。

## 原型验证

- 2026-10-27 / 2026-11-26：embodied 实跑。
- 2026-11-26：semantics 实跑；arXiv API 429，使用 --source rss 回退。

## 定时任务

确认稳定后，在 DSH 里创建每日 09:00（Asia/Shanghai）的 schedule，prompt 可以用：

    按 .agents/paper-card-generation.md 执行今日论文雷达：
    1. 运行 python Automation/radar.py --profile semantics --days 2 --limit 10
    2. 从 Automation/out/YYYY-MM-DD.json 选前 5 篇，写 Cards/Paper/ 卡片
    3. 在 Digests/YYYY-MM-DD.md 插入“本期判断”
    4. 运行 python Automation/radar.py --mark-seen Automation/out/YYYY-MM-DD.json --mark-limit 5
    不要自动 git commit。

## 依赖

仅 Python 3.10+ 标准库，无需 pip install。
