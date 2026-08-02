"""Loader for the versioned prompt files in ``app/prompts/`` (PROMPT_GUIDE §2).

The changelog header (first line, an HTML comment) is stripped at load time so
it never reaches the model — only the prompt body is returned.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

_PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


@lru_cache
def load_prompt(name: str) -> str:
    """Return the body of ``app/prompts/<name>`` without its changelog header."""
    text = (_PROMPTS_DIR / name).read_text(encoding="utf-8")
    lines = text.splitlines()
    if lines and lines[0].lstrip().startswith("<!--"):
        lines = lines[1:]
    return "\n".join(lines).strip()
