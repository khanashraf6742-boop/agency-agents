"""Historian — dates, instruments and chronology.

Persona: academic/academic-historian.md ("history doesn't repeat, but it rhymes").
Every date and G.S.R. number in the book must trace to the source register, and
the amendment story must be in the right order.
"""

from __future__ import annotations

import re
from datetime import date, datetime

from .base import Context, Finding
from .. import content as C

PERSONA = "academic/academic-historian.md"
NAME = "historian"

DATE_RE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")
GSR_RE = re.compile(r"G\.S\.R\.\s*(\d+)\(E\)")


def _register_dates() -> set[str]:
    """Instrument dates plus the cut-off dates the book lists in its Key dates table."""
    out = set()
    for name, ref, stamp in C.SOURCES:
        for m in DATE_RE.finditer(f"{ref} {stamp}"):
            out.add(f"{int(m.group(1)):02d}.{int(m.group(2)):02d}.{m.group(3)}")
    for when, _what, _auth in C.KEY_DATES:
        out.add(when)
    return out


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    # a deliberately wrong date inside an option is the point of the option, so
    # only prose (stem, cue, explanation, card, front matter) is date-checked
    claim_text = []
    for i in ctx.items:
        # explanations quote the option they kill; a wrong date inside quotation
        # marks is the distractor, not a claim by the book
        prose = [re.sub(r"\u2018[^\u2019]*\u2019", "", x) for x in i["explanations"]]
        claim_text += [i["stem"], i["cue"]] + prose + i["steps"]
    claim_text += [c for _r, c in [(0, p) for p in ctx.pages[:5]]]
    blob = "\n".join(claim_text + [card for _r, (_t, card) in C.RULES.items()])
    known = _register_dates()

    seen = {f"{int(m.group(1)):02d}.{int(m.group(2)):02d}.{m.group(3)}"
            for m in DATE_RE.finditer(blob)}
    unknown = sorted(seen - known)
    out.append(Finding(
        NAME, "high" if len(unknown) > 0 else "low",
        f"{len(unknown)} dates appear in the book that are in neither the source register "
        f"nor the Key dates table",
        "Instrument dates and cut-off dates are the only two kinds the book may print; "
        "anything else is a fact with no provenance.",
        count=len(unknown), fix="add to the register or remove the date", sample=unknown[:10]))

    # G.S.R. numbers cited but not registered
    gsr_seen = {m.group(1) for m in GSR_RE.finditer(blob)}
    gsr_known = {m.group(1) for name, ref, date in C.SOURCES
                 for m in GSR_RE.finditer(f"{name} {ref}")}
    missing = sorted(gsr_seen - gsr_known)
    out.append(Finding(
        NAME, "critical" if missing else "low",
        f"G.S.R. numbers cited: {len(gsr_seen)}; not in the register: {missing}",
        "An unregistered G.S.R. number is a citation a reader cannot check.",
        count=len(missing), fix="register it with its date", sample=missing))

    # chronology — measured on the rendered page, not on the constant
    src_page = next((p for p, t in enumerate(ctx.pages) if "Sources, with dates" in t
                     and "Instrument" in t), None)
    ordered, rows = [], []
    if src_page is not None:
        page = ctx.doc[src_page]
        w = page.rect.width
        hits = [x for x in page.get_text("words")
                if re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", x[4]) and x[0] > 0.70 * w]
        rows = [f"{x[4][6:10]}-{x[4][3:5]}-{x[4][0:2]}" for x in sorted(hits, key=lambda t: t[1])]
        ordered = rows
    out.append(Finding(
        NAME, "high" if ordered != sorted(ordered) else "low",
        f"sources page lists {len(rows)} dates; chronological order "
        f"{'holds' if ordered == sorted(ordered) else 'is broken'}",
        "A sources table that is not in date order is a reading hazard in a book whose "
        "whole argument is 'as amended'.",
        count=len(rows), fix="sort the table by date", sample=rows[:10]))

    # the law as on date must postdate every instrument
    as_on = C.BUILD["as_on"]
    future = []
    for n, _r, stamp in C.SOURCES:
        m = DATE_RE.search(stamp)
        if m and date(int(m.group(3)), int(m.group(2)), int(m.group(1))) > as_on:
            future.append((n, stamp))
    out.append(Finding(
        NAME, "critical" if future else "low",
        f"'law stated as on {as_on:%d.%m.%Y}' against {len(future)} later instruments",
        "The edition claims a cut-off; an instrument dated after it would make the claim false.",
        count=len(future), fix="advance the cut-off or remove the instrument", sample=[n for n, _ in future]))

    # each amended rule should say so on its card
    amended = {}
    for name, ref, stamp in C.SOURCES:
        for r in re.findall(r"Rule (\d+)", name):
            amended.setdefault(int(r), []).append(ref[:28])
    silent = [r for r in amended if r in C.RULES and not re.search(
        r"G\.S\.R\.|\b(19|20)\d{2}\b", C.RULES[r][1])]
    out.append(Finding(
        NAME, "medium" if silent else "low",
        f"{len(amended)} rules are amended by a registered instrument; "
        f"{len(silent)} cards do not mention any amendment",
        "If a rule was substituted, the card that summarises it should say so — that is "
        "the difference between a commentary and a printout.",
        count=len(silent), fix="add the amendment citation to those cards", sample=silent))
    return out
