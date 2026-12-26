# 001. Retrieve the top chunks instead of putting the whole KB in the prompt

**Context.** The assistant started with all 19 help docs in its system prompt: ~35k tokens of docs and
~70k input tokens per user message (the prompt is resent on each tool round). Cost and latency grow with
every doc added, and the model has to find one paragraph in 35k tokens.

**Decision.** Hybrid retrieval over heading-based chunks: `gemini-embedding-2` (768 dims) cosine + BM25,
fused with weighted Reciprocal Rank Fusion, top 8 under a 4k-token budget. The overview doc is always
included. The index lives in memory (131 vectors); embeddings are cached by text hash.

**Alternatives.**
- *Keep the whole KB, use prompt caching.* Cuts cost but not latency or focus, and doesn't scale.
- *A vector database (pgvector, a managed RAG service).* Unneeded at this size: a search is one matrix
  multiply. Worth it at tens of thousands of chunks.
- *Dense only.* Ties the hybrid on the held-out split. BM25 is kept for exact terms, a better top-1 on dev,
  and as a fallback when the embedding API is down.

**Consequences.** 6.3× fewer input tokens and ~30% less model time per message, with a higher chat pass
rate (97.8% vs 96.3% over 90 cases × 3 runs; results/chat.md). A question whose answer isn't retrieved can't be answered from the prompt: the
`search_help_docs` tool (decision 003) is the second chance. Test-set labels are chunk ids, so renaming a
heading means relabelling; the eval stops on unknown ids.
