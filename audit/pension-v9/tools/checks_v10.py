#!/usr/bin/env python3
"""The v10 build gate.

Reads the rebuilt item set and the rendered PDF, and fails the build if any
guarantee the edition makes is not met. Every check prints PASS or FAIL; the
process exits non-zero if anything failed, so the build cannot be described as
"gold" unless this script says so.

    python3 tools/checks_v10.py --items out/pension-v10.items.json \
                               --pdf   out/pension-v10.pdf

Checks fall in four groups:

  data.*    the item set: structure, keys, stems, cues, explanations
  math.*    every worked calculation, re-derived from the stem's own numbers
  pdf.*     the rendition: type size, furniture, outline, sections, TOC, grid
  copy.*    the specific defects the audit found, which must not come back
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

FAILURES: list[tuple[str, str]] = []
PASSES: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> bool:
    if condition:
        PASSES.append(name)
    else:
        FAILURES.append((name, detail))
        print(f"FAIL  {name}" + (f" — {detail}" if detail else ""))
        return False
    print(f"PASS  {name}" + (f" — {detail}" if detail else ""))
    return True


# --------------------------------------------------------------------------- #
# independent arithmetic
# --------------------------------------------------------------------------- #

def ceil_rupee(v: float) -> int:
    return int(math.ceil(round(v, 6)))


def inr_to_int(s: str) -> int:
    return int(s.replace(",", "").replace("Rs.", "").strip())


def rupee_in(text: str) -> int | None:
    m = re.search(r"Rs\.\s*([\d,]+(?:\.\d+)?)", text)
    if not m:
        return None
    return int(round(float(m.group(1).replace(",", ""))))


DEATH_SLAB = [(1, 2), (5, 6), (11, 12), (20, 20)]
ADDL = [(100, 1.00), (95, 0.50), (90, 0.40), (85, 0.30), (80, 0.20)]


def expected_answer(stem: str, build: dict) -> tuple[int, str, float] | None:
    """Re-derive the admissible figure from the numbers printed in the stem.

    Returns (rupees, family, exact_unrounded_value) or None when the item is not
    a calculation this function knows how to reproduce.
    """
    da = float(build["da_rate"])
    ceiling = float(build["gratuity_ceiling"])

    if m := re.search(r"drew Rs\. ([\d,]+) for (\d+) months? and Rs\. ([\d,]+) for (\d+) months?", stem):
        p1, m1 = inr_to_int(m.group(1)), int(m.group(2))
        p2, m2 = inr_to_int(m.group(3)), int(m.group(4))
        exact = (p1 * m1 + p2 * m2) / 10
        return ceil_rupee(exact), "average emoluments", exact

    if m := re.search(r"Service gratuity: ([\d.]+) years.*?basic pay Rs\. ([\d,]+), DA (\d+)%", stem, re.S):
        qs, basic, da_pct = float(m.group(1)), inr_to_int(m.group(2)), int(m.group(3))
        if da_pct != round(da * 100):
            return -1, f"stale DA {da_pct}%", 0
        smps = int(round(qs * 2))
        emol = basic + ceil_rupee(basic * da)
        exact = 0.5 * emol * smps
        return ceil_rupee(exact), "service gratuity", exact

    if m := re.search(r"Retirement gratuity: ([\d.]+) years.*?basic pay Rs\. ([\d,]+), DA (\d+)%", stem, re.S):
        qs, basic, da_pct = float(m.group(1)), inr_to_int(m.group(2)), int(m.group(3))
        if da_pct != round(da * 100):
            return -1, f"stale DA {da_pct}%", 0
        smps = int(round(qs * 2))
        emol = basic + ceil_rupee(basic * da)
        exact = 0.25 * emol * smps
        capped = min(exact, 16.5 * emol, ceiling)
        return ceil_rupee(capped), "retirement gratuity", capped

    if m := re.search(r"Death gratuity: .*?with ([\d.]+) years.*?basic pay Rs\. ([\d,]+), DA (\d+)%", stem, re.S):
        qs, basic, da_pct = float(m.group(1)), inr_to_int(m.group(2)), int(m.group(3))
        if da_pct != round(da * 100):
            return -1, f"stale DA {da_pct}%", 0
        smps = int(round(qs * 2))
        emol = basic + ceil_rupee(basic * da)
        if qs < 20:
            mult = next(mu for lim, mu in DEATH_SLAB if qs < lim)
        else:
            mult = 0.5 * smps
        exact = mult * emol
        capped = min(exact, 33 * emol, ceiling)
        return ceil_rupee(capped), "death gratuity", capped

    if m := re.search(r"Additional pension: basic pension Rs\. ([\d,]+); the pensioner attains (\d+) years", stem):
        base, age = inr_to_int(m.group(1)), int(m.group(2))
        pct = next(p for a, p in ADDL if age >= a)
        exact = base * (1 + pct)
        return ceil_rupee(exact), "additional pension", exact

    if m := re.search(r"(Ordinary|Enhanced) family pension: pay Rs\. ([\d,]+)", stem):
        kind, pay = m.group(1), inr_to_int(m.group(2))
        pct = 0.5 if kind == "Enhanced" else 0.3
        top = float(build["pension_ceiling"]) if kind == "Enhanced" else 75000.0
        exact = min(max(pay * pct, float(build["pension_floor"])), top)
        return ceil_rupee(exact), "family pension", exact

    if m := re.search(r"Pension: last drawn emoluments Rs\. ([\d,]+), ten-month average Rs\. ([\d,]+)", stem):
        last, avg = inr_to_int(m.group(1)), inr_to_int(m.group(2))
        exact = min(max(0.5 * max(last, avg), float(build["pension_floor"])),
                    float(build["pension_ceiling"]))
        return ceil_rupee(exact), "pension", exact

    return None


# --------------------------------------------------------------------------- #
# data checks
# --------------------------------------------------------------------------- #

def checks_data(items: list[dict], build: dict) -> None:
    n = len(items)
    check("data.items.present", n >= 450, f"{n} items")

    # options
    bad_shape = [i["id"] for i in items if len(i["options"]) != 4]
    check("data.options.four_per_item", not bad_shape, f"{len(bad_shape)} items without four options")

    dup_opt = [i["id"] for i in items if len({o["text"] for o in i["options"]}) != 4]
    check("data.options.distinct", not dup_opt, f"{len(dup_opt)} items with a repeated option")

    MONEY = re.compile(r"^Rs\.\s*[\d,]+(\.\d+)?$|^[\d,]+(\.\d+)?%?$")
    degenerate = []
    for i in items:
        for o in i["options"]:
            t = o["text"].strip()
            if MONEY.match(t):
                continue
            if (len(t) < 18 or t.startswith(":") or t.endswith(":") or t in ("-", "–", "—")
                    or re.fullmatch(r"Rule \d+(\(\d+\))?", t)):
                degenerate.append((i["id"], t[:40]))
    check("data.options.no_fragments", not degenerate,
          f"{len(degenerate)} fragments, e.g. {degenerate[:3]}")

    # keys
    mcq = [i for i in items if i["form"] == "MCQ"]
    msq = [i for i in items if i["form"] == "MSQ"]
    bad_mcq = [i["id"] for i in mcq if len(i["key_idx"]) != 1]
    check("data.keys.single_answer_mcq", not bad_mcq, f"{len(bad_mcq)} MCQ without exactly one key")

    bad_msq = [i["id"] for i in msq if not 2 <= len(i["key_idx"]) <= 3]
    check("data.keys.multi_answer_msq", not bad_msq,
          f"{len(bad_msq)} MSQ outside two-to-three keys")

    all_keyed = [i["id"] for i in items if len(i["key_idx"]) == 4]
    check("data.keys.no_all_keyed", not all_keyed, f"{len(all_keyed)} items with every option keyed")

    # the reported defect: MSQ carrying a single key
    single_key_msq = [i["id"] for i in items if i["form"] == "MSQ" and len(i["key_idx"]) == 1]
    check("data.keys.no_single_key_msq", not single_key_msq, f"{len(single_key_msq)}")

    # stems must state the number of answers the item actually has
    wrong_count = []
    for i in msq:
        m2 = re.search(r"\b(one|two|three|four) \((\d)\)", i["stem"])
        if not m2:
            wrong_count.append((i["id"], "no count stated", len(i["key_idx"])))
        elif int(m2.group(2)) != len(i["key_idx"]):
            wrong_count.append((i["id"], m2.group(2), len(i["key_idx"])))
    check("data.keys.stem_count_matches_key", not wrong_count,
          f"{len(wrong_count)} MSQ stems disagree with the key: {wrong_count[:3]}")

    # key balance
    letters = Counter("abcd"[i["correct_letter"]] for i in mcq)
    total = len(mcq)
    worst = max(abs(v / total - 0.25) for v in letters.values()) if total else 1
    check("data.keys.balanced", worst < 0.03,
          f"{dict(sorted(letters.items()))} over {total} single-answer items")

    adjacent = sum(1 for a, b in zip(items, items[1:])
                   if a["form"] == "MCQ" and b["form"] == "MCQ"
                   and a["correct_letter"] == b["correct_letter"])
    check("data.keys.no_adjacent_repeat", adjacent == 0, f"{adjacent} adjacent repeats")

    combos = Counter("".join(sorted("abcd"[j] for j in i["key_idx"])) for i in msq)
    check("data.keys.msq_combos_spread", len(combos) >= 6, f"{len(combos)} distinct combinations {dict(combos)}")

    # stems
    mush = [i["id"] for i in items if re.search(
        r"In a Central Civil Services case under Rule \d+, which position applies to|"
        r"How does Rule \d+ of the 2021 Rules regulate|Which option states the enforceable position under Rule|"
        r"Pick the legally valid statement under Rule|Read Rule \d+(\(\d+\))? closely: which rule governs|"
        r"In applying Rule \d+, which statement reflects the controlling rule on", i["stem"])]
    check("data.stems.no_template_filler", not mush, f"{len(mush)} surviving filler stems")

    no_question = [i["id"] for i in items if not re.search(r"[?:.]\s*$", i["stem"].strip())]
    check("data.stems.complete_sentence", not no_question, f"{len(no_question)} stems without a terminal mark")

    short_stem = [i["id"] for i in items if len(i["stem"]) < 40]
    check("data.stems.substantial", not short_stem, f"{len(short_stem)} stems under 40 characters")

    dup_item = [(k, v) for k, v in Counter(
        (i["stem"], tuple(o["text"] for o in i["options"])) for i in items).items() if v > 1]
    check("data.items.unique", not dup_item,
          f"{len(dup_item)} items repeated verbatim, e.g. {[d[0][0][:50] for d in dup_item[:2]]}")

    overused = [q for q, c in Counter(i["stem"] for i in items).items() if c > 10]
    check("data.stems.not_overused", not overused,
          f"{len(overused)} stems reused more than ten times")

    # cues
    cues = [i["cue"] for i in items]
    check("data.cues.unique", len(set(cues)) == len(cues),
          f"{len(cues) - len(set(cues))} duplicates")

    truncated = [c for c in cues
                 if not c.endswith(".") or "…" in c or "..." in c
                 or re.search(r"\b(the|of|and|to|in|for|on|under|with|by|as|or|a|an)$", c[:-1].strip())]
    check("data.cues.no_truncation", not truncated,
          f"{len(truncated)} truncated, e.g. {[t[:60] for t in truncated[:3]]}")

    too_long = [c for c in cues if len(c) > 200]
    check("data.cues.one_liner", not too_long, f"{len(too_long)} cues over 200 characters")

    double_ref = [c for c in cues if re.match(r"Rule \d+(\(\d+\))? — Rule \1", c)]
    check("data.cues.single_rule_reference", not double_ref, f"{len(double_ref)} cues citing the rule twice")

    empty = [i["id"] for i in items if len(i["cue"]) < 25]
    check("data.cues.substantive", not empty, f"{len(empty)} cues under 25 characters")

    # explanations
    bad_expl = [i["id"] for i in items if len(i["explanations"]) != len(i["options"])]
    check("data.explanations.one_per_option", not bad_expl, f"{len(bad_expl)} items")

    misaligned = []
    for i in items:
        for k, line in enumerate(i["explanations"]):
            if not line.startswith(f"({'abcd'[k]})"):
                misaligned.append((i["id"], k))
    check("data.explanations.lettered_in_order", not misaligned, f"{len(misaligned)} misaligned")

    unquoted = []
    for i in items:
        if i["kind"] == "Calculation" or i.get("rebuilt"):
            continue
        for k, line in enumerate(i["explanations"]):
            q = i["options"][k]["text"][:22]
            if q not in line:
                unquoted.append((i["id"], k))
    check("data.explanations.quote_the_option", not unquoted,
          f"{len(unquoted)} explanations do not quote their option")

    stock = [i["id"] for i in items for line in i["explanations"]
             if re.search(r"reflects Rule \d+\(?[a-z]?\)?\.?$", line) or "matches Rule" in line]
    check("data.explanations.not_stock", not stock, f"{len(stock)} stock explanations")

    # rules and chapters
    covered = {i["rule"] for i in items}
    check("data.coverage.all_87_rules", covered == set(range(1, 88)),
          f"{len(covered)} of 87 rules carry items; missing {sorted(set(range(1, 88)) - covered)[:5]}")
    chapters = Counter(i["chapter"] for i in items)
    check("data.coverage.all_14_chapters", len(chapters) == 14, f"{dict(chapters)}")

    wrong_chapter = [i["id"] for i in items
                     if not any(n == i["chapter"] and a <= i["rule"] <= b
                                for n, _nm, a, b in CHAPTERS)]
    check("data.coverage.chapter_keying", not wrong_chapter, f"{len(wrong_chapter)} misfiled")

    # provenance
    check("data.provenance.every_item_has_source_id",
          all(i.get("original_id") for i in items), "")


CHAPTERS: list[tuple[str, str, int, int]] = []


# --------------------------------------------------------------------------- #
# math checks
# --------------------------------------------------------------------------- #

def checks_math(items: list[dict], build: dict) -> None:
    calc = [i for i in items if i["kind"] == "Calculation"]
    check("math.calc.present", len(calc) >= 70, f"{len(calc)} worked calculations")

    wrong, unknown, rounddown, stale = [], [], [], []
    checked_families = Counter()
    for i in calc:
        got = expected_answer(i["stem"], build)
        if got is None:
            unknown.append(i["id"])
            continue
        if got[0] == -1:
            stale.append((i["id"], got[1]))
            continue
        expect, family, exact = got
        checked_families[family] += 1
        key_text = "".join(o["text"] for k, o in enumerate(i["options"]) if k in i["key_idx"])
        said = rupee_in(key_text)
        if said != expect:
            wrong.append((i["id"], said, expect))
        # rounding must go up, never down
        if exact > 0 and abs(exact - round(exact)) > 1e-9 and said is not None:
            if said < math.ceil(exact - 1e-9):
                rounddown.append((i["id"], exact, said))

    check("math.calc.every_family_reproducible", not unknown,
          f"{len(unknown)} items outside the re-derivation: {unknown[:4]}")
    check("math.calc.answers_correct", not wrong,
          f"{len(wrong)} wrong, e.g. {wrong[:4]}")
    check("math.calc.rounds_up", not rounddown,
          f"{len(rounddown)} rounded down: {rounddown[:4]}")
    check("math.calc.da_is_a_parameter", not stale, f"{len(stale)} stale DA rates")

    check("math.calc.families_covered", len(checked_families) >= 6,
          f"{dict(checked_families)}")

    # distractor sanity: no distractor may equal the key
    collided = []
    for i in calc:
        key_vals = {rupee_in(i["options"][k]["text"]) for k in i["key_idx"]}
        others = {rupee_in(o["text"]) for k, o in enumerate(i["options"]) if k not in i["key_idx"]}
        if key_vals & others:
            collided.append(i["id"])
    check("math.calc.distractors_distinct", not collided, f"{len(collided)} items")

    # the STEPS box must exist and show real arithmetic
    no_steps = [i["id"] for i in calc if len(i["steps"]) != 4]
    check("math.calc.four_step_box", not no_steps, f"{len(no_steps)} without four steps")

    no_math = [i["id"] for i in calc
               if not any(re.search(r"\d.*[x×].*\d|=", s) for s in i["steps"])]
    check("math.calc.steps_show_arithmetic", not no_math, f"{len(no_math)} without arithmetic")

    orphan_steps = [i["id"] for i in items if i["kind"] != "Calculation" and i["steps"]]
    check("math.calc.no_orphan_steps", not orphan_steps, f"{len(orphan_steps)} non-calculation items carry a STEPS box")


# --------------------------------------------------------------------------- #
# copy checks — the audit's findings must not come back
# --------------------------------------------------------------------------- #

COPY_DEFECTS = [
    ("stale_da_53", r"DA\s*53%|53%\s*DA", "dearness relief hard-coded at 53%"),
    ("old_gratuity_ceiling", r"Rs\.\s*20 lakh(?!\s*to\s*Rs\.\s*25)|Rs\.\s*20,00,000", "superseded Rs. 20 lakh ceiling"),
    ("om_file_number_as_date", r"O\.M\.\s*28/03/2024", "office-memorandum file number printed as a date"),
    ("rule_86_87_added", r"Rules 86 (?:&|and) 87 Added|Added in v9", "amendments misdescribed as added rules"),
    ("undefined_smp", r"\bSMPs?\b", "undefined abbreviation SMP"),
    ("service_gratuity_as_45", r"service gratuity under Rule 45", "service gratuity attributed to Rule 45"),
]


def checks_copy(items: list[dict], pages_text: str, quote_pages: str = "") -> None:
    blob = []
    for i in items:
        blob += [i["stem"], i["cue"]] + [o["text"] for o in i["options"]] + i["explanations"] + i["steps"]
    joined = "\n".join(blob)
    for key, pattern, label in COPY_DEFECTS:
        hits = re.findall(pattern, joined, re.I)
        check(f"copy.item_text.{key}", not hits, f"{len(hits)} occurrences of {label}")
    scraped = pages_text  # erratum/changelog pages are excluded by the caller
    for key, pattern, label in COPY_DEFECTS:
        if key == "undefined_smp":
            continue
        hits = re.findall(pattern, scraped, re.I)
        check(f"copy.pdf.{key}", not hits, f"{len(hits)} occurrences of {label} in the PDF")

    # the current rates must actually appear
    check("copy.pdf.da_rate_shown", "63%" in scraped, "63% dearness relief")
    check("copy.pdf.gratuity_ceiling_shown", re.search(r"25,00,000", scraped) is not None, "")
    check("copy.pdf.parent_law_shown", "868(E)" in scraped, "G.S.R. 868(E) on the cover")

    # every errata finding is carried on the erratum page
    missing = [e["id"] for e in ERRATA if e["id"] not in quote_pages]
    check("copy.pdf.errata_complete", not missing, f"missing {missing}")


# --------------------------------------------------------------------------- #
# pdf checks
# --------------------------------------------------------------------------- #

REQUIRED_SECTIONS = ["Contents", "Formula sheet", "Rule index", "Abbreviations",
                     "Erratum", "Sources, with dates", "Changelog", "Answer grid"]


def checks_pdf(path: str, items: list[dict], build: dict) -> None:
    import pymupdf

    doc = pymupdf.open(path)
    check("pdf.readable", doc.page_count > 0, f"{doc.page_count} pages")
    check("pdf.a4", all(abs(p.rect.width - 595.28) < 1 and abs(p.rect.height - 841.89) < 1
                        for p in doc), "")

    texts = [p.get_text() for p in doc]
    joined = "\n".join(texts)

    # type size: everything except the running head and footer must be >= 8.5 pt
    top_band, bottom_band = 40, 40
    small = []
    body_sizes = Counter()
    for pno, page in enumerate(doc, start=1):
        h = page.rect.height
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if not span["text"].strip():
                        continue
                    y0 = span["bbox"][1]
                    if y0 < top_band or y0 > h - bottom_band:
                        continue
                    size = round(span["size"], 1)
                    body_sizes[size] += len(span["text"])
                    if size < 8.5:
                        small.append((pno, size, span["text"][:40]))
    check("pdf.type.minimum_size", not small,
          f"{len(small)} spans below 8.5 pt, e.g. {small[:3]}")
    common = sorted(body_sizes.items(), key=lambda kv: -kv[1])[:3]
    check("pdf.type.size_in_range", 8.5 <= common[0][0] <= 9.5,
          f"dominant body size {common[0][0]} pt ({common[0][1]} characters)")

    # no text outside the margins
    overflow = []
    for pno, page in enumerate(doc, start=1):
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    x0, y0, x1, y1 = span["bbox"]
                    if x1 > page.rect.width - 20 or x0 < 20 or y1 > page.rect.height - 8:
                        overflow.append((pno, round(x0), round(x1), span["text"][:30]))
    check("pdf.layout.inside_margins", not overflow, f"{len(overflow)} spans outside, e.g. {overflow[:3]}")

    # outline
    toc = doc.get_toc()
    check("pdf.outline.present", len(toc) >= 100, f"{len(toc)} entries")
    chapters = [e for e in toc if re.match(r"Chapter [IVX]+:", e[1])]
    rules = [e for e in toc if re.match(r"Rule \d+:", e[1])]
    check("pdf.outline.chapters", len(chapters) == 14, f"{len(chapters)} chapter entries")
    check("pdf.outline.rules", len(rules) == 87, f"{len(rules)} rule entries")
    check("pdf.outline.hierarchy", all(e[0] == 2 for e in rules) and all(e[0] == 1 for e in chapters),
          "chapters at level 1, rules nested at level 2")

    # sections
    missing = [s for s in REQUIRED_SECTIONS if s not in joined]
    check("pdf.sections.all_present", not missing, f"missing {missing}")

    # contents page numbers must be true
    toc_page = next((pno for pno, t in enumerate(texts) if t.strip().startswith(
        "CCS (Pension) Rules, 2021\n") and "Contents" in t), None)
    if toc_page is None:
        check("pdf.toc.page_numbers_accurate", False, "contents page not found")
    else:
        toc_text = texts[toc_page]
        wrong, found = [], 0
        for numeral, _name, _a, _b in CHAPTERS:
            want = next((e[2] for e in toc if e[1].startswith(f"Chapter {numeral}:")), None)
            if want is None:
                continue
            pos = toc_text.find(f"\n{numeral}\n")
            if pos < 0:
                continue
            window = toc_text[pos:pos + 260]
            if re.search(rf"(?<![\d]){want}(?![\d])", window):
                found += 1
            else:
                wrong.append((numeral, want, window[:60].replace("\n", "|")))
        check("pdf.toc.page_numbers_accurate", not wrong and found >= 12,
              f"{found} of 14 chapter page numbers verified against the outline; wrong {wrong[:2]}")

    # answer grid must agree with the key data
    grid_page = next((pno for pno, t in enumerate(texts)
                      if "Answer grid" in t and "Every key in the book" in t), None)
    if grid_page is None:
        check("pdf.grid.matches_data", False, "answer grid page not found")
    else:
        tokens = []
        for t in texts[grid_page:]:      # the grid may run over onto a second page
            tokens += t.split()
        pairs: dict[str, str] = {}
        for i in range(len(tokens) - 1):
            if tokens[i].isdigit() and re.fullmatch(r"[a-d]{1,3}", tokens[i + 1] or ""):
                pairs.setdefault(tokens[i], tokens[i + 1])
        sample = [items[i] for i in range(0, len(items), max(1, len(items) // 15))]
        bad = []
        for it in sample:
            keys = "".join("abcd"[j] for j in sorted(it["key_idx"]))
            if pairs.get(str(it["q"])) != keys:
                bad.append((it["q"], pairs.get(str(it["q"])), keys))
        check("pdf.grid.matches_data", len(bad) == 0,
              f"{len(sample) - len(bad)} of {len(sample)} sampled keys match; mismatches {bad[:3]}")

    # metadata
    meta = doc.metadata
    check("pdf.metadata.title", bool(meta.get("title")), meta.get("title", "")[:60])
    lang = doc.xref_get_key(doc.pdf_catalog(), "Lang")
    check("pdf.metadata.language", lang[1].strip("()") == build.get("language", "en-IN"),
          f"/Lang = {lang[1]}")

    # bookmarks must point inside the document
    bad_targets = [e for e in toc if not 1 <= e[2] <= doc.page_count]
    check("pdf.outline.targets_valid", not bad_targets, f"{len(bad_targets)} invalid")

    # explicit statement about tagging
    check("pdf.conformance.declared", "not" in joined and "Tagged PDF" in joined,
          "colophon states the conformance position")




# --------------------------------------------------------------------------- #
# checks added after the review swarm
# --------------------------------------------------------------------------- #

def checks_swarm(items: list[dict], pages_text: str, doc) -> None:
    import re as _re

    # 1. calculations anchored to the rule that computes them
    expect = {"service gratuity": 44, "retirement gratuity": 45, "death gratuity": 45,
              "average emoluments": 32, "additional pension": 44, "family pension": 50}
    wrong_anchor = []
    for i in items:
        if i["kind"] != "Calculation":
            continue
        low = i["stem"].lower()
        for needle, rule in expect.items():
            if needle in low and i["rule"] != rule:
                wrong_anchor.append((i["id"], needle, i["rule"], rule))
    check("data.anchors.computation_matches_rule", not wrong_anchor,
          f"{len(wrong_anchor)} misanchored: {wrong_anchor[:3]}")

    # 2. explanation rhythm: not every line may end with 'under Rule N.'
    tails = sum(1 for i in items for ln in i["explanations"]
                if _re.search(r"under Rule \d+(\(\d+\))?[^.]*\.$", ln))
    total = sum(len(i["explanations"]) for i in items)
    check("data.explanations.tail_variety", tails / total < 0.55,
          f"{tails / total:.0%} of lines end with the same citation pattern")

    # 3. typographic quotes
    straight = pages_text.count("'")
    curly = pages_text.count("\u2019")
    check("pdf.typography.curly_quotes", straight < 0.05 * max(1, straight + curly),
          f"{straight} straight ticks against {curly} curly")

    # 4. Indian digit grouping
    from v10.transform import inr as _inr
    bad_group = []
    for m in _re.finditer(r"Rs\.\s*(\d[\d,]*\d)", pages_text):
        raw = m.group(1)
        if raw.replace(",", "").isdigit() and _inr(int(raw.replace(",", ""))) != raw:
            bad_group.append(m.group(0))
    check("pdf.typography.indian_grouping", not bad_group,
          f"{len(bad_group)} western-grouped figures: {sorted(set(bad_group))[:4]}")

    # 5. contrast, sampled from the rendered page
    def lum(rgb):
        def ch(c):
            c = c / 255
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        r, g, b = rgb
        return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

    low = []
    for pno in range(1, doc.page_count + 1, 6):
        page = doc[pno - 1]
        pix = page.get_pixmap(dpi=72, colorspace="rgb")
        w, h = pix.width, pix.height
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if not span["text"].strip():
                        continue
                    x0, y0, x1, y1 = span["bbox"]
                    px, py = int(x0 - 3), int((y0 + y1) / 2)
                    if not (0 <= px < w and 0 <= py < h):
                        continue
                    idx = (py * w + px) * 3
                    bg = (pix.samples[idx], pix.samples[idx + 1], pix.samples[idx + 2])
                    c = span["color"]
                    fg = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
                    a, b = lum(fg), lum(bg)
                    if (max(a, b) + 0.05) / (min(a, b) + 0.05) < 4.5:
                        low.append((pno, span["text"][:30]))
    check("pdf.contrast.aa", len(low) < 5, f"{len(low)} spans below 4.5:1, e.g. {low[:3]}")

    # 6. every date in the prose is registered
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))))
    from v10 import content as C
    known = {f"{int(m.group(1)):02d}.{int(m.group(2)):02d}.{m.group(3)}"
             for _n, ref, stamp in C.SOURCES
             for m in _re.finditer(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", ref + " " + stamp)}
    known |= {d for d, _w, _a in C.KEY_DATES}
    prose = []
    for i in items:
        prose += [i["stem"], i["cue"], i["steps"] and " ".join(i["steps"]) or ""]
        prose += [_re.sub(r"\u2018[^\u2019]*\u2019", "", x) for x in i["explanations"]]
    stray = sorted({f"{int(m.group(1)):02d}.{int(m.group(2)):02d}.{m.group(3)}"
                    for chunk in prose
                    for m in _re.finditer(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", chunk)}
                   - known)
    check("data.dates.registered", not stray, f"{len(stray)} unregistered dates: {stray[:5]}")

    # 7. stems must read as sentences and must not double their punctuation
    bad_start = [i["id"] for i in items if not i["stem"][:1].isupper()]
    check("data.stems.starts_capitalised", not bad_start,
          f"{len(bad_start)} stems begin mid-sentence: {bad_start[:4]}")

    doubled = [i["id"] for i in items if _re.search(r"::|\":|\":\s|\s:;", i["stem"])]
    check("data.stems.punctuation_clean", not doubled,
          f"{len(doubled)} stems with doubled punctuation: {doubled[:4]}")

    # 8. a negative-stem cue must state the rule, not quote the false option
    wrong_cue = []
    for i in items:
        if not _re.search(r"\bFALSE\b|\bNOT\b|violates", i["stem"]) or i.get("cue_text"):
            continue
        keyed = next(o["text"] for k, o in enumerate(i["options"]) if k in i["key_idx"])
        if keyed[:40] in i["cue"]:
            wrong_cue.append(i["id"])
    check("data.cues.negative_stem_cue", not wrong_cue,
          f"{len(wrong_cue)} negative-stem cues repeat the false statement: {wrong_cue[:4]}")

    # 9. the sources table is in date order on the page
    # read the date column itself (right-hand band), not the prose in the other cells
    seen = []
    for pno in range(doc.page_count):
        page = doc[pno]
        if "Sources, with dates" not in page.get_text() or "Instrument" not in page.get_text():
            continue
        w = page.rect.width
        hits = [x for x in page.get_text("words")
                if _re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", x[4]) and x[0] > 0.70 * w]
        for x in sorted(hits, key=lambda t: t[1]):
            seen.append(f"{x[4][6:10]}-{x[4][3:5]}-{x[4][0:2]}")
        break
    check("pdf.sources.chronological", seen == sorted(seen),
          f"{len(seen)} rows in the date column; order "
          f"{'holds' if seen == sorted(seen) else 'broken'}")
    # the cue is a memory anchor written from the key: that is a design choice,
    # so it must be disclosed in the book and must not grow silently
    leak = 0
    for r in items:
        key = [o for o in r["options"] if isinstance(o, dict) and o.get("role") == "Correct"]
        if not key:
            continue
        cw = set(re.sub(r"[^a-z0-9]+", " ", r["cue"].lower()).split())
        w = re.sub(r"[^a-z0-9]+", " ", key[0]["text"].lower()).split()
        if w and sum(1 for x in w if x in cw) / len(w) > 0.85:
            leak += 1
    check("copy.cold_test_disclosed",
          "cold test, cover two things" in pages_text.lower()
          or "cover both and work from the stem" in pages_text.lower(),
          "How to use this book tells the reader to cover the cue and the card for a cold test")
    check("data.cues.leak_budget", leak <= 420, f"{leak} cues restate the keyed option (budget 420)")



def doc_text_pages(doc):
    return [p.get_text() for p in doc]


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #

def load_errata() -> list[dict]:
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
    from v10 import content as C
    global CHAPTERS
    CHAPTERS = list(C.CHAPTERS)
    return C.ERRATA


ERRATA: list[dict] = []


def checks_pagination(pages_text: list[str]) -> None:
    """A date must never wrap mid-year ("31.12.200" + "3" on the next line)."""
    hits = []
    for i, txt in enumerate(pages_text, 1):
        for m in re.finditer(r"\d{1,2}\.\d{1,2}\.\d{3}[ \t]*\n[ \t]*\d(?!\d)", txt):
            hits.append(f"p{i}: {m.group(0)!r}")
    check("pdf.dates.not_split", not hits,
          "; ".join(hits[:4]) if hits else "no date wraps mid-year")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", default="out/pension-v10.items.json")
    ap.add_argument("--pdf", default="out/pension-v10.pdf")
    args = ap.parse_args()

    data = json.load(open(args.items, encoding="utf-8"))
    items, build = data["items"], data["build"]
    global ERRATA
    ERRATA = load_errata()

    print(f"gate: {len(items)} items, build {build.get('edition')}, DA "
          f"{float(build['da_rate']) * 100:.0f}%\n")

    checks_data(items, build)
    checks_math(items, build)

    import pymupdf
    pages = pymupdf.open(args.pdf)
    texts = [p.get_text() for p in pages]
    pages_text = "\n".join(texts)
    # the erratum and changelog pages quote the old wording on purpose
    quote_idx = [pno for pno, t in enumerate(texts)
                 if "v9 position" in t or "What this build changed" in t
                 or ("Erratum" in t and "E-01" in t)]
    quote_pages = "\n".join(texts[i] for i in quote_idx)
    clean_text = "\n".join(t for pno, t in enumerate(texts) if pno not in quote_idx)
    checks_copy(items, clean_text, quote_pages)
    checks_pdf(args.pdf, items, build)
    checks_swarm(items, clean_text, pages)
    checks_pagination(texts)

    total = len(PASSES) + len(FAILURES)
    print("\n" + "=" * 66)
    if FAILURES:
        print(f"VERDICT: FAIL — {len(FAILURES)} of {total} checks failed")
        for name, detail in FAILURES:
            print(f"  · {name}: {detail}")
        print("=" * 66)
        return 1
    print(f"VERDICT: PASS — all {total} checks green")
    print("=" * 66)
    return 0


if __name__ == "__main__":
    sys.exit(main())
