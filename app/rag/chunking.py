"""Markdown chunking with heading breadcrumbs (Doc 07 §2.2).

Pure functions — **no** ``chromadb`` import here, so the splitter is trivially
unit-testable. Each chunk is made self-contained by prepending the heading path
(``"MCMV > Faixa 2 > Limites"``) so a retrieved fragment carries its context.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import pairwise

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_FENCE_RE = re.compile(r"^\s*```")
# Preferred split boundaries, coarse → fine (recursive character splitting).
_SEPARATORS: tuple[str, ...] = ("\n\n", "\n", ". ", " ", "")


@dataclass(frozen=True)
class TextChunk:
    """A chunk of a document with its heading context (Doc 07 §2.2-3)."""

    text: str
    breadcrumb: str
    section: str
    chunk_index: int


def _iter_sections(markdown: str) -> Iterator[tuple[str, str, str]]:
    """Yield ``(breadcrumb, section, body)`` per heading path in reading order.

    Text before the first heading is emitted with empty breadcrumb/section.
    Fenced code blocks are passed through verbatim (``#`` inside them is not a heading).
    """
    stack: list[tuple[int, str]] = []
    body: list[str] = []
    in_fence = False

    def flush() -> Iterator[tuple[str, str, str]]:
        text = "\n".join(body).strip()
        if text:
            titles = [title for _, title in stack]
            yield " > ".join(titles), (titles[-1] if titles else ""), text

    for line in markdown.splitlines():
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            body.append(line)
            continue
        heading = None if in_fence else _HEADING_RE.match(line)
        if heading is None:
            body.append(line)
            continue
        yield from flush()
        body = []
        level = len(heading.group(1))
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, heading.group(2)))
    yield from flush()


def _hard_split(text: str, size: int, overlap: int) -> list[str]:
    """Fixed-width character windows with ``overlap`` (last resort)."""
    step = max(size - overlap, 1)
    return [text[i : i + size] for i in range(0, len(text), step)]


def _split_text(
    text: str, size: int, overlap: int, seps: tuple[str, ...] = _SEPARATORS
) -> list[str]:
    """Recursively split ``text`` to ~``size`` chars, breaking on the coarsest
    separator that fits, then applying ``overlap`` between adjacent chunks."""
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []

    sep = next((s for s in seps if s and s in text), "")
    if sep == "":
        return _hard_split(text, size, overlap)

    rest = seps[seps.index(sep) + 1 :]
    chunks: list[str] = []
    current = ""
    for part in text.split(sep):
        piece = part if not current else sep + part
        if len(current) + len(piece) <= size:
            current += piece
        else:
            if current:
                chunks.append(current)
                current = ""
            if len(part) > size:
                sub = _split_text(part, size, overlap, rest)
                chunks.extend(sub[:-1])
                current = sub[-1] if sub else ""
            else:
                current = part
    if current:
        chunks.append(current)
    return _apply_overlap(chunks, overlap)


def _apply_overlap(chunks: list[str], overlap: int) -> list[str]:
    """Prepend the previous chunk's tail (``overlap`` chars) to each next chunk."""
    if overlap <= 0 or len(chunks) <= 1:
        return chunks
    out = [chunks[0]]
    for prev, chunk in pairwise(chunks):
        tail = prev[-overlap:].lstrip()
        out.append(f"{tail} {chunk}".strip())
    return out


def chunk_markdown(text: str, *, chunk_size: int, chunk_overlap: int) -> list[TextChunk]:
    """Split ``text`` into breadcrumb-prefixed chunks (Doc 07 §2.2)."""
    result: list[TextChunk] = []
    for breadcrumb, section, body in _iter_sections(text):
        for piece in _split_text(body, chunk_size, chunk_overlap):
            chunk_text = f"{breadcrumb}\n\n{piece}" if breadcrumb else piece
            result.append(
                TextChunk(
                    text=chunk_text,
                    breadcrumb=breadcrumb,
                    section=section,
                    chunk_index=len(result),
                )
            )
    return result
