from joffrey.kb.chunker import ChunkingConfig, chunk_markdown, tokens

CFG = ChunkingConfig(min_tokens=20, max_tokens=120, target_tokens=80, overlap_max_tokens=30)


def words(n: int, w: str = "word") -> str:
    return " ".join([w] * n)


def test_one_chunk_per_section_with_heading_path_and_ids():
    md = f"# Guide\n\n## Setup\n{words(40)}\n\n## Billing\n### Refunds\n{words(40)}\n"
    chunks = chunk_markdown("10-guide.md", md, CFG)
    assert [c.id for c in chunks] == ["10-guide#setup", "10-guide#billing/refunds"]
    assert chunks[1].heading_path == "Guide > Billing > Refunds"
    assert chunks[1].embed_text.startswith("Guide > Billing > Refunds\n\n")


def test_tiny_intro_leads_the_next_section():
    md = f"# Guide\nThis guide is short.\n\n## Setup\n{words(40)}\n"
    chunks = chunk_markdown("g.md", md, CFG)
    assert [c.id for c in chunks] == ["g#setup"]
    assert chunks[0].text.startswith("This guide is short.")


def test_small_sections_merge_only_inside_their_h2():
    md = f"## A\n### one\nshort\n### two\nshort too\n## B\n{words(40)}\n"
    ids = [c.id for c in chunk_markdown("x.md", md, CFG)]
    assert ids == ["x#a", "x#b"]  # the two ### under A merged; B stayed apart


def test_oversized_table_splits_by_rows_with_header_repeated():
    rows = "\n".join(f"| task {i} | {words(8, 'detail')} |" for i in range(40))
    md = f"## Actions\n| Task | Notes |\n|---|---|\n{rows}\n"
    chunks = chunk_markdown("t.md", md, CFG)
    assert len(chunks) > 2
    assert all(c.text.startswith("| Task | Notes |\n|---|---|") for c in chunks)
    assert all(c.tokens <= CFG.max_tokens for c in chunks)
    assert sum(c.text.count("| task ") for c in chunks) == 40  # no row lost or duplicated


def test_long_section_splits_with_short_overlap_and_part_ids():
    paras = "\n\n".join(f"Para {i}. " + words(15) for i in range(12))
    chunks = chunk_markdown("p.md", f"## Long\n{paras}\n", CFG)
    assert chunks[0].id == "p#long" and chunks[1].id == "p#long-p2"
    last_of_first = chunks[0].text.split("\n\n")[-1]
    assert tokens(last_of_first) <= CFG.overlap_max_tokens
    assert chunks[1].text.startswith(last_of_first)


def test_example_questions_are_pulled_out_and_headings_in_code_fences_ignored():
    md = "## FAQ\n<!-- q: how do I pay? -->\n```\n## not a heading\n```\n" + words(30)
    [c] = chunk_markdown("f.md", md, CFG)
    assert c.questions == ["how do I pay?"]
    assert "## not a heading" in c.text and "q:" not in c.text
