# 术语卡迁移报告：裸 JSON 头 → YAML frontmatter（schema v2）

- 分支：feat/learning-map
- 日期：2026-11-02
- 执行：migrator（task-1）
- 依据：Maps/SPEC.md §2 卡片 frontmatter / §3 stage 词表 / §4 关系词表
- 脚本：scripts/migrate_cards.py（纯标准库、幂等，支持 --dry-run / --only / --verify）

## 1. 结论

70 张卡片全部扫描：**69 张成功迁移为 schema v2 YAML frontmatter，1 张因文件为空无法迁移（已按路径列出，未静默丢弃），0 张迁移失败**；`python scripts/migrate_cards.py --verify --baseline HEAD` 整体 PASS。

| 项目 | 数量 |
| --- | --- |
| 扫描卡片 | 70 |
| JSON → YAML（convert） | 59 |
| 从 fenced JSON 重建（recover） | 2 |
| 已有 YAML 补齐缺失键（update） | 8 |
| 已是 schema v2（unchanged） | 0 |
| 畸形、跳过（malformed） | 1 |
| 迁移失败（failed） | 0 |

按目录统计（即每目录卡片数）：

| 目录 | 卡片数 | convert | recover | update | malformed |
| --- | --- | --- | --- | --- | --- |
| Terms/Concept | 24 | 19 | 0 | 4 | 1 |
| Terms/Method | 36 | 30 | 2 | 4 | 0 |
| Terms/Tool | 10 | 10 | 0 | 0 | 0 |
| **合计** | **70** | **59** | **2** | **8** | **1** |

迁移前的头部形态（以 git HEAD 为基线；CRUD.md 为未跟踪文件，头部已合规）：

| 头部形态 | 数量 | 处理方式 |
| --- | --- | --- |
| 裸 JSON 对象 | 37 | 转为 YAML frontmatter；其中 6 张 JSON 块后残留一行闭合 fence，已一并清理 |
| fence 包裹的 JSON | 22 | 去掉 fence，转为 YAML frontmatter |
| 已有 YAML frontmatter | 8 | 逐行保留原值不重新序列化，仅补缺失键（7 张来自 HEAD + 未跟踪的 CRUD.md） |
| YAML frontmatter + 正文中的 fenced JSON | 2 | ASR / RAG：以 fenced JSON 卡片为准重建 frontmatter |

## 2. 畸形卡片（按路径列出，未做任何修改）

| 路径 | 原因 | 建议 |
| --- | --- | --- |
| Terms/Concept/Agent.md | 空文件（仅 1 字节换行），无 JSON 头、无正文，无法在不臆造内容的前提下迁移 | 人工补写卡片内容后可用 `python scripts/migrate_cards.py --only 'Terms/Concept/Agent.md'` 补跑；在此之前 `--verify` 会持续把它列为 MALFORMED |

## 3. 迁移后需要人工看的卡片（已迁移，非阻断）

- **Terms/Method/Automatic Speech Recognition ASR.md**：其 JSON 卡片 `folder: Model`（不在 SPEC §2 允许的 Method/Concept/Tool 内），`storage_path: KB/Model/ASR.md` 也是旧路径；迁移按“原值逐字保留”原则未改，`scripts/build_graph.py` 的 G1 会报 folder 非法。另外该文件原文只有头部、没有 markdown 正文（迁移后仍是纯 frontmatter 卡）。
- **Terms/Method/检索增强生成 Retrieval-Augmented Generation RAG.md**：原文件顶部是 tags-only YAML + 正文里的 fenced JSON，迁移以 fenced JSON 为准重建；正文是老式 `# 0.` 结构（完全未动），`storage_path` 是旧路径 `LLM in general/Terms/...`。
- **6 张卡**的 JSON 块后残留一行闭合 fence，迁移时已清理（只删 header 区的残留行，正文未动）：GEMM、Horn Clause、LoRA、PEFT、QAT、TOC。
- **31 张卡**的 `storage_path` 是历史路径（`KB/...`、`Concept/...`、`LLM in general/...`），按 SPEC §2“原值”与任务约束**逐字保留**，没有改写为当前真实路径。
- **Terms/Method/Quantization Aware Training QAT.md**：JSON 里 `term: "QTA"` 疑为笔误（文件名为 QAT），按原值保留；关系图 node id 会取 `qta`，annotator 连边时需注意。
- **17 张卡**带 `aliases`，属于 SPEC 未列出的扩展键，按“未知键追加在 storage_path 之后”的规则保留（G2 解析 target 时可用）。
- 全部 69 张卡已落迁移脚手架：`stage: other`、`year: null`、`problem: ""`、`relation: []`、`status: proposed`，等待 annotator-a/b/c 填语义内容；迁移**没有**写入任何语义判断。

