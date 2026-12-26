# 003. Retrieve before the first model call, and also give the model a search tool

**Context.** Who decides when to search: the code on every message, or the model when it thinks it should?

**Decision.** Both. The top 8 chunks for the user's message go into the system prompt before the first
model call, and `search_help_docs(query)` lets the model search again with its own words.

**Alternatives.**
- *Tool only.* Every docs question costs an extra model round, and models sometimes skip the tool and
  answer from general knowledge: generic Etsy advice instead of this product's buttons and limits.
- *Auto-retrieve only.* No recovery when the first search misses, and weak on follow-ups and two-topic
  questions. Adding conversation history to the query helps ambiguous follow-ups but dilutes the rest
  (results/retrieval.md), so the tool, which can rewrite the query, handles them instead.

**Consequences.** Most messages need one model call before tools. The search tool runs inside the graph
(no side effects), unlike account tools (decision 004).
