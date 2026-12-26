# 002. Chunk by headings, with two fixes found on the real KB

**Context.** Help docs are written one topic per section. Fixed-size windows cut answers in half and need
overlap everywhere.

**Decision.** One chunk per `##`/`###` section, heading path prepended to the embedded text, small sections
merged within their `##`, long sections split at paragraph boundaries with a short overlap. After looking at
real output, two rules were added: a one-line intro leads the next section instead of being a 7-token
chunk, and a table over the limit is split by rows with its header repeated (it had produced a 2,092-token
chunk). Results: 137 → 131 chunks, 7–2,092 → 43–792 tokens (results/chunking.md).

**Alternatives.** Fixed windows with 10–20% overlap; semantic chunking by embedding similarity (costs an
embedding per sentence and gives unstable ids).

**Consequences.** Ids are readable and stable while headings are. Ids of split parts (`-p2`) are positional:
inserting rows mid-table shifts content between part ids.
