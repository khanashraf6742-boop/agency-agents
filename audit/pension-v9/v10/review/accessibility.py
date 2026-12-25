"""Accessibility Auditor — defaults to finding barriers.

Persona: testing/testing-accessibility-auditor.md ("if it is not tested with a
screen reader, it is not accessible"). This audit cannot run a screen reader, so
it measures what it can and says what it could not test.
"""

from __future__ import annotations

import re
from collections import Counter

from .base import Context, Finding

PERSONA = "testing/testing-accessibility-auditor.md"
NAME = "accessibility"


def _lum(rgb) -> float:
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def _contrast(fg, bg) -> float:
    a, b = _lum(fg), _lum(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    doc = ctx.doc

    # 1. fonts embedded (a substitute font changes line breaks and can drop glyphs)
    embedded, not_embedded = set(), set()
    for pno in range(doc.page_count):
        for xref, ext, _ftype, basefont, name, _enc in doc[pno].get_fonts():
            # xref 0 means the face is referenced but not embedded in the file
            (embedded if xref else not_embedded).add(basefont or name)
    out.append(Finding(
        NAME, "critical" if not_embedded else "low",
        f"{len(embedded)} fonts embedded, {len(not_embedded)} not: {sorted(not_embedded)[:4]}",
        "An unembedded face is re-rendered with a substitute by the reader's viewer, which "
        "changes metrics and can silently drop glyphs.",
        count=len(not_embedded), fix="embed every face", sample=sorted(not_embedded)[:4]))

    # 2. contrast, sampled from the rendered page (text colour against the pixel behind it)
    low = []
    for pno in range(1, doc.page_count + 1, 3):
        page = doc[pno - 1]
        pix = page.get_pixmap(dpi=72, colorspace="rgb")
        w, h = pix.width, pix.height
        for span in ctx.spans(pno):
            x0, y0, x1, y1 = span["bbox"]
            px, py = int(x0 - 3), int((y0 + y1) / 2)
            if not (0 <= px < w and 0 <= py < h):
                continue
            idx = (py * w + px) * 3
            bg = (pix.samples[idx], pix.samples[idx + 1], pix.samples[idx + 2])
            c = span["color"]
            fg = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
            ratio = _contrast(fg, bg)
            if ratio < 4.5:
                low.append((pno, round(ratio, 2), span["text"][:30], fg, bg))
    worst = sorted(low, key=lambda r: r[1])[:5]
    out.append(Finding(
        NAME, "high" if len(low) > 40 else "medium" if low else "low",
        f"{len(low)} text spans fall below the WCAG AA 4.5:1 contrast ratio (sampled every third page)",
        "Body copy at 9 pt needs 4.5:1; muted greys on tinted boxes are where this fails.",
        count=len(low), fix="darken the muted and warning colours", sample=[f"p{p} {r}:1 {t!r}" for p, r, t, *_ in worst]))

    # 3. reading order: extracted text should follow the visual top-to-bottom order
    disorder = []
    for pno in range(1, doc.page_count + 1, 4):
        ys = [s["bbox"][1] for s in ctx.spans(pno)]
        drops = sum(1 for a, b in zip(ys, ys[1:]) if b < a - 24)
        if drops > 3:
            disorder.append((pno, drops))
    out.append(Finding(
        NAME, "high" if disorder else "low",
        f"{len(disorder)} sampled pages extract out of visual order",
        "A screen reader follows the content stream, not the picture: out-of-order blocks "
        "are read aloud in the wrong sequence.",
        count=len(disorder), fix="flatten the tables or re-order the flowables", sample=disorder[:5]))

    # 4. heading ladder monotony (we have no tagged headings, so size is the only cue)
    sizes = Counter()
    for pno in range(1, doc.page_count + 1, 3):
        for span in ctx.spans(pno):
            sizes[round(span["size"], 1)] += 1
    ladder = sorted(s for s in sizes if sizes[s] > 40)
    out.append(Finding(
        NAME, "low" if len(ladder) >= 3 else "medium",
        f"type ladder in use: {ladder}",
        "Without tagged headings a reader with a screen reader has size and the outline; "
        "both should be unambiguous.",
        count=len(ladder), fix="none" if len(ladder) >= 3 else "widen the ladder"))

    # 5. what this audit could not test
    out.append(Finding(
        NAME, "high",
        "not tested: screen-reader traversal, tagged reading order, form/link semantics",
        "The file has no structure tree (see the colophon), so assistive technology reads it "
        "as one text stream. This is the honest boundary of the edition's accessibility claim: "
        "navigation and contrast are engineered, semantics are not.",
        count=1, fix="tagged output — out of scope for this toolchain"))

    # 6. language and title
    lang = doc.xref_get_key(doc.pdf_catalog(), "Lang")
    out.append(Finding(
        NAME, "critical" if lang[1] in ("null", "") else "low",
        f"document language: {lang[1]}",
        "Without /Lang a screen reader falls back to the application locale and may "
        "pronounce Indian-English dates and figures wrongly.",
        count=1, fix="none" if lang[1] != "null" else "set /Lang"))
    return out
