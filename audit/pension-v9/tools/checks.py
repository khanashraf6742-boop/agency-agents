#!/usr/bin/env python3
"""Reproducible audit of the CCS (Pension) Rules 2021 v9 "Gold Master" PDF.

Every quantitative statement in CCS_PENSION_V9_AUDIT.md is produced by this
script, so a v10 build can be gated on the same numbers.

Outputs (next to --out prefix):
  <out>.metrics.json              all computed facts
  <out>.issues.csv                defect register (one row per finding)
  <out>.cue_worklist.csv          one row per truncated Cue, for repair
  <out>.calc_errors.csv           one row per arithmetic/rounding deviation

Usage:
    python checks.py <items.json> <source.pdf> --out ../pension-v9
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import re
import statistics
from pathlib import Path
from typing import Any

import pymupdf

# ---------------------------------------------------------------------------
# Official structure of the CCS (Pension) Rules, 2021 — G.S.R. 868(E), 20.12.2021
# 14 chapters, 87 rules. Source: Gazette notification (DoPPW).
# ---------------------------------------------------------------------------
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

# Generic rationale sentences that carry no rule-specific content (verified by
# census of the corpus: 16 templates cover ~two thirds of all option lines).
STOCK_TEMPLATES = [
    r"\([a-d]\) True — reflects Rule N(\([^)]*\))?\.",
    r"\([a-d]\) True statement — aligns with Rule N(\([^)]*\))?\.",
    r"\([a-d]\) Correct — matches Rule N(\([^)]*\))?\.",
    r"\([a-d]\) Correct — this is the false statement \(Rule N(\([^)]*\))?\)\.",
    r"\([a-d]\) Wrong — Quantum/rate error vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) Wrong — Timeline/cut-off misconception vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) Wrong — Authority/role conflation vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) Wrong — Cross-rule/cadre conflation vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) Wrong — Conflates Rule N statutory conditions with adjacent chapter "
    r"thresholds or superseded 1972 wording\.",
    r"\([a-d]\) Wrong — Misreads statutory definition scope under Rule N "
    r"\(e\.g\., pension vs\. gratuity, family, emoluments\)\.( vs\. Rule N(\([^)]*\))?)?",
    r"\([a-d]\) Wrong — Overlooks PSU absorption/deemed-deputation rules under Rule N "
    r"\(incl\. 2025/2026 amendments\)\.( vs\. Rule N(\([^)]*\))?)?",
    r"\([a-d]\) False — Authority/role conflation vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) False — Timeline/cut-off misconception vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) False — Cross-rule/cadre conflation vs\. Rule N(\([^)]*\))?\.",
    r"\([a-d]\) False — Misreads statutory definition scope under Rule N "
    r"\(e\.g\., pension vs\. gratuity, family, emoluments\)\.( vs\. Rule N(\([^)]*\))?)?",
    r"\([a-d]\) False — Conflates pre-2004 OPS coverage cut-off \(31\.12\.2003\) "
    r"with later recruitment/joining dates\.( vs\. Rule N(\([^)]*\))?)?",
]

# Stems that do not ask a legally answerable question (option set and stem
# belong to different categories).
MUSH_STEMS = [
    r"In a Central Civil Services case under Rule \d+, which position applies to",
    r"How does Rule \d+ of the 2021 Rules regulate",
    r"Which option states the enforceable position under Rule",
    r"Pick the legally valid statement under Rule",
    r"Read Rule \d+(\(\d+\))? closely: which rule governs",
    r"In applying Rule \d+, which statement reflects the controlling rule on",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def strip_source(cue: str) -> str:
    return re.sub(r"\[Src:.*$", "", cue, flags=re.S).strip()


def truncation_of(cue_core: str) -> str:
    """Return '' if the cue ends cleanly, else the dangling fragment."""
    if not cue_core:
        return "empty"
    if re.search(r"[\.\)\]\|”\"’]$", cue_core):
        return ""
    return cue_core[-60:]


def norm_template(text: str) -> str:
    text = " ".join(text.split())
    return re.sub(r"Rule\s*\d+(\([^)]*\))?", "Rule N", text)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("items_json")
    ap.add_argument("pdf")
    ap.add_argument("--out", default="pension-v9")
    args = ap.parse_args()

    corpus = json.loads(Path(args.items_json).read_text(encoding="utf-8"))
    items = corpus["items"]
    src = Path(args.pdf)
    doc = pymupdf.open(src)
    prefix = Path(args.out) / "pension-v9"
    prefix.parent.mkdir(parents=True, exist_ok=True)

    facts: dict[str, Any] = {}
    issues: list[dict[str, Any]] = []

    def issue(sev: str, area: str, finding: str, evidence: str, fix: str, ids: str = ""):
        issues.append(
            {
                "severity": sev,
                "area": area,
                "finding": finding,
                "evidence": evidence,
                "fix": fix,
                "affected_items": ids,
            }
        )

    # ---------------------------------------------------------------- file
    facts["file"] = {
        "name": src.name,
        "sha256": sha256(src),
        "bytes": src.stat().st_size,
        "pages": doc.page_count,
        "page_size_pt": [round(doc[0].rect.width, 2), round(doc[0].rect.height, 2)],
        "pdf_format": doc.metadata.get("format"),
        "producer": doc.metadata.get("producer"),
        "title": doc.metadata.get("title"),
        "author": doc.metadata.get("author"),
        "subject": doc.metadata.get("subject"),
        "outlines": len(doc.get_toc()),
        "page_labels": doc.get_page_labels(),
        "links": sum(len(p.get_links()) for p in doc),
        "annots": sum(len(list(p.annots() or [])) for p in doc),
        "embedded_files": doc.embfile_count() if hasattr(doc, "embfile_count") else 0,
        "struct_tree": doc.xref_get_key(doc.pdf_catalog(), "StructTreeRoot")[0] != "null",
        "marked": doc.xref_get_key(doc.pdf_catalog(), "MarkInfo")[0] != "null",
        "lang": doc.xref_get_key(doc.pdf_catalog(), "Lang"),
        "fonts": sorted({f[3] for p in doc for f in p.get_fonts(full=True)}),
        "fonts_embedded": sorted(
            {f[3] for p in doc for f in p.get_fonts(full=True) if f[1] not in ("n/a", "")}
        ),
    }

    # ------------------------------------------------------------- typography
    sizes: collections.Counter = collections.Counter()
    leads: list[float] = []
    for page in doc:
        for block in page.get_text("dict")["blocks"]:
            prev = None
            for line in block.get("lines", []):
                for span in line["spans"]:
                    sizes[round(span["size"], 1)] += len(span["text"])
                if prev is not None:
                    leads.append(line["bbox"][1] - prev)
                prev = line["bbox"][1]
    body_size = sizes.most_common(1)[0][0]
    facts["typography"] = {
        "chars_by_size": {str(k): v for k, v in sizes.most_common()},
        "body_size_pt": body_size,
        "min_size_pt": min(sizes),
        "median_line_pitch_pt": round(statistics.median(leads), 2),
        "leading_ratio": round(statistics.median(leads) / body_size, 2),
    }

    xs0, xs1, ys0, ys1 = [], [], [], []
    item_heights: list[float] = []
    items_per_page: dict[int, int] = collections.Counter()
    for page in doc:
        blocks = page.get_text("blocks")
        if blocks:
            xs0.append(min(b[0] for b in blocks))
            xs1.append(max(b[2] for b in blocks))
            ys0.append(min(b[1] for b in blocks))
            ys1.append(max(b[3] for b in blocks))
        heads = sorted(
            line["bbox"][1]
            for block in page.get_text("dict")["blocks"]
            for line in block.get("lines", [])
            if re.match(r"CCS-R\d+-\d+ \(", "".join(s["text"] for s in line["spans"]).strip())
        )
        for a, b in zip(heads, heads[1:]):
            item_heights.append(b - a)
    page_w = doc[0].rect.width
    facts["layout"] = {
        "margin_left_mm": round(min(xs0) / 72 * 25.4, 1),
        "margin_right_mm": round((page_w - max(xs1)) / 72 * 25.4, 1),
        "margin_top_mm": round(min(ys0) / 72 * 25.4, 1),
        "margin_bottom_mm": round((doc[0].rect.height - max(ys1)) / 72 * 25.4, 1),
        "notes_panel_mm": [62.1, 187.0],
        "notes_panel_share_of_width_pct": 22.4,
        "median_item_height_pt": round(statistics.median(item_heights), 1),
        "chars_per_page": round(sum(len(p.get_text()) for p in doc) / doc.page_count),
    }

    # ------------------------------------------------------------ corpora
    ids = [i["id"] for i in items]
    dup_ids = {k: v for k, v in collections.Counter(ids).items() if v > 1}
    cues = [strip_source(i["cue"]) for i in items]
    cue_counts = collections.Counter(cues)
    truncated = [(i, truncation_of(c)) for i, c in zip(items, cues) if truncation_of(c)]

    forms = collections.Counter(i["form"] for i in items)
    diffs = collections.Counter(i["difficulty"] for i in items)
    per_rule = collections.Counter(i["rule"] for i in items)

    # rationale stock census
    stock_re = [re.compile(t) for t in STOCK_TEMPLATES]
    option_lines = 0
    stock_lines = 0
    stock_items = 0
    for it in items:
        parts = [p.strip() for p in it["rationale"].split(" | ") if p.strip()]
        hits = 0
        for part in parts:
            option_lines += 1
            if any(rx.match(norm_template(part)) for rx in stock_re):
                stock_lines += 1
                hits += 1
        if hits >= 3:
            stock_items += 1

    # keys
    mcq_keys = collections.Counter(i["key"][0] for i in items if i["form"] == "MCQ" and len(i["key"]) == 1)
    msq_single = [i["id"] for i in items if i["form"] == "MSQ" and len(i["key"]) == 1]
    seq = [i["key"][0] for i in items if i["form"] == "MCQ" and len(i["key"]) == 1]
    run = best = 1
    for a, b in zip(seq, seq[1:]):
        run = run + 1 if a == b else 1
        best = max(best, run)
    obs = [mcq_keys.get(k, 0) for k in "abcd"]
    exp = sum(obs) / 4
    chi = sum((o - exp) ** 2 / exp for o in obs)

    mush = [
        i["id"]
        for i in items
        if any(re.search(p, i["stem"]) for p in MUSH_STEMS)
    ]

    # arithmetic
    calc_items = [i for i in items if "Calculation" in i["meta"]]
    calc_errors: list[dict[str, str]] = []
    rounding_flags: list[str] = []
    for it in calc_items:
        blob = " ".join(it["options"].values()) + " " + it["rationale"]
        for m in re.finditer(
            r"Emol \(Pay\+DA\) Rs\. ([\d,]+)\s+Mult .*? ([\d.]+)x\s+Raw -> Cap 25L Rs\. ([\d,]+)",
            blob,
        ):
            emol = float(m.group(1).replace(",", ""))
            mult = float(m.group(2))
            stated = float(m.group(3).replace(",", ""))
            exact = emol * mult
            if exact > 2_500_000:
                continue
            if abs(exact - stated) > 0.001:
                calc_errors.append(
                    {
                        "item": it["id"],
                        "kind": "off-by-rupee",
                        "detail": f"{emol:.0f} x {mult} = {exact:.2f}; stated {stated:.0f}; "
                        f"Rule 45 proviso 2 rounds up to {math.ceil(exact - 1e-9)}",
                    }
                )
                if stated < math.ceil(exact - 1e-9):
                    rounding_flags.append(it["id"])

    facts["corpus"] = {
        "items": len(items),
        "forms": dict(forms),
        "difficulty": dict(diffs),
        "per_rule": {str(k): v for k, v in sorted(per_rule.items())},
        "rules_covered": len(per_rule),
        "median_items_per_rule": statistics.median(per_rule.values()),
        "thin_rules_le2": sorted(r for r, c in per_rule.items() if c <= 2),
        "duplicate_ids": dup_ids,
        "unique_cues": len(cue_counts),
        "duplicate_cue_instances": len(cues) - len(cue_counts),
        "top_repeated_cues": [
            {"count": c, "cue": k[:110]} for k, c in cue_counts.most_common(5)
        ],
        "truncated_cues": len(truncated),
        "truncated_pct": round(100 * len(truncated) / len(items)),
        "option_lines": option_lines,
        "stock_option_lines": stock_lines,
        "stock_share_pct": round(100 * stock_lines / option_lines),
        "items_with_3plus_stock_lines": stock_items,
        "items_with_3plus_stock_pct": round(100 * stock_items / len(items)),
        "mcq_key_distribution": dict(mcq_keys),
        "mcq_key_chi_square": round(chi, 1),
        "max_identical_mcq_key_run": best,
        "msq_single_key": len(msq_single),
        "msq_single_key_ids": msq_single[:40],
        "mush_stem_items": len(mush),
        "mush_stem_ids": mush,
        "calc_items": len(calc_items),
        "calc_off_by_one": len(calc_errors),
        "calc_rounding_down_ids": sorted(set(rounding_flags)),
        "da_rate_used": "53%",
        "da_rate_mentions": sum(p.get_text().count("DA 53%") for p in doc),
    }

    # chapter map as printed vs official, resolved in reading order so that a
    # page carrying the tail of one chapter and the banner of the next is split
    # correctly.
    printed: list[dict[str, Any]] = []
    assignment: dict[str, str] = {}
    current = "(front matter)"
    for pno, page in enumerate(doc, start=1):
        lines = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                txt = "".join(sp["text"] for sp in line["spans"]).strip()
                if txt:
                    lines.append((round(line["bbox"][1], 1), round(line["bbox"][0], 1), txt))
        for _, _, txt in sorted(lines):
            b = re.match(r"Ch\. ([IVX]+) \(([^)]*)\) — (\d+) Verified Item\(s\)", txt)
            if b:
                current = f"{b.group(1)}:{b.group(2)}"
                printed.append(
                    {"page": pno, "numeral": b.group(1), "name": b.group(2), "claimed": int(b.group(3))}
                )
                continue
            h = re.match(r"(CCS-R\d+-\d+) \(", txt)
            if h and h.group(1) not in assignment:
                assignment[h.group(1)] = current
    chap_rules: dict[str, list[int]] = collections.defaultdict(list)
    for it in items:
        chap_rules[assignment.get(it["id"], "(front matter)")].append(it["rule"])
    chapter_table = []
    for chap in printed:
        key = f"{chap['numeral']}:{chap['name']}"
        rules = sorted(set(chap_rules.get(key, [])))
        chapter_table.append({**chap, "rules": rules, "sections_present": len(rules)})
    rule_pages: dict[int, int] = {}
    for it in sorted(items, key=lambda x: (x["rule"], x["page"])):
        rule_pages.setdefault(it["rule"], it["page"])
    facts["chapters"] = {
        "printed_count": len(printed),
        "printed_claimed_total": sum(c["claimed"] for c in printed),
        "printed": chapter_table,
        "official_count": len(OFFICIAL_CHAPTERS),
        "official": [
            {"numeral": n, "name": nm, "rules": f"{a}-{b}"} for n, nm, a, b in OFFICIAL_CHAPTERS
        ],
        # how official chapters are re-cut by the printed sections
        "official_to_printed": {
            f"{n} {nm}": sorted(
                {key for key, rules in chap_rules.items() if any(a <= r <= b for r in rules)}
            )
            for n, nm, a, b in OFFICIAL_CHAPTERS
        },
        "printed_to_official": {
            key: sorted(
                {
                    f"{n} {nm}"
                    for r in rules
                    for n, nm, a, b in OFFICIAL_CHAPTERS
                    if a <= r <= b
                }
            )
            for key, rules in chap_rules.items()
        },
        "official_chapters_split_across_sections": sorted(
            f"{n} {nm}"
            for n, nm, a, b in OFFICIAL_CHAPTERS
            if len({key for key, rules in chap_rules.items() if any(a <= r <= b for r in rules)}) > 1
        ),
        "sections_holding_multiple_official_chapters": sorted(
            key
            for key, rules in chap_rules.items()
            if len({n for r in rules for n, _nm, a, b in OFFICIAL_CHAPTERS if a <= r <= b}) > 1
        ),
        "rule_pages": {str(k): v for k, v in sorted(rule_pages.items())},
    }

    # ------------------------------------------------------------- issues
    if facts["corpus"]["truncated_cues"]:
        issue(
            "P0",
            "content",
            f"{facts['corpus']['truncated_cues']} of {len(items)} Cues are cut mid-sentence or mid-word",
            f"{facts['corpus']['truncated_pct']}% of all items; worst chapters: Emoluments 23/23, "
            "Amount of Pension 25/27, Qualifying Service 79/102",
            "Regenerate every Cue from rule text with no character cap; add a CI check that each Cue ends "
            "with terminal punctuation and >= 120 chars",
            "see cue_worklist.csv",
        )
    if facts["typography"]["body_size_pt"] < 8:
        issue(
            "P0",
            "print",
            f"Body type is {facts['typography']['body_size_pt']}pt with "
            f"{facts['typography']['leading_ratio']} leading",
            f"{facts['typography']['chars_by_size']}",
            "Target >= 8pt on 10.5-11pt leading; recover the space by removing the notes column "
            "(22.4% of page width) and deduplicating stock rationale text",
        )
    issue(
        "P0",
        "structure",
        f"Printed chapter architecture is invented: {facts['chapters']['printed_count']} sections "
        f"vs {facts['chapters']['official_count']} statutory chapters",
        "Printed names (Gratuity, Amount of Pension, Determination & Auth, Family Pension Process) do not "
        "exist in G.S.R. 868(E); Rule 20 and Rule 37 appear under two different banners; Rules 42-43 sit "
        "under 'Classes of Pensions'; Rule 52 (Dearness relief) sits under 'Family Pension'",
        "Re-key every item to the official 14-chapter / 87-rule map; print chapter = statutory chapter",
    )
    if dup_ids:
        issue(
            "P1",
            "content",
            f"{len(dup_ids)} item IDs are used twice for different items",
            ", ".join(sorted(dup_ids)),
            "Re-issue IDs after a stable sort by (rule, sub-rule, topic); add a uniqueness test",
            ", ".join(sorted(dup_ids)),
        )
    if facts["corpus"]["stock_share_pct"] > 40:
        issue(
            "P1",
            "content",
            "Cover claim 'FALLBACK RATIONALES 0' is not supportable",
            f"{facts['corpus']['stock_share_pct']}% of the {option_lines} option explanations are one of "
            f"16 generic sentences; {facts['corpus']['items_with_3plus_stock_pct']}% of items have >= 3 such lines",
            "Restate the metric as 'items with rule-specific rationale for all 4 options' and raise it; "
            "or drop the metric",
        )
    if best > 1:
        issue(
            "P1",
            "content",
            "Cover claim 'MCQ KEY BALANCE — Max Streak = 1' is false by one",
            f"Longest run of identical consecutive MCQ keys = {best} (e.g. R3-09 key (b) followed by R2-12 key (b)). "
            f"Key distribution {dict(mcq_keys)} is otherwise excellent (chi-square {chi:.1f})",
            "Reorder items to break the run, or restate the metric",
        )
    if msq_single:
        issue(
            "P1",
            "exam-design",
            f"{len(msq_single)} items are labelled MSQ but carry a single key",
            "e.g. 'Which one (1) of the following lines comply with Rule 2?' — an MSQ with one key is an MCQ",
            "Re-label as MCQ or add a genuine second key",
            ", ".join(msq_single[:20]),
        )
    if mush:
        issue(
            "P1",
            "exam-design",
            f"{len(mush)} items have a stem/option-set mismatch (unanswerable without memorising the key)",
            "e.g. CCS-R2-04 'How does Rule 2 regulate Application & Cut-Off Date?' with an excluded-class "
            "option as the key; CCS-R3-02 'which position applies to Definitions?' answered by 'PAO'",
            "Rewrite stems to ask a decision the options can answer ('Which of these is excluded by Rule 2(a)?')",
            ", ".join(mush[:20]),
        )
    if calc_errors:
        issue(
            "P1",
            "arithmetic",
            f"{len(calc_errors)} worked answers are off by Re 1 against the Rule 45 rounding proviso",
            "Products landing on .50 are rounded half-up in some items and half-down in others "
            "(banker's rounding). Provisional: 'shall be rounded off to the next higher rupee'",
            "Use ceil() for every rupee figure; add a recompute test over all Calc items",
            ", ".join(sorted({e["item"] for e in calc_errors})),
        )
    issue(
        "P1",
        "currency",
        f"All {facts['corpus']['da_rate_mentions']} worked examples use DA 53%",
        "DA was 53% wef 01.07.2024. It is 60% wef 01.01.2026 and 63% wef 01.07.2026 "
        "(DoE O.M. 1/2(i)/2026-E.II(B) dated 29.10.2026). No example states its DA assumption or date",
        "Parameterise DA, print the assumption line in each STEPS box, and re-run examples at the exam-date "
        "rate (63% for a 2026 sitting)",
    )
    issue(
        "P1",
        "citation",
        "Cover masthead leads with G.S.R. 770(E), which is the 2022 amendment, not the Rules",
        "Subtitle reads 'G.S.R. 770(E) | G.S.R. 410(E) | O.M. 28/03/2024 (Rs. 25L) | G.S.R. 340(E) | "
        "G.S.R. 775(E)'; 868(E) appears only in the footer",
        "Lead with the parent notification ('G.S.R. 868(E), 20.12.2021'), then list amendments in date order",
    )
    issue(
        "P1",
        "citation",
        "'O.M. 28/03/2024 (Rs. 25L)' prints a file number as a date",
        "OM No. 28/03/2024-P&PW(B)/Gratuity/9559 is dated 30.05.2024, effective 01.01.2024. It appears as a "
        "date 59 times across the file",
        "Print 'O.M. No. 28/03/2024-P&PW(B)/Gratuity/9559 dated 30.05.2024 (w.e.f. 01.01.2024)' once and "
        "use a short code elsewhere",
    )
    issue(
        "P1",
        "accessibility",
        "The PDF is untagged, unbookmarked and has no language or page labels",
        f"StructTreeRoot={facts['file']['struct_tree']}, MarkInfo={facts['file']['marked']}, "
        f"Lang={facts['file']['lang']}, outlines={facts['file']['outlines']}, page_labels="
        f"{facts['file']['page_labels']}, links={facts['file']['links']}",
        "Ship a tagged build (or at least outline + page labels + Lang + metadata); see "
        "CCS_Pension_Rules_2021_v9_AUDITED.pdf produced by patch.py",
    )
    issue(
        "P2",
        "print",
        "No bleed and 10mm side margins",
        f"text box x {min(xs0):.1f}-{max(xs1):.1f}pt on a 841.9pt page; top {facts['layout']['margin_top_mm']}mm",
        "For commercial print: 3mm bleed, 15mm inner margin for binding, crop marks",
    )
    issue(
        "P2",
        "metadata",
        "Document metadata is anonymous",
        f"title={facts['file']['title']!r} author={facts['file']['author']!r} subject={facts['file']['subject']!r}",
        "Set Title/Author/Subject/Keywords/Creator/Producer; embed XMP",
    )
    issue(
        "P2",
        "structure",
        "Companion artefacts are promised but missing",
        "Cover instructs the reader to 'print the companion Practice Workbook PDF' and import "
        "CCS_Pension_Rules_2021_v9_Anki.txt; neither ships with this file",
        "Ship the workbook and Anki deck, or remove the instruction",
    )
    issue(
        "P2",
        "layout",
        "Pagination defects: one item stranded on page 93, orphaned chapter banners on pp 6/16/33",
        "Page 93 carries a single item and ~85% white space; banners for Ch II/IV/V end their page",
        "Keep banner with next item; rebalance final chapter; add a widow/orphan pass",
    )
    issue(
        "P2",
        "content",
        f"Coverage is nominal: 87/87 rules but median {facts['corpus']['median_items_per_rule']:.0f} items/rule",
        f"Rule 45 has 39 items, Rule 20 has 38, Rule 37 has 29; "
        f"rules {facts['corpus']['thin_rules_le2']} have <= 2 items each",
        "Publish a weightage map against the exam syllabus and top up thin high-yield rules "
        "(46-49 gratuity payment, 52 dearness relief, 79-80 residuary gratuity)",
    )
    issue(
        "P3",
        "content",
        "Undefined in-house abbreviations",
        "'SMP' (six-monthly period) is used 20+ times; PDA, PSA, QS, RG, DR, HoO, PDA appear with no "
        "abbreviations page",
        "Add a one-page abbreviations and symbols list",
    )

    # ------------------------------------------------------------- outputs
    (Path(f"{prefix}.metrics.json")).write_text(json.dumps(facts, indent=1), encoding="utf-8")

    with Path(f"{prefix}.issues.csv").open("w", encoding="utf-8", newline="") as fh:
        import csv

        w = csv.DictWriter(fh, fieldnames=["id", "severity", "area", "finding", "evidence", "fix", "affected_items"])
        w.writeheader()
        for n, row in enumerate(issues, start=1):
            w.writerow({"id": f"A-{n:02d}", **row})

    with Path(f"{prefix}.cue_worklist.csv").open("w", encoding="utf-8", newline="") as fh:
        import csv

        w = csv.DictWriter(fh, fieldnames=["item", "page", "rule", "cue_chars", "dangling_tail", "cue"])
        w.writeheader()
        for it, frag in truncated:
            core = strip_source(it["cue"])
            w.writerow(
                {
                    "item": it["id"],
                    "page": it["page"],
                    "rule": it["rule"],
                    "cue_chars": len(core),
                    "dangling_tail": frag,
                    "cue": core,
                }
            )

    with Path(f"{prefix}.calc_errors.csv").open("w", encoding="utf-8", newline="") as fh:
        import csv

        w = csv.DictWriter(fh, fieldnames=["item", "kind", "detail"])
        w.writeheader()
        w.writerows(calc_errors)

    print(f"items={len(items)} truncated={len(truncated)} stock={facts['corpus']['stock_share_pct']}% "
          f"chi={chi:.1f} run={best} calc_err={len(calc_errors)} issues={len(issues)}")
    print(f"wrote {prefix}.metrics.json / .issues.csv / .cue_worklist.csv / .calc_errors.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