## 4. 迁移规则（脚本行为）

1. 头部解析支持四种形态：裸 JSON / fenced JSON / 已有 YAML / YAML+fenced JSON；解析失败按路径报 MALFORMED 并跳过。
2. 字段顺序 = SPEC §2：`term, full_form, folder, definition, tags, stage, year, problem, relation, status, storage_path`；未知键（aliases 等）追加在 `storage_path` 之后。
3. 已有 key/value 逐字保留：JSON 值只做 YAML 安全标量编码（例如 QAT 的 `full_form` 含 `: ` 所以加双引号）；已有 YAML 行不重新序列化，只做“整块重排 + 插入缺失键”。
4. 缺失键补脚手架：`stage: other`、`year: null`、`problem: ""`、`relation: []`、`status: proposed`。
5. 正文（header 之后从第一行非空内容开始）完全不碰；写盘前脚本会重新解析生成结果，body 字节不一致就 abort 该文件（本次 0 次 abort）。
6. 幂等：第二次运行结果为 `unchanged 69, malformed 1, failed 0`，0 次写盘。

## 5. 验证

命令：`python scripts/migrate_cards.py --verify --baseline HEAD`

```text
verify: 70 card(s) scanned under Terms/{Concept,Method,Tool}
  YAML frontmatter with 11 keys : 69 ok, 0 failed, 1 malformed
  body identical to HEAD         : 68 checked, 0 mismatched, 1 skipped (EOL-normalized)
  Concept  24 card(s): 23 ok, 0 failed, 1 malformed
  Method   36 card(s): 36 ok, 0 failed, 0 malformed
  Tool     10 card(s): 10 ok, 0 failed, 0 malformed
body check skipped:
  Terms/Concept/Create Read Update Delete CRUD.md : not in HEAD (untracked)
MALFORMED (skipped, reported not dropped):
  Terms/Concept/Agent.md : empty file (no header, no body)
verify: PASS
```

说明：

- body 对比以 `git HEAD` 为基线并做 EOL 归一化：部分卡片工作区是 CRLF、HEAD blob 是 LF（core.autocrlf），不做归一化会全部误报；归一化后 68 张全部一致。
- CRUD.md 是未跟踪文件、HEAD 无基线，body 检查跳过；它迁移前已是合规 YAML（仅补 5 个新键），且写盘时的 in-run body 断言已保证正文未变。
- Agent.md 为畸形空文件，计入 malformed，不计入 verify 失败。

幂等复跑（第二次执行 `python scripts/migrate_cards.py`，仅列摘要）：

```text
migrate: 70 card(s) scanned under Terms/{Concept,Method,Tool}
  converted (JSON -> YAML)         : 0
  recovered (rebuilt from JSON)    : 0
  updated (YAML, added missing keys): 0
  unchanged (already schema v2)    : 69
  malformed (skipped, reported)    : 1
  failed (aborted before write)    : 0
```

## 6. 遗留 / 不在本任务范围

- `README.md` 第 52、58 行仍写“JSON 头 / 输出 JSON 卡片 + 精简 Markdown”，与 schema v2 不符；本任务写范围不含 README.md，交由 lead 决定是否同步。
- `scripts/build_graph.py` 由 lead 负责（依赖 PyYAML，本机为 6.0.3）；本报告只保证 frontmatter 可被 `yaml.safe_load` 解析（迁移写盘前已对 69 张逐一校验通过）。
- ASR 的 `folder: Model`、ASR/RAG 的旧 `storage_path`、Agent.md 空文件、QAT 的 `term: QTA` 都需要人工决策；迁移脚本一律不做语义修正。
