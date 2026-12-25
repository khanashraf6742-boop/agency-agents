"""UI Finish-Gate Reviewer — the last 2% that makes print look deliberate.

Persona: design/design-ui-finish-gate-reviewer.md ("allergic to interchangeable").
Checks the mechanical finish: running heads, orphans, numerals, punctuation.
"""

from __future__ import annotations

import re
from collections import Counter

from .base import Context, Finding

PERSONA = "design/design-ui-finish-gate-reviewer.md"
NAME = "finish_gate"


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    doc = ctx.doc

    # 1. running head must name the chapter the page is actually in
    wrong_head = []
    for pno in range(1, doc.page_count + 1):
        page = doc[pno - 1]
        head = page.get_textbox(__import__("pymupdf").Rect(30, 30, 400, 46)).strip()
        if not head or head.startswith("CCS (Pension) Rules, 2021") or "v10" in head:
            continue
        chapter = ctx.chapter_of_page(pno)
        if chapter and head and head.lower() not in chapter.lower() and chapter.lower() not in head.lower():
            wrong_head.append((pno, head[:34], chapter[:34]))
    out.append(Finding(
        NAME, "high" if len(wrong_head) > 3 else "low",
        f"{len(wrong_head)} pages carry a running head that names the wrong chapter",
        "The head is the only orientation cue on a 180-page reference; a head that trails "
        "one chapter behind is worse than no head at all.",
        count=len(wrong_head), fix="drive the head from the page map, not from flow order",
        sample=[f"p{p}: head={h!r} page={c!r}" for p, h, c in wrong_head[:6]]))

    # 2. orphan headings: a heading as the last thing on a page
    orphans = []
    for pno in range(1, doc.page_count + 1):
        spans = list(ctx.spans(pno))
        if not spans:
            continue
        last = max(spans, key=lambda s: s["bbox"][3])
        if last["size"] >= 10.5 and len(last["text"].strip()) < 60 and last["bbox"][3] > doc[pno - 1].rect.height - 90:
            orphans.append((pno, last["text"][:40]))
    out.append(Finding(
        NAME, "medium" if orphans else "low",
        f"{len(orphans)} pages end on a heading with nothing under it",
        "A heading stranded at the foot of a page reads as a printing fault.",
        count=len(orphans), fix="add a conditional page break before headings", sample=orphans[:5]))

    # 3. numeral formatting consistency (Indian grouping vs Western)
    from ..transform import inr as indian
    western, ungrouped = [], []
    for m in re.finditer(r"Rs\.\s*([\d,]+(?:\.\d+)?)", ctx.text):
        raw = m.group(1).rstrip(",")
        if "." in raw:
            continue
        digits = raw.replace(",", "")
        if not digits.isdigit():
            continue
        if indian(int(digits)) != raw:
            (western if "," in raw else ungrouped).append(m.group(0))
    western = sorted(set(western))
    ungrouped = sorted(set(ungrouped))
    out.append(Finding(
        NAME, "high" if western or ungrouped else "low",
        f"{len(western)} western-grouped and {len(ungrouped)} ungrouped rupee figures",
        "Indian digit grouping (1,25,000) is the register the rest of the book uses; a single "
        "1,250,000 in the middle of it looks like a different currency.",
        count=len(western) + len(ungrouped), fix="route every figure through one formatter",
        sample=(western + ungrouped)[:5]))

    # 4. punctuation hygiene
    double_space = len(re.findall(r"\S  +\S", ctx.text))
    space_before_punct = len(re.findall(r"\s+[,;:.](?!\d)", ctx.text))
    straight_quote = ctx.text.count("'")
    curly = ctx.text.count("’")
    out.append(Finding(
        NAME, "low" if double_space + space_before_punct < 30 else "medium",
        f"{double_space} double spaces, {space_before_punct} spaces before punctuation",
        "Invisible individually, cumulative at 180 pages.",
        count=double_space + space_before_punct, fix="clean the generated strings"))
    out.append(Finding(
        NAME, "low" if straight_quote < 0.25 * max(1, curly + straight_quote) else "medium",
        f"quotation marks: {straight_quote} straight, {curly} curly",
        "Mixing the two in one book is the tell of a generated document.",
        count=straight_quote, fix="normalise to one style"))

    # 5. very short pages (typographic waste)
    short = []
    for pno in range(1, doc.page_count + 1):
        page = doc[pno - 1]
        spans = list(ctx.spans(pno))
        if not spans:
            continue
        bottom = max(s["bbox"][3] for s in spans)
        if bottom < page.rect.height * 0.45 and pno not in (1, 4):
            short.append((pno, round(bottom / page.rect.height, 2)))
    out.append(Finding(
        NAME, "medium" if len(short) > 12 else "low",
        f"{len(short)} pages are less than 45% full",
        "Half-empty pages break the reading rhythm and usually mean a KeepTogether is "
        "fighting the frame.",
        count=len(short), fix="relax the keep-together rules", sample=short[:6]))

    # 6. box shading consistency: every tinted box should use the same palette
    fills = Counter()
    for pno in range(1, doc.page_count + 1, 2):
        for d in doc[pno - 1].get_drawings():
            if d.get("fill") and d["rect"].width > 100 and d["rect"].height > 12:
                fills[tuple(round(c, 3) for c in d["fill"])] += 1
    out.append(Finding(
        NAME, "low" if len(fills) <= 6 else "medium",
        f"{len(fills)} distinct box fills in use on sampled pages",
        "A reference book should have a small, learnable palette: cue, steps, card, warning.",
        count=len(fills), fix="fold the extra tints into the palette",
        sample=[f"{v}× {k}" for k, v in fills.most_common(8)]))
    return out
