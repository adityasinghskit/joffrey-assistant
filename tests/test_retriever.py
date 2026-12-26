import numpy as np

from joffrey.kb.retriever import Retriever, SearchParams, build_query


class KeywordEmbedder:
    """Deterministic stand-in for the embedding model: one dimension per vocabulary word."""
    VOCAB = ["refund", "money", "payout", "photo", "picture", "image", "partner", "commission"]

    def embed(self, texts):
        out = np.zeros((len(texts), len(self.VOCAB)), dtype=np.float32)
        for i, t in enumerate(texts):
            for j, w in enumerate(self.VOCAB):
                out[i, j] = t.lower().count(w)
        n = np.linalg.norm(out, axis=1, keepdims=True)
        n[n == 0] = 1
        return out / n


def make_kb(tmp_path):
    (tmp_path / "00-overview.md").write_text("# Overview\nAlways included.", encoding="utf-8")
    (tmp_path / "10-pay.md").write_text(
        "# Payments\n## Payouts\nWhen your money and payout arrive. " + "filler " * 40 +
        "\n## Refunds\nHow a refund works for money back. " + "filler " * 40, encoding="utf-8")
    (tmp_path / "20-media.md").write_text(
        "# Media\n## Photos\nUpload a photo or picture or image. " + "filler " * 40, encoding="utf-8")
    (tmp_path / "70-partner-program.md").write_text(
        "# Partners\n## Commissions\nPartner commission rates. " + "filler " * 40, encoding="utf-8")
    return Retriever(tmp_path, KeywordEmbedder())


def test_pinned_doc_is_not_a_chunk(tmp_path):
    r = make_kb(tmp_path)
    assert "00-overview.md" in r.pinned and all(c.file != "00-overview.md" for c in r.chunks)


def test_hybrid_ranks_the_right_chunk_first(tmp_path):
    r = make_kb(tmp_path)
    assert r.search("how do I get a refund")[0].chunk.id == "10-pay#refunds"
    assert r.search("change my picture")[0].chunk.id == "20-media#photos"


def test_dense_alone_finds_a_synonym_bm25_misses(tmp_path):
    r = make_kb(tmp_path)
    assert r.search("image", mode="dense")[0].chunk.id == "20-media#photos"


def test_partner_docs_only_in_partner_sessions(tmp_path):
    r = make_kb(tmp_path)
    assert all(h.chunk.audience == "all" for h in r.search("partner commission"))
    assert r.search("partner commission", partner=True)[0].chunk.id == "70-partner-program#commissions"


def test_token_budget_keeps_at_least_one_hit(tmp_path):
    r = make_kb(tmp_path)
    hits = r.search("refund money payout", p=SearchParams(token_budget=1))
    assert len(hits) == 1


def test_query_keeps_the_message_and_trims_old_context_first():
    p = SearchParams(history_turns=2, query_chars=40)
    q = build_query("which plan?", ["a" * 100, "how do templates work"], p)
    assert q.endswith("which plan?") and len(q) <= 40 and "templates" in q
