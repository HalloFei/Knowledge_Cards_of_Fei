---
term: RAG
full_form: Retrieval-Augmented Generation
folder: Method
definition: 检索增强生成，结合向量检索与语言模型生成，提升事实性和知识密度。
tags: [retrieval, generation, knowledge-base]
stage: inference
year: 2020
problem: 因为模型参数里的知识会过时且无法溯源，所以只靠生成会幻觉、答不了私有或新知识
relation:
  - type: requires
    target: PLM
    strength: hard
    confidence: high
    evidence: inferred
    note: 生成侧需要一个预训练语言模型，把检索到的片段合成答案
  - type: contrasts_with
    target: CoT
    confidence: medium
    evidence: inferred
    note: 都在推理时补信息：RAG 补外部知识、CoT 补推理步骤，常被当二选一，实际可叠加
status: asserted
storage_path: Terms/Method/检索增强生成 Retrieval-Augmented Generation RAG.md
---

## 📖 Definition

RAG couples a retriever with a generator: before answering, it pulls passages from an external corpus and conditions the language model on them, so knowledge lives in an index instead of in the weights. The 2020 Lewis et al. formulation trains a dense retriever (DPR) jointly with a seq2seq generator and marginalizes over retrieved documents; what most systems call RAG today is the looser retrieve-then-read pipeline.

## Applications

The default architecture for enterprise QA, documentation and code assistants, customer support, and any agent that needs fresh or private data. Pipeline: chunk documents -> embed -> ANN index (plus an optional lexical lane such as BM25) -> retrieve top-k -> rerank -> pack into context with citations. Production variants: hybrid sparse+dense recall fused with RRF, query rewriting (HyDE, multi-query), self-checking loops (Self-RAG, CRAG), and GraphRAG for global questions over a whole corpus.

## 🔬 Research (2)

- `[2020] Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks` (Lewis et al.) - retriever and generator trained together, with the index treated as non-parametric memory; the paper that named the pattern. Keywords: RAG knowledge-intensive NLP.
- `[2024] Self-RAG / Corrective RAG` - the model judges whether retrieval is needed and whether the retrieved evidence is good, then re-queries or abstains instead of hallucinating. Keywords: self-reflective RAG corrective retrieval.

## 🔗 Related Concepts (3)

- `IR` - parent: the retrieval half of RAG; recall quality caps the whole pipeline.
- `BM25` - component and complement: the lexical recall lane, normally paired with dense retrieval in hybrid search.
- `CoT` - complementary, often confused with RAG: CoT adds reasoning steps, RAG adds external facts, and the two compose.

## ⚖️ Pros and Cons

- **Pros**: knowledge is updated by re-indexing instead of retraining; answers can cite sources, and per-document access control and deletion are possible, which weights do not allow.
- **Cons**: quality is bounded by retrieval and the pipeline has many failure points (chunking, stale index, context bloat); retrieved text is an injection surface and multi-hop questions stay weak.
