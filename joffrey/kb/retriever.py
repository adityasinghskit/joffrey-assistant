"""Hybrid retrieval: dense cosine + BM25, fused with weighted Reciprocal Rank Fusion.

    query ─┬─ embed ─ cosine vs every chunk vector ─ top 20 ─┐
           └─ tokenize ─ BM25 over every chunk ───── top 20 ─┴─ RRF ─ top k ─ token budget ─ <doc> blocks

The index is a few hundred vectors, so it lives in memory as one NumPy matrix: a search is one matrix
multiply, no vector database. ``mode`` switches off either side for ablations.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from joffrey.kb.bm25 import BM25, tokenize
from joffrey.kb.chunker import Chunk, ChunkingConfig, chunk_markdown

Mode = Literal["hybrid", "dense", "bm25"]
PINNED = ("00-overview.md",)          # always in the prompt, never retrieved
PARTNER_ONLY = ("70-partner-program.md",)


@dataclass(frozen=True)
class SearchParams:
    top_k: int = 8
    candidates: int = 20
    token_budget: int = 4000
    rrf_k: int = 60
    w_dense: float = 3.0   # picked on the dev split, see results/retrieval.md
    w_bm25: float = 0.25
    history_turns: int = 0  # dev picked 0; follow-ups are left to the search_help_docs tool
    query_chars: int = 500


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float
    dense_rank: int | None
    bm25_rank: int | None


def build_query(message: str, history: list[str], p: SearchParams) -> str:
    """The message plus the last turns, so "which plan do I need for that?" knows what "that" is.
    The message always fits; older context is cut from the front."""
    message = message.strip()[:p.query_chars]
    context = "\n".join(h.strip() for h in history[-p.history_turns:] if h.strip()) if p.history_turns else ""
    room = p.query_chars - len(message) - 1
    return f"{context[-room:]}\n{message}".strip() if context and room > 0 else message


class Retriever:
    def __init__(self, kb_dir: str | Path, embedder=None, cfg: ChunkingConfig = ChunkingConfig()):
        self.chunks: list[Chunk] = []
        self.pinned: dict[str, str] = {}
        for path in sorted(Path(kb_dir).glob("*.md")):
            text = path.read_text(encoding="utf-8")
            if path.name in PINNED:
                self.pinned[path.name] = text.strip()
            else:
                self.chunks += chunk_markdown(path.name, text, cfg, "partner" if path.name in PARTNER_ONLY else "all")
        self.by_id = {c.id: c for c in self.chunks}
        self.embedder = embedder
        self._bm25 = BM25([tokenize(f"{c.heading_path} {c.text} {' '.join(c.questions)}") for c in self.chunks])
        # One row per embedded text: each chunk body, plus each of its example questions.
        texts, owners = [], []
        for i, c in enumerate(self.chunks):
            for t in [c.embed_text, *c.questions]:
                texts.append(t)
                owners.append(i)
        self._owners = np.array(owners)
        self._vectors = embedder.embed(texts) if embedder else None

    def full_kb(self, partner: bool) -> str:
        """Stage 0: every document, as the original bot put it in its prompt."""
        return "\n\n".join(f'<doc id="{c.id}">\n{c.text}\n</doc>'
                           for c in self.chunks if partner or c.audience == "all")

    def search(self, message: str, history: list[str] = (), partner: bool = False,
               p: SearchParams = SearchParams(), mode: Mode = "hybrid",
               query_vector: np.ndarray | None = None) -> list[Hit]:
        query = build_query(message, list(history), p)
        n = len(self.chunks)
        allowed = np.array([partner or c.audience == "all" for c in self.chunks])
        fused = np.zeros(n)
        d_rank: dict[int, int] = {}
        b_rank: dict[int, int] = {}

        if mode != "bm25" and self._vectors is not None:
            q = query_vector if query_vector is not None else self.embedder.embed([query])[0]
            best = np.full(n, -np.inf, dtype=np.float32)
            np.maximum.at(best, self._owners, self._vectors @ q)  # a chunk scores as its best text
            best[~allowed] = -np.inf
            top = [i for i in np.argsort(-best, kind="stable")[:p.candidates] if np.isfinite(best[i])]
            for r, i in enumerate(top, start=1):
                d_rank[int(i)] = r
                fused[i] += p.w_dense / (p.rrf_k + r)

        if mode != "dense":
            bm = self._bm25.scores(tokenize(query))
            bm[~allowed] = 0
            top = [i for i in np.argsort(-bm, kind="stable")[:p.candidates] if bm[i] > 0]
            for r, i in enumerate(top, start=1):
                b_rank[int(i)] = r
                fused[i] += p.w_bm25 / (p.rrf_k + r)

        hits, used = [], 0
        for i in [int(i) for i in np.argsort(-fused, kind="stable") if fused[i] > 0][:p.top_k]:
            size = self.chunks[i].tokens
            if hits and used + size > p.token_budget:
                continue  # over budget: skip it, a smaller one further down may still fit
            hits.append(Hit(self.chunks[i], float(fused[i]), d_rank.get(i), b_rank.get(i)))
            used += size
        return hits

    def query_text(self, message: str, history: list[str] = (), p: SearchParams = SearchParams()) -> str:
        return build_query(message, list(history), p)


def render(hits: list[Hit]) -> str:
    return "\n\n".join(f'<doc id="{h.chunk.id}" section="{h.chunk.heading_path}">\n{h.chunk.text}\n</doc>'
                       for h in hits)
