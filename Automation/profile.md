# 研究方向 Scope（v1）

这份文件确认 `profile.json` 的取舍。排序不是“通用 AI 热度榜”，而是服务这个仓库的主线：**具身智能 / 机器人学习 × 视觉与多模态 × LLM agent × 高效训练/推理**。

## 权重

| 方向 | 权重 | 关注什么 | 典型关键词 |
| --- | ---: | --- | --- |
| 具身 / 机器人 | 3 | VLA、操作、运动、sim2real、机器人策略、具身 agent、world model | embodied, VLA, manipulation, locomotion, sim2real, robot learning |
| 视觉 / 多模态 | 2 | 3D/4D、视频、生成、检测/分割、视觉语言 | 3D, video generation, diffusion, segmentation, vision-language |
| LLM / Agent | 2 | agent harness、工具使用、规划、记忆、推理、GUI/computer use | agent, tool use, planning, memory, reasoning |
| 高效训练 / 推理 | 1 | 量化、KV cache、稀疏、蒸馏、serving、LoRA | quantization, KV cache, distillation, serving, LoRA |

单篇论文只按“最强方向”拿主要相关性分，其他方向按 0.25 折算，避免一篇论文靠堆关键词刷分。

## 收录边界

- **收**：arXiv 新预印本；顶会/顶刊录用论文；有代码/项目页的工作；能改变“怎么做研究/怎么搭系统”的判断。
- **降权**：纯 workshop、challenge report、没有方法的纯 position paper、与主线无关的通用 NLP。
- **不收**：新闻稿、博客、没有论文实体的产品发布。
- **会议 proceedings**：一年一次，不进入每日流；放榜时单独导入或临时跑 `--days 30 --include-seen`。

## 影响力口径

新论文当天没有引用。分数由五部分组成：

1. **relevance**：与上述方向的匹配度（上限 45）。
2. **venue**：arXiv comment/journal_ref 中的顶会/顶刊（上限 25；workshop 不算）。
3. **code**：GitHub / 项目页（上限 10）。
4. **community**：HF Daily Papers upvotes（上限 43）。
5. **recency**：越新越高（上限 10）。

因此它回答的是“**今天先看哪几篇**”，不是“哪篇论文历史上最重要”。真正的引用影响力要等 2–4 周，周报里再用 Semantic Scholar/OpenAlex 回看（后续迭代）。

## 怎么改

- 改关键词/权重：`Automation/profile.json`
- 改每日数量：`--limit` 或 `limits.daily`
- 改每个方向上限：`max_per_track`
- 改来源：`Automation/radar.py` 的 `fetch_arxiv` / `fetch_hf_daily`
