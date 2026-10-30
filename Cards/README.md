# Cards

论文卡片与技术卡片。与 `Terms/` 的区别：

| | Terms | Cards |
| --- | --- | --- |
| 单位 | 一个术语/方法/工具 | 一篇论文，或一条跨论文的技术趋势 |
| 目的 | 解释概念 | 判断这篇工作值不值得看、能带走什么 |
| 时效 | 相对稳定 | 强时效，保留 arXiv ID、venue、分数、信号 |
| 长度 | 约 500 字 | 500–900 字 |

## 目录

- `Paper/`：单篇论文卡片，文件名 `<arxiv_id>--<slug>.md`
- `Tech/`：跨论文的技术卡片，文件名 `<slug>.md`；至少引用 2 篇论文

## 卡片格式

每张卡片 = **JSON 头 + 中文正文**。

论文卡片的 JSON 头：

```json
{
  "type": "paper",
  "title": "英文原题",
  "authors": ["..."],
  "venue": "NeurIPS 2026 / arXiv preprint",
  "year": 2026,
  "arxiv_id": "2610.12345",
  "url": "https://arxiv.org/abs/2610.12345",
  "code": "",
  "project": "",
  "tags": ["..."],
  "track": "cs.CV",
  "score": 77.0,
  "influence_signals": {"venue": "...", "hf_upvotes": 0, "code": false},
  "status": "abstract-only",
  "added": "YYYY-MM-DD",
  "storage_path": "Cards/Paper/2610.12345--slug.md"
}
```

正文结构：

- **一句话**
- **🧭 它解决什么**
- **💡 核心做法**
- **📊 证据**
- **🎯 为什么值得看**
- **⚠️ 局限 / 待核实**
- **🔗 相关**

## 诚实标记

- `status: abstract-only`：只读了标题/摘要/元数据。默认值。
- `status: full-text`：读了 PDF 正文。
- 摘要没给的数字，不补；没看到的代码，不猜。
- `score` 是筛选代理分，不是引用影响力。

## 生成方式

由 `.agents/paper-card-generation.md` 约束；候选来自 `Automation/radar.py`。
