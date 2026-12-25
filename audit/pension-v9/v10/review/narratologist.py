"""Narratologist — is the prose actually written, or templated?

Persona: academic/academic-narratologist.md ("every story is an argument").
Measures how much of the explanation layer is a template with a name dropped in.
"""

from __future__ import annotations

import re
from collections import Counter

from .base import Context, Finding

PERSONA = "academic/academic-narratologist.md"
NAME = "narratologist"


def _shape(line: str) -> str:
    """Collapse a sentence to its template: text in quotes and figures removed."""
    s = re.sub(r"'[^']*'", "<X>", line)
    s = re.sub(r"Rs\.\s*[\d,]+(\.\d+)?", "<RS>", s)
    s = re.sub(r"Rule \d+(\(\d+\))?(\([a-z]\))?", "<RULE>", s)
    s = re.sub(r"\b\d+\b", "<N>", s)
    return s.strip()


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    items = ctx.items
    lines = [ln for i in items for ln in i["explanations"]]
    shapes = Counter(_shape(ln) for ln in lines)
    top_shape, top_count = shapes.most_common(1)[0]
    share = top_count / len(lines)
    out.append(Finding(
        NAME, "critical" if share > 0.35 else "high" if share > 0.20 else "medium" if share > 0.12 else "low",
        f"one explanation template covers {share:.0%} of the {len(lines)} explanation lines",
        f"Most common shape: {top_shape[:110]!r} — used {top_count} times. A reader who "
        "meets the same sentence 300 times stops reading it.",
        count=top_count, fix="vary the sentence per trap class and per rule",
        sample=[f"{c}× {s[:70]}" for s, c in shapes.most_common(4)]))

    # stem patterns
    stems = [_shape(i["stem"]) for i in items]
    stem_shapes = Counter(stems)
    s_top, s_count = stem_shapes.most_common(1)[0]
    out.append(Finding(
        NAME, "high" if s_count / len(stems) > 0.30 else "medium" if s_count / len(stems) > 0.18 else "low",
        f"the most repeated stem shape accounts for {s_count / len(stems):.0%} of items",
        f"Shape: {s_top[:110]!r} ({s_count} items). Distinct stems matter less than "
        "distinct *asks*: two items with the same shape read as one item twice.",
        count=s_count, fix="rewrite the surplus stems around their own key proposition",
        sample=[f"{c}× {s[:70]}" for s, c in stem_shapes.most_common(4)]))

    # sentence length — measured after the renderer's own split rule, so this is
    # what the reader actually meets on the page
    from .. import content as C

    from ..render import split_prose

    def rendered_parts(card: str) -> list[int]:
        return [len(p.split()) for p in split_prose(card)]

    sizes = [n for _r, (_t, card) in C.RULES.items() for n in rendered_parts(card)]
    long_cards = [n for n in sizes if n > 60]
    out.append(Finding(
        NAME, "medium" if long_cards else "low",
        f"card paragraphs average {sum(sizes) / len(sizes):.0f} words; "
        f"{len(long_cards)} still exceed 60 after the split",
        "Cards are the revision layer — they are meant to be re-read at speed, which a "
        "90-word paragraph defeats.",
        count=len(long_cards), fix="split the longest cards into position + figures"))

    # vocabulary monotony: how often 'under Rule N' closes a sentence
    lines = [ln for i in items for ln in i["explanations"]]
    tail = sum(1 for ln in lines if re.search(r"under Rule \d+[^.]*\.$", ln))
    out.append(Finding(
        NAME, "medium" if tail / len(lines) > 0.6 else "low",
        f"{tail / len(lines):.0%} of explanation lines end with 'under Rule N…'",
        "Ending every sentence with the same citation is a rhythm the eye learns to skip; the "
        "phrasing now rotates by trap class and item.",
        count=tail, fix="cite at the start of some lines and inline in others"))
    return out


