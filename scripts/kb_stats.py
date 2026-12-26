"""Chunk statistics for the KB, with and without the two rules added after looking at real chunks.

    uv run python scripts/kb_stats.py
"""
from __future__ import annotations

import statistics
import sys
from dataclasses import replace
from pathlib import Path

from joffrey.kb.chunker import ChunkingConfig
from joffrey.kb.retriever import Retriever

ROOT = Path(__file__).resolve().parents[1]


def stats(name: str, cfg: ChunkingConfig) -> str:
    r = Retriever(ROOT / "kb", cfg=cfg)
    sizes = sorted(c.tokens for c in r.chunks)
    small = min(r.chunks, key=lambda c: c.tokens)
    big = max(r.chunks, key=lambda c: c.tokens)
    return (f"| {name} | {len(sizes)} | {sizes[0]} (`{small.id}`) | {statistics.median(sizes):.0f} | "
            f"{sizes[-1]} (`{big.id}`) | {sum(1 for s in sizes if s > cfg.max_tokens)} |")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    base = ChunkingConfig()
    r = Retriever(ROOT / "kb")
    whole = len(r.full_kb(partner=True)) // 4 + sum(len(t) for t in r.pinned.values()) // 4
    print(f"KB: {len(list((ROOT / 'kb').glob('*.md')))} files, about {whole:,} tokens in total "
          f"(the stage-0 prompt carried all of it on every message).\n")
    print("| Chunker | Chunks | Smallest (tokens) | Median | Largest | Over max |")
    print("|---|---|---|---|---|---|")
    print(stats("Headings only", replace(base, merge_tiny_intro=False, split_oversized_blocks=False)))
    print(stats("+ tiny intro leads next section", replace(base, split_oversized_blocks=False)))
    print(stats("+ oversized table split by rows (final)", base))


if __name__ == "__main__":
    main()
