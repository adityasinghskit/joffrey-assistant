"""Heading-aware chunking for markdown help docs.

Why headings and not fixed-size windows: help docs are already written one topic per section, so the
section is the natural unit of an answer. Fixed windows cut answers in half and need overlap everywhere.

Rules, each one learned on the real KB (see docs/decisions/002-chunking.md):

1. One chunk per ``##`` / ``###`` section. Its id is ``<file stem>#<h2-slug>[/<h3-slug>]``.
2. The embedded text starts with the heading path (``Listings > Row menu``), so a short section still
   says what it is about.
3. A section under ``min_tokens`` merges into its neighbour, but only inside the same ``##`` section.
4. Text before the first ``##`` (an intro) under ``min_tokens`` is put at the start of the next section
   instead of becoming a 7-token chunk of its own.
5. A section over ``max_tokens`` is split at blank-line blocks into ~``target_tokens`` parts (ids get
   ``-p2``, ``-p3``...). The last block of a part is repeated at the start of the next one when it is
   short (at most ``overlap_max_tokens``), so a lead-in line stays with what it introduces.
6. A single block over ``max_tokens`` is split too: a table by rows with its header repeated in every
   part, anything else by lines.
7. ``<!-- q: ... -->`` lines are example questions: removed from the text and embedded separately.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

CHARS_PER_TOKEN = 4  # good enough for English prose; only used for sizing, never for billing
_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_QUESTION = re.compile(r"^\s*<!--\s*q:\s*(.+?)\s*-->\s*$", re.IGNORECASE)
_FENCE = re.compile(r"^\s*(```|~~~)")


def tokens(text: str) -> int:
    return -(-len(text) // CHARS_PER_TOKEN)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ChunkingConfig:
    min_tokens: int = 100
    max_tokens: int = 800
    target_tokens: int = 600
    overlap_max_tokens: int = 150
    merge_tiny_intro: bool = True        # rule 4; off only to measure what it fixes
    split_oversized_blocks: bool = True  # rule 6; ditto


@dataclass
class Chunk:
    id: str
    file: str
    heading_path: str
    section: str          # "<stem>#<h2-slug>": chunks of one ## section share it
    audience: str         # "all" | "partner"
    text: str
    questions: list[str] = field(default_factory=list)

    @property
    def tokens(self) -> int:
        return tokens(self.text)

    @property
    def embed_text(self) -> str:
        return f"{self.heading_path}\n\n{self.text}"


@dataclass
class _Section:
    path: list[str]          # [h2] or [h2, h3]; [] for an intro
    heading: str             # the heading line as written
    lines: list[str] = field(default_factory=list)
    questions: list[str] = field(default_factory=list)

    @property
    def body(self) -> str:
        return "\n".join(self.lines).strip()


@dataclass
class _Group:
    """One or more merged sections that become one chunk (or several parts if too long)."""
    path: list[str]
    heading: str
    pieces: list[str]
    questions: list[str]
    section: str
    heading_inlined: bool = False

    @property
    def text(self) -> str:
        return "\n\n".join(p for p in self.pieces if p).strip()


def chunk_markdown(name: str, markdown: str, cfg: ChunkingConfig = ChunkingConfig(),
                   audience: str = "all") -> list[Chunk]:
    stem = name.removesuffix(".md")
    title, sections = _sections(markdown, stem)
    out: list[Chunk] = []
    used: dict[str, int] = {}
    for g in _group(sections, stem, cfg):
        base = f"{stem}#" + ("/".join(slug(h) for h in g.path) if g.path else "intro")
        used[base] = used.get(base, 0) + 1
        if used[base] > 1:
            base = f"{base}-{used[base]}"
        for n, part in enumerate(_parts(g.text, cfg), start=1):
            if part.strip():
                out.append(Chunk(base if n == 1 else f"{base}-p{n}", name, " > ".join([title, *g.path]),
                                 g.section, audience, part.strip(), list(g.questions)))
    return out


def _sections(markdown: str, stem: str) -> tuple[str, list[_Section]]:
    title, cur, h2, fenced = stem, _Section([], ""), None, False
    found = [cur]
    for raw in markdown.splitlines():
        line = raw.rstrip()
        if _FENCE.match(line):
            fenced = not fenced
        elif not fenced and (m := _HEADING.match(line)):
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1 and title == stem:
                title = text
                continue
            if level in (2, 3):
                h2 = text if level == 2 else h2
                cur = _Section([text] if level == 2 else [p for p in (h2, text) if p], line)
                found.append(cur)
                continue
        elif not fenced and (q := _QUESTION.match(line)):
            cur.questions.append(q.group(1))
            continue
        cur.lines.append(line)
    return title, [s for s in found if s.body or s.questions]


def _section_of(stem: str, path: list[str]) -> str:
    return f"{stem}#{slug(path[0])}" if path else f"{stem}#intro"


def _group(sections: list[_Section], stem: str, cfg: ChunkingConfig) -> list[_Group]:
    groups: list[_Group] = []
    intro: _Section | None = None
    for s in sections:
        if cfg.merge_tiny_intro and not s.path and tokens(s.body) < cfg.min_tokens and len(sections) > 1:
            intro = s  # rule 4
            continue
        if intro:
            s = _Section(s.path, s.heading, [intro.body, "", *s.lines], intro.questions + s.questions)
            intro = None
        section = _section_of(stem, s.path)
        last = groups[-1] if groups else None
        if last and last.section == section:
            small = tokens(last.text) < cfg.min_tokens or tokens(s.body) < cfg.min_tokens
            if small and tokens(last.text) + tokens(s.body) + tokens(s.heading) <= cfg.max_tokens:  # rule 3
                shared = []
                for a, b in zip(last.path, s.path):
                    if a != b:
                        break
                    shared.append(a)
                if len(shared) < len(last.path) and not last.heading_inlined and last.heading:
                    # The id gets shorter than this group's own heading, so keep that heading in the text.
                    last.pieces[0] = f"{last.heading}\n{last.pieces[0]}".strip()
                    last.heading_inlined = True
                last.path = shared
                last.pieces.append(f"{s.heading}\n{s.body}".strip())
                last.questions += s.questions
                continue
        groups.append(_Group(list(s.path), s.heading, [s.body], list(s.questions), section))
    return groups


def _blocks(text: str) -> list[str]:
    raw = [b.strip("\n") for b in re.split(r"\n\s*\n", text) if b.strip()]
    out: list[str] = []
    carry = None
    for b in raw:  # a heading line on its own stays with the block after it
        if carry:
            b, carry = f"{carry}\n{b}", None
        if "\n" not in b and _HEADING.match(b):
            carry = b
            continue
        out.append(b)
    return out + ([carry] if carry else [])


def _is_table(block: str) -> bool:
    lines = block.splitlines()
    return len(lines) >= 3 and all(ln.lstrip().startswith("|") for ln in lines[:3])


def _split_block(block: str, cfg: ChunkingConfig) -> list[str]:
    if tokens(block) <= cfg.max_tokens or not cfg.split_oversized_blocks:
        return [block]
    lines, header = block.splitlines(), []
    if _is_table(block):  # rule 6: repeat lead-in + header row + |---| in every part
        first = next(i for i, ln in enumerate(lines) if ln.lstrip().startswith("|"))
        header, lines = lines[:first + 2], lines[first + 2:]
    budget = cfg.target_tokens - tokens("\n".join(header))
    parts, cur = [], []
    for ln in lines:
        if cur and tokens("\n".join(cur + [ln])) > budget:
            parts.append("\n".join(header + cur))
            cur = []
        cur.append(ln)
    return parts + (["\n".join(header + cur)] if cur else [])


def _parts(text: str, cfg: ChunkingConfig) -> list[str]:
    if tokens(text) <= cfg.max_tokens:
        return [text]
    parts: list[list[str]] = []
    cur: list[str] = []
    new = 0  # blocks in `cur` that are not the carried-over overlap
    for block in (p for b in _blocks(text) for p in _split_block(b, cfg)):
        if cur and sum(map(tokens, cur)) + tokens(block) > cfg.target_tokens:
            if new:
                parts.append(cur)
                cur = [cur[-1]] if tokens(cur[-1]) <= cfg.overlap_max_tokens else []  # rule 5 overlap
            else:
                cur = []  # only overlap so far: a part that is pure repetition is worthless
            new = 0
        cur.append(block)
        new += 1
    if cur and new:
        parts.append(cur)
    return ["\n\n".join(p) for p in parts]
