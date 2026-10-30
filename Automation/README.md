# Paper Radar

每日论文雷达：从 arXiv 抓取候选，按“方向相关性 + 录用信号 + 代码/社区热度”排序，产出可读的候选清单；由 agent 进一步写成 `Cards/Paper/` 卡片。

方向取舍见 [profile.md](profile.md)，机器可读配置见 [profile.json](profile.json)。

## 定位

- **不是**“引用榜”。新论文没有引用，分数只是筛选代理。
- **每日**：`--days 2`，最多 10 篇，轻量卡片。
- **每周**：`--days 7 --include-seen`，用于回看和选精读。
- **会议论文**：不在日常流里；每年放榜时用 `--include-seen` 或单独导入。

## 快速开始

```bash
python Automation/radar.py --days 2 --limit 10
```

输出：

- `Digests/YYYY-MM-DD.md`：候选清单（自动生成）
- `Automation/out/YYYY-MM-DD.json`：完整候选数据，供 agent 写卡片
- `Automation/state/seen.json`：加 `--commit` 或 `--mark-seen` 时更新

确认当天候选后，让 agent 按 [.agents/paper-card-generation.md](../.agents/paper-card-generation.md) 写卡片；写完再用 `--mark-seen Automation/out/YYYY-MM-DD.json --mark-limit 5` 记录已处理。

## 常用参数

| 参数 | 说明 |
| --- | --- |
| `--days N` | 回看天数，默认 2 |
| `--limit N` | 入选数量，默认 10 |
| `--date YYYY-MM-DD` | 指定“今天”，默认本地日期 |
| `--include-seen` | 不排除已处理论文，周报用 |
| `--commit` | 把本次入选写入 `state/seen.json` |
| `--mark-seen JSON` | 把已有 out JSON 的入选写入 state，不重新抓取 |
| `--mark-limit N` | 配合 `--mark-seen`，只标记前 N 篇 |
| `--no-hf` | 不请求 Hugging Face Daily Papers |
| `--max-per-track N` | 每个主方向最多几篇，默认读 profile |

## 打分口径

总分约 0–133：

| 分项 | 上限 | 说明 |
| --- | --- | --- |
| relevance | 45 | 关键词命中，标题权重是摘要的 2 倍；只取最强方向，避免关键词堆叠 |
| venue | 25 | arXiv comment / journal_ref 中出现顶会或顶刊；workshop/challenge 不算 |
| code | 10 | GitHub 仓库 +8，项目页 +2 |
| community | 43 | HF Daily Papers upvotes，100 票封顶；被收录 +3 |
| recency | 10 | 越新越高 |

这些权重都在 `profile.json` 里，可以按自己的方向改。

## 原型验证

2026-10-27 实跑：arXiv 返回 563 篇候选，HF 100 条，选出 10 篇；前 5 篇已写成 `Cards/Paper/` 卡片。

## 定时任务

原型阶段先手动跑。确认稳定后，再在 DSH 里创建每日 09:00（Asia/Shanghai）的 schedule，prompt 可以直接用：

```text
按 .agents/paper-card-generation.md 执行今日论文雷达：
1. 运行 python Automation/radar.py --days 2 --limit 10
2. 从 Automation/out/YYYY-MM-DD.json 选前 5 篇，写 Cards/Paper/ 卡片
3. 在 Digests/YYYY-MM-DD.md 插入“本期判断”
4. 运行 python Automation/radar.py --mark-seen Automation/out/YYYY-MM-DD.json --mark-limit 5
不要自动 git commit。
```

也可以把这套命令接进 Windows Task Scheduler；但卡片生成仍需要一次 agent 调用。

## 依赖

仅 Python 3.10+ 标准库，无需 pip install。
