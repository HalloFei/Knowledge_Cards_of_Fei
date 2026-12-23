# 论文雷达 Profile

Profile 决定“抓哪些类目、按哪些 topic 打分、认哪些 venue”。一个 profile 一个 JSON；keywords 里的每个 group 同时也是一个可选的 topic。

## 已配置的 Profile

| id | 文件 | 主线 |
| --- | --- | --- |
| embodied | [profiles/embodied.json](profiles/embodied.json) | 具身 / 机器人、CV / 多模态、LLM agent、高效推理 |
| semantics | [profiles/semantics.json](profiles/semantics.json) | 形式语义、NLP 语义、逻辑 / 约束、clause / prompt optimization、neuro-symbolic |

默认是 embodied：

    python Automation/radar.py --profile embodied --days 2 --limit 10
    python Automation/radar.py --profile semantics --days 2 --limit 10

查看可用 profile / topic：

    python Automation/radar.py --list-profiles
    python Automation/radar.py --profile semantics --list-topics

## Topic 选择

每个 profile 有 default_topics；不传 --topics 时只用默认 topic。临时加/换 topic：

    # 只看语义 + 逻辑
    python Automation/radar.py --profile semantics --topics semantics,logic

    # 只看 prompt 优化 + neuro-symbolic
    python Automation/radar.py --profile semantics --topics prompt,neurosymbolic

semantics 的默认 topic 是：semantics, logic, prompt, neurosymbolic, nlp。agent 和 evaluation 保留为可选，避免通用 agent / benchmark 论文把结果冲淡。

## 打分口径

总分约 0–133：

| 分项 | 上限 | 说明 |
| --- | ---: | --- |
| relevance | 45 | topic 关键词命中；标题权重是摘要的 2 倍，只取最强 topic |
| venue | 25 | arXiv comment / journal_ref 里的顶会/顶刊；workshop 不算 |
| code | 10 | GitHub +8，项目页 +2 |
| community | 43 | HF Daily Papers upvotes，100 票封顶 |
| recency | 10 | 越新越高 |

分数回答的是“今天先看哪几篇”，不是引用影响力。新论文的引用要 2–4 周后才可用。

## 新增一个 Profile

复制任一 JSON，改这些字段：

- id / name / description
- categories：arXiv 类目
- primary_only：是否只保留 primary category 命中 categories 的论文（semantics 为 true）
- keywords：topic 列表；group 就是 --topics 的取值
- default_topics：默认启用哪些 topic
- venues：顶会/顶刊名
- max_per_track / limits

然后：

    python Automation/radar.py --list-profiles
    python Automation/radar.py --profile <id> --days 2 --limit 10

## arXiv 源

- 默认 --source auto：先走 arXiv API；429 时自动回退到每日 RSS。
- --source rss：直接走 rss.arxiv.org，每天一次公告，适合 API 限流时。
- RSS 没有 comment/journal_ref，venue 分会是 0；digest 的 Source 行会标出来。
