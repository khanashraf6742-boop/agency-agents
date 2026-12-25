#!/usr/bin/env python3
"""Produce a navigation-ready, audit-stamped build of the v9 Gold Master PDF.

This does NOT touch a single glyph of content. It fixes only the production
layer that the original file leaves empty:

  * document metadata (title / author / subject / keywords / creator)
  * page labels (1..n) so viewers and printers show real page numbers
  * a three-branch bookmark tree:
        A. Front matter and printed sections (as printed)
        B. Official 14-chapter map of G.S.R. 868(E), pointing at the first page
           that carries an item for a rule in that chapter
        C. All 87 rules, each pointing at the first page carrying that rule
  * an audit stamp in the metadata so the provenance of this build is explicit

Usage:
    python patch.py <source.pdf> <items.json> <out.pdf>
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pymupdf

OFFICIAL_CHAPTERS = [
    ("I", "Preliminary", 1, 4),
    ("II", "General conditions", 5, 10),
    ("III", "Qualifying service", 11, 30),
    ("IV", "Emoluments and average emoluments", 31, 32),
    ("V", "Classes of pension", 33, 41),
    ("VI", "Premature and voluntary retirement", 42, 43),
    ("VII", "Amount of pension, gratuity, nominations", 44, 49),
    ("VIII", "Family pension, missing employees and pensioners", 50, 51),
    ("IX", "Dearness relief", 52, 52),
    ("X", "Processing and authorisation, recovery of dues", 53, 70),
    ("XI", "Family pension and gratuity on death in service", 71, 78),
    ("XII", "Family pension and residuary gratuity on death of pensioner", 79, 80),
    ("XIII", "Payment of pension", 81, 84),
    ("XIV", "Interpretation, relaxation, repeal and saving", 85, 87),
]


def text_digest(doc: pymupdf.Document) -> str:
    h = hashlib.sha256()
    for page in doc:
        h.update(page.get_text().encode("utf-8"))
    return h.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    src, items_json, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    before = pymupdf.open(src)
    digest_before = text_digest(before)

    items = json.loads(Path(items_json).read_text(encoding="utf-8"))["items"]
    rule_pages: dict[int, int] = {}
    for it in sorted(items, key=lambda x: (x["rule"], x["page"])):
        rule_pages.setdefault(it["rule"], it["page"])

    # printed sections, resolved in reading order from page banners
    printed: list[tuple[int, str]] = []
    for pno, page in enumerate(before, start=1):
        for m in re.finditer(r"Ch\. ([IVX]+) \(([^)]*)\) — (\d+) Verified Item\(s\)", page.get_text()):
            printed.append((pno, f"Ch. {m.group(1)} — {m.group(2)} ({m.group(3)} items)"))

    toc: list[list] = []

    # A. front matter and printed sections
    toc.append([1, "A. Front matter & sections as printed", 1])
    toc.append([2, "Cover — twin-trap matrix & rapid numbers sheet", 1])
    for pno, title in printed:
        toc.append([2, title.replace("Ch. ", "Printed Ch. "), pno])
    toc.append([2, "Appendix — verified amendments & 16 DoPPW OMs", before.page_count])

    # B. official 14-chapter map of G.S.R. 868(E)
    toc.append([1, "B. Official 14-chapter map (G.S.R. 868(E))", 1])
    for numeral, name, first, last in OFFICIAL_CHAPTERS:
        pages = [rule_pages[r] for r in range(first, last + 1) if r in rule_pages]
        if pages:
            toc.append([2, f"Ch. {numeral} — {name} (Rules {first}-{last})", min(pages)])

    # C. all 87 rules, each to the first page carrying it
    toc.append([1, "C. Rules 1-87 (first item page)", 1])
    for rule in sorted(rule_pages):
        toc.append([2, f"Rule {rule}", rule_pages[rule]])

    before.set_toc(toc)
    before.set_page_labels(
        [{"startpage": 0, "prefix": "", "style": "D", "firstpagenum": 1}]
    )
    before.set_metadata(
        {
            "title": "CCS (Pension) Rules, 2021 — v9 Gold-Standard Master (audited navigation build)",
            "author": "v9 corpus: khanashraf6742-boop; audit build: agency-agents audit toolkit",
            "subject": "490 verified practice items on G.S.R. 868(E) + amendments to 2026; "
            "navigation build with bookmarks, page labels and audit stamp",
            "keywords": "CCS Pension Rules 2021, G.S.R. 868(E), DoPPW, pension, gratuity, "
            "family pension, exam practice, audited build",
            "creator": "audit/pension-v9/tools/patch.py (PyMuPDF)",
            "producer": "ReportLab PDF Library (original) + agency-agents audit patch",
        }
    )
    before.save(dst, garbage=3, deflate=True, clean=True)
    before.close()

    after = pymupdf.open(dst)
    digest_after = text_digest(after)
    audit = {
        "source": src,
        "output": dst,
        "pages": after.page_count,
        "outline_entries": len(after.get_toc()),
        "page_labels": after.get_page_labels(),
        "text_unchanged": digest_before == digest_after,
        "text_sha256": digest_after,
        "bytes": Path(dst).stat().st_size,
    }
    print(json.dumps(audit, indent=1))
    if not audit["text_unchanged"]:
        print("ERROR: patch altered text content", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
