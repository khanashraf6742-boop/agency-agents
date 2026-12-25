#!/usr/bin/env python3
"""Extract the item corpus from the CCS (Pension) Rules 2021 v9 "Gold Master" PDF.

The source file is a ReportLab-generated, text-only, A4-landscape PDF. Every
study item starts with a header line of the shape:

    CCS-R<rule>-<serial> (Rule <n> | <type> | <difficulty> | <form>) [tags]

and carries the blocks: stem -> options (a)-(d) -> "Answer:" -> rationale ->
"Cue:" -> "[Src: ...]".

This module turns the PDF into a stable JSON corpus so that every audit number
in the report can be recomputed from the shipped artefact rather than trusted.

Usage:
    python extract.py <source.pdf> <items.json>
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any

import pymupdf

HEADER_RE = re.compile(r"^CCS-R(\d+)-(\d+) \(([^)]*)\)", re.M)
OPTION_RE = re.compile(r"\(([a-d])\)")


def flat(text: str) -> str:
    """Collapse all whitespace so wrapped PDF lines read as single sentences."""
    return " ".join(text.split())


def page_items(pdf: pymupdf.Document) -> list[dict[str, Any]]:
    """Return every item with the page number it starts on."""
    # Concatenate with page markers so we can recover the page of each item.
    chunks: list[tuple[int, str]] = []
    for pno, page in enumerate(pdf, start=1):
        chunks.append((pno, page.get_text()))

    items: list[dict[str, Any]] = []
    for pno, text in chunks:
        starts = [m.start() for m in HEADER_RE.finditer(text)]
        for idx, start in enumerate(starts):
            end = starts[idx + 1] if idx + 1 < len(starts) else len(text)
            raw = text[start:end]
            items.append(parse_item(raw, pno))
    return items


def parse_item(raw: str, pno: int) -> dict[str, Any]:
    header, _, rest = raw.partition("\n")
    m = HEADER_RE.match(header)
    assert m, header
    rule, serial, meta = int(m.group(1)), int(m.group(2)), m.group(3)

    body, _, tail = rest.partition("Answer:")
    answer_part, _, after = tail.partition("\n")

    # after = "<option-by-option rationale> Cue: <cue text> [Src: <citation>]"
    rationale_part, cue_sep, cue_part = after.partition("Cue:")
    cue_text, src_sep, src_text = cue_part.partition("[Src:")
    if not cue_sep:  # defensive: no Cue block at all
        rationale_part, cue_text, src_text = after, "", ""

    key_match = re.match(r"\s*(\([a-d]\)(?:,\s*\([a-d]\))*)", answer_part)
    key = re.findall(r"\(([a-d])\)", key_match.group(1)) if key_match else []

    stem_and_options = flat(body)
    marks = [(mm.start(), mm.group(1)) for mm in OPTION_RE.finditer(stem_and_options)]
    options: dict[str, str] = {}
    for i, (pos, letter) in enumerate(marks):
        stop = marks[i + 1][0] if i + 1 < len(marks) else len(stem_and_options)
        options[letter] = stem_and_options[pos + 3 : stop].strip(" .")
    stem = stem_and_options[: marks[0][0]].strip() if marks else stem_and_options

    rationale = flat(rationale_part)

    return {
        "id": f"CCS-R{rule}-{serial:02d}",
        "page": pno,
        "rule": rule,
        "serial": serial,
        "header": header,
        "meta": [x.strip() for x in meta.split("|")],
        "form": "MSQ" if re.search(r"\bMSQ\b", header) else ("MCQ" if re.search(r"\bMCQ\b", header) else "?"),
        # Read difficulty/form from the whole header line: some headers wrap, so the
        # parenthesised meta group can be truncated even though the line is complete.
        "difficulty": next(
            (t for t in ("Easy", "Med", "Hard") if re.search(rf"\b{t}\b", header)), "?"
        ),
        "tags": re.findall(r"\[([^\]]+)\]", header),
        "stem": stem,
        "options": options,
        "key": key,
        "answer_line": flat(answer_part),
        "rationale": rationale,
        "cue": flat(cue_text),
        "cue_raw": cue_text.strip(),
        "source": flat(src_text),
    }


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src, dst = sys.argv[1], sys.argv[2]
    doc = pymupdf.open(src)
    items = page_items(doc)
    payload = {
        "source": src,
        "pages": doc.page_count,
        "page_size_pt": [round(doc[0].rect.width, 2), round(doc[0].rect.height, 2)],
        "items": items,
    }
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print(f"extracted {len(items)} items from {doc.page_count} pages -> {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
