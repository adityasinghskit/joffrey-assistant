KB: 19 files, about 35,359 tokens in total (the stage-0 prompt carried all of it on every message).

| Chunker | Chunks | Smallest (tokens) | Median | Largest | Over max |
|---|---|---|---|---|---|
| Headings only | 137 | 7 (`50-etsy-basics#intro`) | 180 | 2092 (`67-chat-actions#intro-p2`) | 2 |
| + tiny intro leads next section | 129 | 43 (`61-smart-listing-flow#where-the-finished-listing-goes-and-its-status`) | 186 | 2092 (`67-chat-actions#intro-p2`) | 2 |
| + oversized table split by rows (final) | 131 | 43 (`61-smart-listing-flow#where-the-finished-listing-goes-and-its-status`) | 192 | 792 (`65-photo-studio-joffrey-plan-features#photo-editor-edit-a-listing-photo`) | 0 |
