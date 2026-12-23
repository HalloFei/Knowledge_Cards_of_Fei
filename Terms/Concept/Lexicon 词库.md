---
term: Lexicon
full_form: Lexicon（计算词库 / 词典）
folder: Concept
definition: 以词项为单位、每个词项携带词性/义项/释义/极性等属性的结构化词表，是离散的词汇知识资源
tags: [nlp, lexical-semantics, resource, hate-speech, retrieval]
stage: pretraining/inference
year: null
problem: "因为纯分布式的向量表示无法给出某个词的确切义项与倾向，规则、检索与审计都需要一份可读、可改、可引用的词级知识"
relation:
  - type: related_weak
    target: BM25
    confidence: medium
    evidence: card
    note: "BM25 的召回单位是词项，词形归一、同义词与缩写的扩展要靠词库补；词库越全，词法检索的召回越稳"
  - type: related_weak
    target: 检索增强生成 RAG
    confidence: low
    evidence: inferred
    note: "混合检索里的词法分支依赖词项匹配，词库是这条分支的先验来源，不参与生成"
status: asserted
storage_path: Terms/Concept/Lexicon 词库.md
aliases: [词库, 词典, 词汇表, computational lexicon, lexical resource]
---

## 📖 详细定义

Lexicon 是一个**有结构的词项集合**：每个条目（lexical entry / lemma）除词形外，还携带词性、义项（sense）、释义（definition）、情感极性与强度、搭配、领域标签、翻译等属性。它回答的是「这个词是什么、怎么用、带什么倾向」，而不是「这串字符怎么切成 token」。

三个近邻概念必须分开：

- **Vocabulary（词表）**：只是符号集合，即模型能输出的 token id 列表，没有属性。LLM 的词表动辄十万级，是分词器的产物；词库通常只有万级条目，是人工或半自动构建的知识。
- **Ontology / Knowledge Graph**：以**概念**为单位，刻画概念间的上下位、因果、组成关系；词库以**词**为单位，一词多义会让多个义项映射到同一概念，二者粒度不同。
- **Embedding（分布语义）**：由共现统计得到、连续、不可读；词库是离散、可读、可改的。前者擅长相似度，后者擅长给出确定义项与可审计的规则。

词库有三种典型形态：① 人工编纂的通用词典（WordNet 的 synset 体系）；② 领域/任务词表（俚语、缩写、黑话、仇恨言论的目标词、情感词）；③ 自动构建或生成式词库（用 LLM 按上下文生成 definition）。第三种是近两年的主要变化——词库从静态表变成可查询的服务。

## 实际应用

- **规则与特征**：情感分析、内容审核里长期用词库做可解释判据（如 VADER 的极性词表加否定/程度副词规则）。优点是判据可读、可申诉、可人工修正。
- **检索的词法分支**：BM25 一类词项匹配方法靠词库做词形归一、同义词与缩写扩展；混合检索里它与向量召回互补。
- **词级先验与泛化**：词库提供「没见过的组合」也能用的先验。今天这批里的 LIM-Fuse（[卡片](../../Cards/Paper/2612.02832--lim-fuse.md)）就是这条线的最新形态：用 Lexicon Identification Module 从原文自动抽目标词、替代人工标注的 anchor，再用强 LLM 生成 context-aware definition 作为第二路语义信号，多源融合后在未见词上做到 78.83 OoV macro-F1。它同时暴露了词库路线的评测陷阱——随机划分会让同一个词以不同标签进入不同 fold，必须用 term-disjoint 划分才反映真实泛化。
- **评测口径**：术语级（term-level）划分与 OoV 指标本身就是词库研究的产物，现在被借到别的任务上做泄漏检查。

## 🔬 前沿研究（3 项）

- `[1995] WordNet: A Lexical Database for English (Miller, Communications of the ACM 38(11))`：把英语词汇组织成同义词集合（synset）并用指针连接上下位、部分-整体等关系，成为计算词库的标准形态，后续 SentiWordNet、MultiWordNet 都建在它上面（检索关键词：WordNet lexical database synset）。
- `[2014] VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text (Hutto & Gilbert, ICWSM)`：用极性词表加否定、程度、标点规则处理社交媒体文本，证明一份小词库加规则在短文本情感上仍可与监督模型竞争（检索关键词：VADER sentiment lexicon rule-based）。
- `[2026] LIM-Fuse: Automatic Lexical Hate Speech Detection through Anchor Identification and Multi-Source Fusion (arXiv:2612.02832)`：自动抽取目标词替代人工 anchor，用 LLM 生成定义补语义信号，并主张 term-disjoint 评测（检索关键词：lexical hate speech anchor identification term-disjoint evaluation）。

## 🔗 相关概念（3 个）

- `BM25`：词法检索的打分函数，与词库是「匹配算法 × 词项资源」的搭配——BM25 决定怎么算分，词库决定哪些词算同一个词。
- `Embedding（分布语义）`：互补关系——词库给确定义项与规则，embedding 给上下文相似度；实际系统常两者并用，冲突时以任务指标裁决。
- `OoV / term-disjoint 评测`：词库路线的度量前提——不按词切分数据，就分不清是「学到了规律」还是「记住了词」。

## ⚖️ 优缺点

- **优点**：① 离散、可读、可改，判据能被人复核与申诉；② 规模小、推理成本近似为零，适合做兜底规则；③ 对低频词与领域词提供先验，补上分布语义在长尾上的空缺。
- **缺点**：① 覆盖率永远是问题——新词、俚语、黑话、跨语言变体维护不过来；② 脱离语境，同一词在不同上下文里极性与义项可能相反，逐词表注定失配；③ 人工构建成本高，众包标注带标注者偏差；换成 LLM 生成虽缓解覆盖，却把模型先验和调用成本引了进来。
