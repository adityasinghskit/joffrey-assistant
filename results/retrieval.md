# Retrieval results

Picked on dev: `w_dense=3.0`, `w_bm25=0.25`, `history_turns=0`, `rrf_k=60`.

| Config | R@1 | R@3 | R@5 | R@8 | MRR | R@8 served (4k budget) |
|---|---|---|---|---|---|---|
| **test split (30 cases)** | | | | | | |
| BM25 only | 36.7% | 63.3% | 66.7% | 76.7% | 0.512 | 76.7% |
| Dense only | 76.7% | 83.3% | 93.3% | 93.3% | 0.826 | 93.3% |
| Hybrid, equal weights | 63.3% | 80.0% | 90.0% | 90.0% | 0.740 | 90.0% |
| Hybrid, tuned on dev | 76.7% | 83.3% | 93.3% | 93.3% | 0.817 | 93.3% |
| Hybrid, tuned, + 2 history turns | 66.7% | 80.0% | 93.3% | 96.7% | 0.754 | 96.7% |
| **dev split (61 cases)** | | | | | | |
| BM25 only | 45.9% | 63.9% | 68.9% | 77.0% | 0.576 | 77.0% |
| Dense only | 68.9% | 85.2% | 95.1% | 98.4% | 0.792 | 98.4% |
| Hybrid, equal weights | 63.9% | 78.7% | 93.4% | 96.7% | 0.745 | 96.7% |
| Hybrid, tuned on dev | 72.1% | 83.6% | 95.1% | 98.4% | 0.813 | 98.4% |
| Hybrid, tuned, + 2 history turns | 70.5% | 82.0% | 95.1% | 98.4% | 0.801 | 98.4% |

Prompt size: whole KB ≈ 35,359 tokens; RAG ≈ 737 (overview) + 2,151 (retrieved, average) tokens.

Misses of the tuned config at k=8 (all splits):

- `R01` 'Is it possible for you to set a publish time on one of my listings?': rank 14, top 3 ['62-listing-manager-bulk-templates#the-listing-editor-new-listing-edit-listing/scheduling-a-publish-premium-plan', '62-listing-manager-bulk-templates#common-problems-and-fixes', '62-listing-manager-bulk-templates#the-listing-editor-new-listing-edit-listing/bottom-bar-buttons']
- `R08` 'so how is that priced?': rank 16, top 3 ['61-smart-listing-flow#what-costs-credits', '64-orders-dashboard-pinterest#cost-calculator-public-page', '30-plans-credits-payments#what-costs-credits']
- `R13` 'Could you create several listings at once for me?': rank 14, top 3 ['62-listing-manager-bulk-templates#bulk-listing-listings-new-bulk-listing-or-sidebar-bulk-listing-premium-plan', '61-smart-listing-flow#intro', '62-listing-manager-bulk-templates#common-problems-and-fixes']

KB gaps (not scored): 'Where do I change the bank account my money goes to?'; 'Do you reply in Spanish or Hindi?'
