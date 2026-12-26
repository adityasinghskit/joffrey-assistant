"""Retrieval evaluation: ablations, tuning on a dev split, and the score on a held-out test split.

    uv run python -m eval.retrieval.run            # writes results/retrieval.json, .md and recall_at_k.png

Scoring
- Each case lists ``expected`` groups of chunk ids. A group is satisfied when ANY of its ids is retrieved
  (the same answer can live in two docs); a case is a hit only when EVERY group is satisfied (strict).
- hit rank = the smallest k at which the case becomes a hit. recall@k = share of cases with hit rank <= k;
  MRR = mean of 1 / hit rank (0 when not found in the top 20).
- Cases with no expected chunk are questions the KB cannot answer. They are reported, not scored.
- Unknown chunk ids stop the run: a renamed heading must not silently turn into a "miss".

Splits: a case goes to test when sha256(id) puts it in the bottom 30%: stable across runs and machines.
Weights and history turns are picked on dev only; test is scored once with the picked settings.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path

from dotenv import load_dotenv

from joffrey.kb.embeddings import GeminiEmbedder
from joffrey.kb.retriever import Retriever, SearchParams

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"
KS = list(range(1, 11))
DEPTH = 20


def load_cases(path: Path, retriever: Retriever) -> list[dict]:
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    unknown = {i for c in cases for g in c["expected"] for i in g if i not in retriever.by_id}
    if unknown:
        sys.exit(f"unknown chunk ids in the test set: {sorted(unknown)}")
    return cases


def is_test(case_id: str) -> bool:
    return int(hashlib.sha256(case_id.encode()).hexdigest(), 16) % 100 < 30


def hit_rank(ids: list[str], expected: list[list[str]]) -> int | None:
    worst = 0
    for group in expected:
        ranks = [ids.index(i) + 1 for i in group if i in ids]
        if not ranks:
            return None
        worst = max(worst, min(ranks))
    return worst


def score(retriever: Retriever, cases: list[dict], p: SearchParams, mode: str) -> dict:
    """Ranks to depth 20 with no token budget (for the curve and MRR), plus recall@8 as served:
    top 8 under the 4k-token budget."""
    deep = replace(p, top_k=DEPTH, token_budget=10**9)
    ranks, served, misses = [], [], []
    for c in cases:
        ids = [h.chunk.id for h in retriever.search(c["question"], c["history"], c["partner"], deep, mode)]
        r = hit_rank(ids, c["expected"])
        ranks.append(r)
        got = [h.chunk.id for h in retriever.search(c["question"], c["history"], c["partner"], p, mode)]
        served.append(hit_rank(got, c["expected"]) is not None)
        if r is None or r > p.top_k:
            misses.append({"id": c["id"], "question": c["question"], "rank": r, "top3": ids[:3]})
    n = len(cases)
    return {
        "n": n,
        "recall_at": {k: sum(1 for r in ranks if r and r <= k) / n for k in KS},
        "mrr": sum(1 / r for r in ranks if r) / n,
        "recall_at_8_served": sum(served) / n,
        "misses": misses,
    }


def main() -> None:
    load_dotenv(ROOT / ".env")
    retriever = Retriever(ROOT / "kb", GeminiEmbedder(cache_dir=ROOT / ".cache"))
    cases = load_cases(ROOT / "eval/retrieval/testset.jsonl", retriever)
    gaps = [c for c in cases if not c["expected"]]
    scored = [c for c in cases if c["expected"]]
    dev = [c for c in scored if not is_test(c["id"])]
    test = [c for c in scored if is_test(c["id"])]
    print(f"{len(scored)} scored cases ({len(dev)} dev / {len(test)} test), {len(gaps)} KB gaps")

    base = SearchParams()
    # 1. Tune on dev only.
    grid = []
    for wd, wb, turns in itertools.product([1.0, 1.5, 2.0, 3.0], [0.25, 0.5, 1.0], [0, 1, 2]):
        p = replace(base, w_dense=wd, w_bm25=wb, history_turns=turns)
        s = score(retriever, dev, p, "hybrid")
        grid.append((s["recall_at"][8], s["mrr"], p))
    grid.sort(key=lambda g: (g[0], g[1]), reverse=True)
    best = grid[0][2]
    print(f"picked on dev: w_dense={best.w_dense} w_bm25={best.w_bm25} history_turns={best.history_turns}")

    # 2. Ablations, each on dev and on test.
    configs = {
        "BM25 only": (replace(best, w_dense=0, w_bm25=1), "bm25"),
        "Dense only": (replace(best, w_dense=1, w_bm25=0), "dense"),
        "Hybrid, equal weights": (replace(best, w_dense=1.0, w_bm25=1.0), "hybrid"),
        "Hybrid, tuned on dev": (best, "hybrid"),
        "Hybrid, tuned, + 2 history turns": (replace(best, history_turns=2), "hybrid"),
    }
    results = {name: {"dev": score(retriever, dev, p, m), "test": score(retriever, test, p, m),
                      "all": score(retriever, scored, p, m)} for name, (p, m) in configs.items()}

    tokens_full = len(retriever.full_kb(partner=True)) // 4 + sum(len(t) for t in retriever.pinned.values()) // 4
    served_tokens = [sum(h.chunk.tokens for h in retriever.search(c["question"], c["history"], c["partner"], best))
                     for c in scored]
    out = {
        "cases": {"scored": len(scored), "dev": len(dev), "test": len(test), "kb_gaps": [c["question"] for c in gaps]},
        "picked": asdict(best),
        "tuning_top5": [{"recall_at_8": g[0], "mrr": g[1], "w_dense": g[2].w_dense, "w_bm25": g[2].w_bm25,
                         "history_turns": g[2].history_turns} for g in grid[:5]],
        "prompt_tokens": {"whole_kb": tokens_full,
                          "rag_avg_retrieved": round(sum(served_tokens) / len(served_tokens)),
                          "rag_overview": sum(len(t) for t in retriever.pinned.values()) // 4},
        "results": results,
        "embedding_calls_this_run": retriever.embedder.calls,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "retrieval.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    write_markdown(out)
    plot(results)
    sys.stdout.reconfigure(encoding="utf-8")
    print((RESULTS / "retrieval.md").read_text(encoding="utf-8"))


def write_markdown(out: dict) -> None:
    rows = ["| Config | R@1 | R@3 | R@5 | R@8 | MRR | R@8 served (4k budget) |", "|---|---|---|---|---|---|---|"]
    for split in ("test", "dev"):
        rows.append(f"| **{split} split ({out['cases'][split]} cases)** | | | | | | |")
        for name, r in out["results"].items():
            s = r[split]
            a = s["recall_at"]
            rows.append(f"| {name} | {a[1]:.1%} | {a[3]:.1%} | {a[5]:.1%} | {a[8]:.1%} | {s['mrr']:.3f} | "
                        f"{s['recall_at_8_served']:.1%} |")
    t = out["prompt_tokens"]
    misses = out["results"]["Hybrid, tuned on dev"]["all"]["misses"]
    text = "\n".join([
        "# Retrieval results", "",
        f"Picked on dev: `w_dense={out['picked']['w_dense']}`, `w_bm25={out['picked']['w_bm25']}`, "
        f"`history_turns={out['picked']['history_turns']}`, `rrf_k={out['picked']['rrf_k']}`.", "",
        *rows, "",
        f"Prompt size: whole KB ≈ {t['whole_kb']:,} tokens; RAG ≈ {t['rag_overview']:,} (overview) + "
        f"{t['rag_avg_retrieved']:,} (retrieved, average) tokens.", "",
        "Misses of the tuned config at k=8 (all splits):", "",
        *[f"- `{m['id']}` {m['question']!r}: rank {m['rank']}, top 3 {m['top3']}" for m in misses], "",
        "KB gaps (not scored): " + "; ".join(repr(q) for q in out["cases"]["kb_gaps"]),
    ])
    (RESULTS / "retrieval.md").write_text(text + "\n", encoding="utf-8")


def plot(results: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    series = [("BM25 only", "#257de0"), ("Dense only", "#f47230"), ("Hybrid, tuned on dev", "#00b894")]
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    for name, color in series:
        ys = [results[name]["all"]["recall_at"][k] * 100 for k in KS]
        ax.plot(KS, ys, color=color, linewidth=2, marker="o", markersize=4, label=name)
    ax.axvline(8, color="#999999", linewidth=1, linestyle=":")
    ax.text(8.1, 98.5, "k = 8 (served)", color="#666666", fontsize=8)
    ax.set_xlabel("k (chunks retrieved)", color="#666666")
    ax.set_ylabel("strict recall@k (%)", color="#666666")
    ax.set_title("Recall@k on all scored cases", loc="left", color="#191919", fontsize=11)
    ax.set_xticks(KS)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#cccccc")
    ax.tick_params(colors="#666666")
    ax.legend(loc="center right", frameon=False, fontsize=9, labelcolor="#191919")
    fig.tight_layout()
    fig.savefig(RESULTS / "recall_at_k.png")


if __name__ == "__main__":
    main()
