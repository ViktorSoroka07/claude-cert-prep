"""Shared helpers for turning `pdftotext -layout` output into clean prose."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path


def pdf_lines(pdf: Path) -> list[str]:
    out = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", "-layout", str(pdf), "-"],
        check=True, capture_output=True, encoding="utf-8",
    ).stdout
    return out.replace("\f", "\n").splitlines()


def drop(lines: list[str], patterns: list[str]) -> list[str]:
    noise = [re.compile(p) for p in patterns]
    return [ln for ln in lines if not any(n.search(ln) for n in noise)]


def join(lines: list[str]) -> str:
    """Join wrapped lines into paragraphs; a blank line separates paragraphs.

    A line ending in an ASCII hyphen after a non-space joins without a space,
    because these PDFs break compounds such as "4,200-token" across lines and
    never hyphenate ordinary words.
    """
    paras, cur = [], ""
    for raw in lines:
        ln = " ".join(raw.split())
        if not ln:
            if cur:
                paras.append(cur)
                cur = ""
            continue
        if not cur:
            cur = ln
        elif re.search(r"\S-$", cur):
            cur += ln
        else:
            cur += " " + ln
    if cur:
        paras.append(cur)
    return "\n\n".join(paras)


def split_by_letters(text: str, letters: list[str]) -> dict[str, str] | None:
    """Split "A does x. C does y. D does z." into {A: ..., C: ..., D: ...}.

    Letters are searched in the given order, each only after the previous
    one, so an article "A" inside a sentence cannot start a new entry early.
    Returns None when any expected letter is missing.
    """
    starts = []
    pos = 0
    for i, letter in enumerate(letters):
        pat = re.compile(rf"(?:^|(?<=[.;)]\s)){letter}\b(?=[ ,’'])")
        m = pat.search(text, pos)
        if not m or (i == 0 and m.start() != 0):
            return None
        starts.append(m.start())
        pos = m.end()
    starts.append(len(text))
    return {
        letter: text[starts[i]:starts[i + 1]].strip()
        for i, letter in enumerate(letters)
    }
