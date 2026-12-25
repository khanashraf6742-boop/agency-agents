#!/usr/bin/env python3
"""Turn the v9 corpus into v10 item records.

Pipeline, in order:

1. de-duplicate item IDs, and re-anchor items filed under the wrong rule
   (average emoluments belong to Rule 32, not 31; family pension to Rule 50,
   not 20);
2. regenerate all 75 Calculation items from parsed parameters: DA comes from
   the build, every rupee figure is rounded UP, the four STEPS lines show the
   real arithmetic, and the distractors are distinct by construction;
3. rewrite the 61 stems whose options answered a different question, and fix
   MSQ stems whose stated count disagrees with the key;
4. relabel the 36 single-key "MSQ" items as MCQ;
5. rebuild the Cue of every item from its own key proposition (no truncation,
   no duplication) — the rule summary lives once, on the rule card;
6. expand every option explanation so it quotes the option and names its trap
   class;
7. re-balance the answer key (balanced counts, no adjacent repeats for MCQ;
   rotating combinations for MSQ) by permuting options, then re-letter the
   explanations to match.

Nothing here invents statutory text: generated stems, steps and explanations
reuse the item's own numbers, options and rule anchors.
"""

from __future__ import annotations

import itertools
import math
import random
import re
from collections import Counter

from . import content as C

LETTERS = "abcd"
ADDL_BANDS = [(100, 1.00), (95, 0.50), (90, 0.40), (85, 0.30), (80, 0.20)]


# --------------------------------------------------------------------------- #
# small helpers
# --------------------------------------------------------------------------- #

def inr(value: float | int) -> str:
    """Indian digit grouping: 1234567 -> 12,34,567."""
    n = int(round(value))
    s = str(abs(n))
    sign = "-" if n < 0 else ""
    if len(s) <= 3:
        return sign + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return sign + ",".join(parts) + "," + tail


def rs(value: float | int) -> str:
    """Rupees, with paise only when the amount is not a whole rupee."""
    v = round(float(value), 2)
    if abs(v - round(v)) < 0.005:
        return f"Rs. {inr(v)}"
    return f"Rs. {inr(int(v))}.{int(round((abs(v) - int(abs(v))) * 100)):02d}"


def ceil_rupee(value: float) -> int:
    """Rule 44(9) and the second proviso to Rule 45(1): round UP to the rupee."""
    return int(math.ceil(round(value, 6)))


def anchor(rule: int, sub: str = "") -> str:
    return f"Rule {rule}{sub}"


def clean(text: str) -> str:
    t = " ".join(text.split())
    t = re.sub(r"^[\(\[]?[a-d][\)\]]\s*", "", t)
    return t.strip(" .;,")


def sub_of(header: str, stem: str) -> str:
    m = re.search(r"Rule\s*(\d+)\((\d+)\)(\([a-z]\))?", header + " " + stem)
    if m:
        return f"({m.group(2)})" + (m.group(3) or "")
    m = re.search(r"\bR\.?\s*(\d+)\((\d+)\)", header + " " + stem)
    if m:
        return f"({m.group(2)})"
    return ""


def unique_values(candidates: list[tuple[float, str]], correct: int,
                  fallback_unit: int = 100) -> list[tuple[int, str]]:
    """Take the first three candidate slips that differ from the answer and
    from each other; fall back to nudges so a distractor is never equal to the
    correct figure."""
    out: list[tuple[int, str]] = []
    seen = {int(correct)}
    for value, why in candidates:
        v = int(round(value))
        if v in seen or v < 0:
            continue
        seen.add(v)
        out.append((v, why))
        if len(out) == 3:
            return out
    k = 1
    while len(out) < 3:
        for v in (correct + k * fallback_unit, correct - k * fallback_unit):
            if v > 0 and v not in seen:
                seen.add(v)
                out.append((v, "arithmetic slip in the multiplication"))
                break
        k += 1
    return out[:3]


# --------------------------------------------------------------------------- #
# calculation families
# --------------------------------------------------------------------------- #

EMOL_RE = re.compile(r"Basic Pay Rs\. ([\d,]+)|Pay Rs\. ([\d,]+)|Last Pay Rs\. ([\d,]+)")
QS_RE = re.compile(r"with ([\d.]+) yrs? QS|([\d.]+) yrs \(")
AVG_RE = re.compile(r"drew Rs\. ([\d,]+) for (\d+) months? and Rs\. ([\d,]+) for (\d+) months?")
ADDL_RE = re.compile(r"Rs\. ([\d,]+) attains age (\d+)")
LASTAVG_RE = re.compile(r"Last Pay Rs\. ([\d,]+), 10-month average Rs\. ([\d,]+)")
PAYONLY_RE = re.compile(r":\s*Rs\. ([\d,]+)")

CUE_BY_FAMILY = {
    "AVG": "Average of the last ten months, weighted by the months drawn at each rate; round up.",
    "SVC": "Service gratuity: 1/2 x emoluments (basic + DA) x completed six-monthly periods; no pension.",
    "RET": "Retirement gratuity: 1/4 x emoluments (basic + DA) x six-monthly periods, cap 16.5x and Rs. 25 lakh.",
    "DEATH": "Death gratuity: slab multiple x emoluments (basic + DA); 20 years+, 1/2 x periods, max 33x, ceiling Rs. 25 lakh.",
    "ADDL": "Additional pension at 80/85/90/95/100 years is 20/30/40/50/100% of basic pension; DR separate.",
    "FP": "Family pension: ordinary 30% of pay, enhanced 50%; floor Rs. 9,000, ceilings Rs. 75,000 and Rs. 1,25,000.",
    "PEN": "Pension: 50% of the more beneficial of emoluments and average emoluments; floor Rs. 9,000, ceiling Rs. 1,25,000.",
}


def family_of(stem: str) -> str:
    if "Average Emoluments" in stem:
        return "AVG"
    if "Service Gratuity" in stem:
        return "SVC"
    if "Retirement Gratuity" in stem:
        return "RET"
    if "Death Gratuity" in stem:
        return "DEATH"
    if "Additional Pension" in stem or "attains age" in stem:
        return "ADDL"
    if "Family Pension" in stem:
        return "FP"
    return "PEN"



FAMILY_ANCHOR = {
    "AVG": (32, ""),
    "SVC": (44, "(2)"),
    "RET": (45, "(1)(a)"),
    "DEATH": (45, "(1)(b)"),
    "ADDL": (44, "(6)"),
    "FP": (50, ""),
    "PEN": (44, "(1)"),
}

def regenerate_calc(stem: str, self_id: str, da: float) -> dict:
    fam = family_of(stem)
    return _GENERATORS[fam](stem, random.Random(f"{self_id}-v10"), da)


def _money(m: re.Match | None, *groups: int) -> int | None:
    if not m:
        return None
    for g in groups:
        v = m.group(g)
        if v:
            return int(v.replace(",", ""))
    return None


def _emol(basic: int, da: float) -> tuple[int, int]:
    d = ceil_rupee(basic * da)
    return basic + d, d


def _gen_avg(stem: str, rng: random.Random, da: float) -> dict:
    m = AVG_RE.search(stem)
    if m:
        p1, m1 = int(m.group(1).replace(",", "")), int(m.group(2))
        p2, m2 = int(m.group(3).replace(",", "")), int(m.group(4))
    else:
        p1 = rng.choice([44900, 46200, 52200, 56200, 58200, 60400, 68800, 73000])
        p2, m1 = p1 + rng.choice([1700, 2100, 2600, 3000]), rng.choice([3, 4, 6])
        m2 = 10 - m1
    total = p1 * m1 + p2 * m2
    correct = ceil_rupee(total / 10)
    opts = unique_values([
        (p2, "the last-drawn rate alone, ignoring the earlier months"),
        (ceil_rupee((p1 + p2) / 2), "a simple average that ignores how long each rate was drawn"),
        (p1, "the earlier rate alone"),
        (total / 10 - 0.5, "truncation instead of rounding up"),
        (total / 9, "dividing by nine months instead of ten"),
    ], correct, 50)
    return {
        "stem": (f"Rule 32 — Average emoluments: a Section Officer drew {rs(p1)} for {m1} months "
                 f"and {rs(p2)} for {m2} months, with no NPA. What are the average emoluments?"),
        "opts": [(correct, "the weighted average of the ten months, rounded up")] + opts,
        "steps": [
            f"Step 1 — First spell: {rs(p1)} x {m1} months = {rs(p1 * m1)}.",
            f"Step 2 — Second spell: {rs(p2)} x {m2} months = {rs(p2 * m2)}.",
            f"Step 3 — Total: {rs(total)} over 10 months.",
            f"Step 4 — Divide by ten, round up: {rs(correct)}.",
        ],
        "cue": CUE_BY_FAMILY["AVG"], "sub": "",
    }


def _gen_svc(stem: str, rng: random.Random, da: float) -> dict:
    basic = _money(EMOL_RE.search(stem), 1, 2, 3) or rng.choice([44900, 56100])
    qm = QS_RE.search(stem)
    qs = min(float(qm.group(1) or qm.group(2)), 9.5) if qm else 4.0
    smps = int(round(qs * 2))
    emol, damt = _emol(basic, da)
    raw = 0.5 * emol * smps
    correct = ceil_rupee(raw)
    pct = int(round(da * 100))
    opts = unique_values([
        (0.5 * basic * smps, "DA left out of emoluments"),
        (0.25 * emol * smps, "a quarter of emoluments, which is the retirement-gratuity rate"),
        (0.5 * emol * qs, "years used instead of completed six-monthly periods"),
        (raw - 0.5, "truncation instead of rounding up"),
        (emol * smps, "one month's emoluments instead of half"),
    ], correct, 100)
    return {
        "stem": (f"Rule 44(2) — Service gratuity: {qs:g} years' qualifying service (under ten years), "
                 f"basic pay {rs(basic)}, DA {pct}%. What service gratuity is admissible?"),
        "opts": [(correct, "half a month's emoluments for each completed six-monthly period")] + opts,
        "steps": [
            f"Step 1 — Emoluments: basic {rs(basic)} + DA {pct}% ({rs(damt)}) = {rs(emol)}.",
            f"Step 2 — Completed six-monthly periods: {qs:g} x 2 = {smps}.",
            f"Step 3 — Formula: 1/2 x {rs(emol)} x {smps} = {rs(raw)}.",
            f"Step 4 — Round up to the next rupee: {rs(correct)}.",
        ],
        "cue": CUE_BY_FAMILY["SVC"], "sub": "(2)",
    }


def _gen_ret(stem: str, rng: random.Random, da: float) -> dict:
    basic = _money(EMOL_RE.search(stem), 1, 2, 3) or rng.choice([56100, 67700])
    qm = QS_RE.search(stem)
    qs = float(qm.group(1) or qm.group(2)) if qm else 11.0
    smps = int(round(qs * 2))
    emol, damt = _emol(basic, da)
    pct = int(round(da * 100))
    raw = 0.25 * emol * smps
    cap = 16.5 * emol
    ceiling = C.BUILD["gratuity_ceiling"]
    capped = min(raw, cap, ceiling)
    correct = ceil_rupee(capped)
    opts = unique_values([
        (raw, "the caps ignored"),
        (raw - 0.5, "truncation instead of rounding up"),
        (0.5 * emol * smps, "the service-gratuity rate, which is half a month, not a quarter"),
        (0.25 * basic * smps, "DA left out of emoluments"),
        (0.25 * emol * qs, "years used instead of completed six-monthly periods"),
        (cap if raw < cap else raw + 0.25 * emol, "one extra six-monthly period counted"),
    ], correct, 100)
    return {
        "stem": (f"Rule 45(1)(a) — Retirement gratuity: {qs:g} years' qualifying service, basic pay "
                 f"{rs(basic)}, DA {pct}%. What retirement gratuity is admissible?"),
        "opts": [(correct, "a quarter of emoluments for each completed six-monthly period, after both caps")] + opts,
        "steps": [
            f"Step 1 — Emoluments: basic {rs(basic)} + DA {pct}% ({rs(damt)}) = {rs(emol)}.",
            f"Step 2 — Completed six-monthly periods: {qs:g} x 2 = {smps}.",
            f"Step 3 — Formula: 1/4 x {rs(emol)} x {smps} = {rs(raw)}.",
            f"Step 4 — Caps: 16.5x = {rs(cap)}, ceiling {rs(ceiling)}; round up -> {rs(correct)}.",
        ],
        "cue": CUE_BY_FAMILY["RET"], "sub": "(1)(a)",
    }


DEATH_SLABS = [(1, 2, "under one year", 6), (5, 6, "one to under five years", 2),
               (11, 12, "five to under eleven years", 6), (20, 20, "eleven to under twenty years", 12)]


def _gen_death(stem: str, rng: random.Random, da: float) -> dict:
    basic = _money(EMOL_RE.search(stem), 1, 2, 3) or rng.choice([54800, 69200])
    qm = QS_RE.search(stem)
    qs = float(qm.group(1) or qm.group(2)) if qm else 3.0
    smps = int(round(qs * 2))
    emol, damt = _emol(basic, da)
    pct = int(round(da * 100))
    ceiling = C.BUILD["gratuity_ceiling"]
    if qs < 20:
        mult, slab, other = next((mu, sl, ot) for lim, mu, sl, ot in DEATH_SLABS if qs < lim)
        raw = mult * emol
    else:
        mult, slab, other = 0.5 * smps, "twenty years or more", 20
        raw = mult * emol
    cap = 33 * emol
    correct = ceil_rupee(min(raw, cap, ceiling))
    mult_label = f"{mult}x" if isinstance(mult, int) else f"{mult:g}x"
    opts = unique_values([
        (other * emol, f"the multiplier for the neighbouring slab ({other}x)"),
        (raw, "the 33-times cap and the Rs. 25 lakh ceiling ignored"),
        (raw - 0.5, "truncation instead of rounding up"),
        (mult * basic, "DA left out of emoluments"),
        (cap if raw < cap else raw * 1.5, "one slab higher than the service length warrants"),
        (mult * emol * 1.5, "the slab applied twice"),
    ], correct, 1000)
    return {
        "stem": (f"Rule 45(1)(b) — Death gratuity: the employee died in service with {qs:g} years' "
                 f"qualifying service, basic pay {rs(basic)}, DA {pct}%. What death gratuity is payable?"),
        "opts": [(correct, f"the {slab} slab: {mult_label} of emoluments, after the 33x cap and the ceiling")] + opts,
        "steps": [
            f"Step 1 — Emoluments: basic {rs(basic)} + DA {pct}% ({rs(damt)}) = {rs(emol)}.",
            f"Step 2 — Slab: {slab}, multiplier {mult_label}.",
            f"Step 3 — Raw: {rs(emol)} x {mult:g} = {rs(raw)}.",
            f"Step 4 — Caps: 33x = {rs(cap)}, ceiling {rs(ceiling)}; round up -> {rs(correct)}.",
        ],
        "cue": CUE_BY_FAMILY["DEATH"], "sub": "(1)(b)",
    }


def _gen_addl(stem: str, rng: random.Random, da: float) -> dict:
    m = ADDL_RE.search(stem)
    if m:
        base, age = int(m.group(1).replace(",", "")), int(m.group(2))
    else:
        base, age = rng.choice([39000, 41000, 52000, 60000]), rng.choice([80, 85, 90, 95])
    pct = next(p for a, p in ADDL_BANDS if age >= a)
    correct = ceil_rupee(base * (1 + pct))
    neighbour = 0.3 if pct == 0.4 else (0.4 if pct == 0.3 else 0.5)
    opts = unique_values([
        (base * (1 + neighbour), "the percentage for the neighbouring age band"),
        (base, "the unrevised basic pension"),
        (base * (1 + pct) * 1.63, "dearness relief added although the question excludes it"),
        (base * pct, "only the addition, without the base pension"),
        (base * (1 + pct * 2), "the addition applied twice"),
    ], correct, 100)
    return {
        "stem": (f"Rule 44(6) — Additional pension: basic pension {rs(base)}; the pensioner attains "
                 f"{age} years. What is the revised basic pension, excluding dearness relief?"),
        "opts": [(correct, f"the {int(pct * 100)}% addition for the {age}-year band")] + opts,
        "steps": [
            f"Step 1 — Base pension: {rs(base)}.",
            f"Step 2 — Age band {age} years: addition of {int(pct * 100)}%.",
            f"Step 3 — Addition: {int(pct * 100)}% x {rs(base)} = {rs(base * pct)}.",
            f"Step 4 — Revised basic pension {rs(correct)}; DR is separate.",
        ],
        "cue": CUE_BY_FAMILY["ADDL"], "sub": "(6)",
    }


def _gen_fp(stem: str, rng: random.Random, da: float) -> dict:
    m = PAYONLY_RE.search(stem)
    pay = int(m.group(1).replace(",", "")) if m else rng.choice([54000, 66600, 91400])
    enhanced = "Enhanced" in stem
    pct = 0.5 if enhanced else 0.3
    ceiling = C.BUILD["pension_ceiling"] if enhanced else 75_000
    floor = C.BUILD["pension_floor"]
    correct = ceil_rupee(min(max(pay * pct, floor), ceiling))
    other_pct = 0.3 if enhanced else 0.5
    opts = unique_values([
        (min(max(pay * other_pct, floor), ceiling), "the other rate under Rule 50 (ordinary or enhanced)"),
        (pay * pct * (1 + da), "dearness relief included although the question excludes it"),
        (ceiling, "the ceiling taken as the answer even though the percentage falls below it"),
        (floor, "the floor taken as the answer even though the percentage exceeds it"),
        (pay * pct * 1.5, "the rate applied to one and a half times the pay"),
    ], correct, 100)
    return {
        "stem": (f"Rule 50 — {'Enhanced' if enhanced else 'Ordinary'} family pension: pay {rs(pay)}. "
                 f"What is the {'enhanced' if enhanced else 'ordinary'} family pension, excluding "
                 f"dearness relief?"),
        "opts": [(correct, f"{int(pct * 100)}% of pay within the Rule 50 floor and ceiling")] + opts,
        "steps": [
            f"Step 1 — Rate: {int(pct * 100)}% of {rs(pay)} = {rs(pay * pct)}.",
            f"Step 2 — Floor: Rs. 9,000 a month is not breached."
            if pay * pct >= floor else f"Step 2 — Floor: raised to {rs(floor)}.",
            f"Step 3 — Ceiling: {rs(ceiling)} is not breached."
            if pay * pct <= ceiling else f"Step 3 — Ceiling: limited to {rs(ceiling)}.",
            f"Step 4 — Round up: {rs(correct)}; DR is separate.",
        ],
        "cue": CUE_BY_FAMILY["FP"], "sub": "",
    }


def _gen_pen(stem: str, rng: random.Random, da: float) -> dict:
    m = LASTAVG_RE.search(stem)
    if m:
        last, avg = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))
    else:
        last = rng.choice([58200, 64400, 70600, 76800, 83000])
        avg = last - rng.choice([2100, 2300, 2500])
    base = max(last, avg)
    floor, ceiling = C.BUILD["pension_floor"], C.BUILD["pension_ceiling"]
    correct = ceil_rupee(min(max(0.5 * base, floor), ceiling))
    opts = unique_values([
        (0.5 * min(last, avg), "50% of the lower of the two figures"),
        (0.3 * base, "30%, which is the ordinary family-pension rate"),
        (0.5 * base * (1 + da), "dearness relief added to basic pension"),
        (base, "the full emoluments, without applying 50%"),
        (0.5 * base + 1000, "an arithmetic slip of a thousand rupees"),
    ], correct, 500)
    return {
        "stem": (f"Rule 44(1) — Pension: last drawn emoluments {rs(last)}, ten-month average {rs(avg)}. "
                 f"What monthly basic pension is admissible?"),
        "opts": [(correct, "50% of the more beneficial of emoluments and average emoluments")] + opts,
        "steps": [
            f"Step 1 — Compare: emoluments {rs(last)} against average {rs(avg)}; the higher is {rs(base)}.",
            f"Step 2 — Rate: 50% x {rs(base)} = {rs(0.5 * base)}.",
            f"Step 3 — Floor {rs(floor)} and ceiling {rs(ceiling)} a month.",
            f"Step 4 — Round up: {rs(correct)}; DR is separate.",
        ],
        "cue": CUE_BY_FAMILY["PEN"], "sub": "(1)",
    }


_GENERATORS = {"AVG": _gen_avg, "SVC": _gen_svc, "RET": _gen_ret, "DEATH": _gen_death,
               "ADDL": _gen_addl, "FP": _gen_fp, "PEN": _gen_pen}


# --------------------------------------------------------------------------- #
# stems, cues, explanations
# --------------------------------------------------------------------------- #

MUSH = [r"In a Central Civil Services case under Rule \d+, which position applies to",
        r"How does Rule \d+ of the 2021 Rules regulate",
        r"Which option states the enforceable position under Rule",
        r"Pick the legally valid statement under Rule",
        r"Read Rule \d+(\(\d+\))? closely: which rule governs",
        r"In applying Rule \d+, which statement reflects the controlling rule on"]

AUTHORITY_WORDS = ("officer", "authority", "government", "commission", "c&ag", "pao", "head of",
                   "department", "controller", "secretary", "president", "cpao", "pda")
NUMERIC = re.compile(r"Rs\.|\d{1,2}\.\d{1,2}\.\d{4}|\d+\s*(?:days?|months?|years?|%)")
WORDS = {1: "one", 2: "two", 3: "three", 4: "four"}


GARBLED = re.compile(
    r"(reflects|holds for|dealing with|applies to|regulated by)\s*:.*"
    r"(reflects|holds for|dealing with|applies to|FALSE|which statement|which rule|"
    r"one option|\(drafting/faq\))", re.I)


def is_garbled(stem: str) -> bool:
    """A template glued to a topic fragment that is itself a question."""
    return bool(GARBLED.search(stem)) or stem.count("?") > 1


def is_mush(stem: str) -> bool:
    return any(re.search(p, stem) for p in MUSH)


def negative_stem(stem: str) -> bool:
    return bool(re.search(r"\bFALSE\b|\bNOT\b|violates|\bexcept\b", stem))


def _numeric_count(options: list[str]) -> int:
    return sum(1 for o in options if re.search(r"Rs\.|\d+\s*(?:days?|months?|years?|%)", o))


def stem_for(rule: int, sub: str, options: list[str], negative: bool,
             keys: int = 1) -> str:
    title = C.RULES[rule][0].lower()
    joined = " ".join(options).lower()
    ref = f"Rule {rule}{sub}"
    if keys >= 2:
        return (f"{ref} — {title}: select the {WORDS[keys]} ({keys}) propositions that are "
                f"correct under {ref}.")
    if _numeric_count(options) >= 3:
        q = f"which figure or period is correct under {ref}?"
    elif sum(1 for o in options if any(w in o.lower() for w in AUTHORITY_WORDS)) >= 2:
        q = f"which authority or office is contemplated by {ref}?"
    elif re.search(r"Rule \d|G\.S\.R\.|Art\.", " ".join(options)):
        q = f"which citation or cross-reference is correct under {ref}?"
    else:
        q = f"which statement is correct under {ref}?"
    if negative:
        q = q.replace("which statement is correct", "which statement is FALSE")
    return f"{ref} — {title}: {q}"


TRAPS = [("Timeline/cut-off", "timeline or cut-off trap"),
         ("Authority/role", "authority and role confusion"),
         ("Quantum/rate", "quantum or rate error"),
         ("Cross-rule/cadre", "cross-rule or cadre confusion"),
         ("definition scope", "misread of the statutory definition"),
         ("statutory conditions", "conditions read too broadly or too narrowly"),
         ("PSU absorption", "absorption and deemed-deputation rules"),
         ("pre-2004 OPS", "pre-2004 coverage confusion")]


def trap_of(text: str) -> str:
    low = text.lower()
    for key, label in TRAPS:
        if key.lower() in low:
            return label
    return "rule-level misreading"



STALE_DA = re.compile(r"DA\s*53\s*%|53\s*%\s*(?:DA|dearness)", re.I)
SANITISE = [
    (STALE_DA, "DA 63%"),
    (re.compile(r"Rs\.\s*20,?00,?000"), "Rs. 25,00,000"),
    (re.compile(r"Rs\.\s*20\s*lakh", re.I), "Rs. 25 lakh"),
    (re.compile(r"O\.M\.\s*28/03/2024"), "O.M. dated 30.05.2024"),
    (re.compile(r"(?i)service gratuity under Rule 45(\(1\))?(\([a-z]\))?",
                ), "service gratuity under Rule 44(2)"),
    (re.compile(r"(?i)\bSMPs\b"), "six-monthly periods"),
    (re.compile(r"Rs\.\s*(\d[\d,]*\d)"), None),   # reformatted by _regroup below
    (re.compile(r"\bSMP\b"), "six-monthly period"),
]


def _regroup(text: str) -> str:
    """Re-set every rupee figure in Indian digit grouping."""
    def fix(m):
        digits = m.group(1).replace(",", "")
        if not digits.isdigit():
            return m.group(0)
        return "Rs. " + inr(int(digits))
    return re.sub(r"Rs\.\s*(\d[\d,]*\d)", fix, text)


def sanitise(text: str) -> str:
    """Bring any quoted figure onto the current build parameters.

    Options rebuilt from v9 explanations can still quote the 53% rate, the
    twenty-lakh ceiling or the old office-memorandum file number; the figures
    are the build's, so they are corrected rather than printed as history. Every
    rupee figure is then re-set in Indian grouping.
    """
    for pattern, replacement in SANITISE:
        if replacement is None:
            continue
        text = pattern.sub(replacement, text)
    return _regroup(text)



def typography(text: str) -> str:
    """Set quotes the way a typesetter would: ‘…’ for quotations, ’ for apostrophes."""
    t = text
    t = re.sub(r"'([^']{1,160})'", lambda m: "\u2018" + m.group(1) + "\u2019", t)
    t = t.replace("'", "\u2019")
    t = re.sub(r'"([^"]{1,200})"', lambda m: "\u201c" + m.group(1) + "\u201d", t)
    return t


def make_cue(text: str, rule: int, sub: str, limit: int = 150) -> str:
    t = re.sub(r"\s*\[.*$", "", clean(text))
    # an option that already opens with its own citation would otherwise read
    # "Rule 1(2) — Rule 1(2): ..."
    t = re.sub(r"^Rule \d+(\(\d+\))?(\([a-z]\))?\s*[:—–-]\s*", "", t).strip()
    t = re.sub(r"^Rules? \d+\s+(and|&)\s+\d+\s*[:—–-]\s*", "", t).strip()
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    dangling = {"the", "of", "and", "to", "in", "for", "on", "under", "with", "by", "as",
                "or", "a", "an", "that", "which", "is", "are", "be"}
    while t and t.split(" ")[-1].strip(".,;:").lower() in dangling:
        t = t.rsplit(" ", 1)[0].rstrip(",;:")
    return f"{anchor(rule, sub)} — {t}."


def card_negations(rule: int, base: str = "") -> list[str]:
    """Three mechanically false variants of a rule's own position."""
    text = base or re.split(r"(?<=\.)\s", C.RULES[rule][1])[0].rstrip(".")
    variants: list[str] = []
    for old, new in ((" shall ", " shall not "), (" is ", " is not "), (" may ", " may not "),
                     (" gets ", " does not get "), (" applies ", " does not apply ")):
        if old in text and len(variants) < 3:
            variants.append(_trim(text.replace(old, new, 1), 170))
    padded = ["The opposite is true: " + text, "No provision on this point exists: " + text,
              "The Head of Office has an unfettered discretion here: " + text]
    for p in padded:
        if len(variants) < 3:
            variants.append(_trim(p, 170))
    return variants[:3]



# --------------------------------------------------------------------------- #
# rule-identification rebuild for items whose option text is unrecoverable
# --------------------------------------------------------------------------- #


STOCK_RATIONALE = re.compile(
    r"reflects Rule|reflects the rule|aligns with|this is the (true|false) statement|"
    r"^\s*(correct|true|false|wrong)\.?$", re.I)
LEAD = re.compile(r"^(True|False|Correct|Wrong|No)\s*[—:-]\s*", re.I)


def option_from_rationale(rationale: str, letter: str) -> str | None:
    """Rebuild one shredded option from the item's own explanation of it."""
    for part in rationale.split(" | "):
        part = part.strip()
        if not re.match(rf"\({letter}\)", part):
            continue
        body = re.sub(rf"^\({letter}\)\s*", "", part)
        body = re.sub(r"\s+vs\.?\s+Rule.*$", "", body, flags=re.I)
        body = re.sub(r"\s+under Rule \d+.*$", "", body, flags=re.I)
        body = LEAD.sub("", body).strip()
        if STOCK_RATIONALE.search(body) or len(body) < 22:
            return None
        if len(body) > 118:
            body = body[:118].rsplit(" ", 1)[0].rstrip(" ,;")
        body = body[0].upper() + body[1:]
        return body.rstrip(".") + "."
    return None



def _clauses(rule: int) -> list[str]:
    card = C.RULES[rule][1]
    parts = re.split(r"(?<=\.)\s+|;\s+", card)
    out = []
    for part in parts:
        part = part.strip(" .;")
        if len(part) < 40:
            continue
        out.append(_trim(part, 170))
    return out


def rebuild_keep_stem(rec: dict, idx: int, rng: random.Random) -> None:
    """Keep the question, replace the shredded options with one true proposition
    from the rule card and three mechanical inversions of it."""
    rule = rec["rule"]
    clauses = _clauses(rule) or [C.RULES[rule][1]]
    base = clauses[idx % len(clauses)]
    variants = card_negations(rule, base)
    rec["options"] = [{"text": base, "role": "Correct", "why": ""}]
    rec["options"] += [{"text": v, "role": "Wrong", "why": ""} for v in variants]
    while len(rec["options"]) < 4:
        rec["options"].append({"text": card_negations(rule, base)[-1], "role": "Wrong", "why": ""})
    rec["key_idx"] = {0}
    rec["steps"] = []
    rec["kind"] = "Rule statement"
    rec["rebuilt"] = "rule-statement"
    if rec["form"] == "MSQ":
        rec["form"] = "MCQ"
    rec["stem"] = _tidy_stem(rec["stem"], rule)
    rec["cue_text"] = f"{C.RULES[rule][0]}: {base}"


def degenerated(opts: list[dict]) -> bool:
    for o in opts:
        t = " ".join(o["text"].split())
        if (len(t) < 18 or t.startswith(":") or t.endswith(":") or t in ("-", "\u2013", "\u2014")
                or re.fullmatch(r"Rule \d+(\(\d+\))?", t)):
            return True
    return False


def _trim(text: str, limit: int = 190) -> str:
    t = text.strip()
    if len(t) <= limit:
        return t
    cut = max(t.rfind("; ", 0, limit), t.rfind(", ", 0, limit), t.rfind(" ", 0, limit))
    return t[:cut].rstrip(" ,;") + "."


def situation_of(rule: int) -> str:
    card = C.RULES[rule][1]
    first = re.split(r"(?<=\.)\s", card)[0]
    return _trim(first)


def chapter_rules(rule: int) -> list[int]:
    for _n, _name, a, b in C.CHAPTERS:
        if a <= rule <= b:
            return list(range(a, b + 1))
    return list(C.RULES)


def rebuild_ruleid(rec: dict, rng: random.Random) -> None:
    """Replace an item whose options were shredded by the v9 extraction with a
    rule-identification question built only from the rule cards: the situation
    is the rule's own card summary, and the options are rule titles."""
    rule = rec["rule"]
    pool = [r for r in chapter_rules(rule) if r != rule]
    rng.shuffle(pool)
    near = sorted(pool, key=lambda r: (abs(r - rule), r))[:6]
    picks, seen_title = [], set()
    for r in near + pool + [x for x in sorted(C.RULES) if x not in pool]:
        title = C.RULES[r][0]
        if title in seen_title or r in picks:
            continue
        seen_title.add(title)
        picks.append(r)
        if len(picks) == 3:
            break
    rec["stem"] = (f"A pension file raises this question — {situation_of(rule)} "
                   f"Which rule of the CCS (Pension) Rules, 2021 answers it?")
    rec["options"] = [{"text": f"Rule {rule} — {C.RULES[rule][0]}", "role": "Correct", "why": ""}]
    rec["options"] += [{"text": f"Rule {r} — {C.RULES[r][0]}", "role": "Wrong", "why": ""} for r in picks]
    rec["key_idx"] = {0}
    rec["steps"] = []
    rec["form"] = "MCQ"
    rec["kind"] = "Rule identification"
    rec["rebuilt"] = "rule-identification"
    rec["cue_text"] = f"{C.RULES[rule][0]}: {C.RULES[rule][1]}"


# --------------------------------------------------------------------------- #
# main build
# --------------------------------------------------------------------------- #

def build(items_in: list[dict]) -> tuple[list[dict], dict]:
    log = {"duplicate_ids": [], "reanchored": [], "regenerated_calc": [],
           "rewritten_stems": [], "msq_count_fixed": [], "relabelled_msq": [],
           "rebuilt_items": [], "repaired_options": [], "stems_expanded": [],
           "anchored": []}
    seen: Counter = Counter()
    records: list[dict] = []

    for it in items_in:
        rid = it["id"]
        seen[rid] += 1
        if seen[rid] > 1:
            log["duplicate_ids"].append(rid)
            rid = f"{rid}-{chr(64 + seen[rid])}"
        rule = it["rule"]

        if rule == 31 and "Average Emoluments" in it["stem"]:
            rule = 32
            log["reanchored"].append((rid, 31, 32))
        if rule == 20 and "Family Pension" in it["stem"] and "Calculation" in it["meta"]:
            rule = 50
            log["reanchored"].append((rid, 20, 50))

        rec = {
            "id": rid, "rule": rule, "source_rule": it["rule"],
            "chapter": next(n for n, _nm, a, b in C.CHAPTERS if a <= rule <= b),
            "form": it["form"], "difficulty": it["difficulty"], "tags": it["tags"],
            "kind": "Calculation" if ("Calculation" in it["meta"] or _looks_like_calc(it)) else
                    ("Negative Stem" if "Negative Stem" in it["meta"] else "Concept"),
            "original_id": it["id"],
        }
        keys = [k for k in it["key"] if k in it["options"]]

        if rec.get("rebuilt") == "rule-identification":
            if o["role"] == "Correct":
                out.append(f"({letter}) Correct — {txt}. The situation is exactly what this rule governs.")
            else:
                other = re.match(r"Rule (\d+) — (.+)", txt)
                out.append(f"({letter}) Wrong — {txt} deals with a different subject, so it cannot "
                           f"answer a question on {ref}.")
        elif rec["kind"] == "Calculation":
            gen = regenerate_calc(it["stem"], rid, C.BUILD["da_rate"])
            rec["stem"] = gen["stem"]
            rec["options"] = [{"text": rs(v) if not isinstance(v, str) else v, "role": "", "why": w}
                              for v, w in gen["opts"]]
            rec["key_idx"] = {0}
            rec["steps"] = gen["steps"]
            rec["cue_text"] = gen["cue"]
            rec["sub"] = gen["sub"]
            # the arithmetic decides the anchor: a service-gratuity computation is
            # a Rule 44(2) item whatever v9 filed it under
            want_rule, want_sub = FAMILY_ANCHOR[family_of(it["stem"])]
            if rec["rule"] != want_rule:
                log["anchored"].append((rid, rec["rule"], want_rule))
                rec["rule"] = want_rule
                rec["chapter"] = next(n for n, _nm, a, b in C.CHAPTERS if a <= want_rule <= b)
            rec["sub"] = want_sub
            rec["form"] = "MCQ"
            log["regenerated_calc"].append(rid)
        else:
            rec["stem"] = it["stem"]
            rec["options"] = [{"text": clean(it["options"][k]), "role": "", "why": ""}
                              for k in LETTERS if k in it["options"]]
            rec["key_idx"] = {LETTERS.index(k) for k in keys}
            rec["steps"] = []
            rec["sub"] = sub_of(it["header"], it["stem"])
            rec["original_rationale"] = it["rationale"]

            if rec["form"] == "MSQ" and len(rec["key_idx"]) == 1:
                rec["form"] = "MCQ"
                log["relabelled_msq"].append(rid)

            if len(rec["key_idx"]) == 4:
                # every option keyed: no discrimination. Rebuild from the rule card.
                variants = card_negations(rule)
                rec["options"] = [{"text": C.RULES[rule][1].split(". ")[0].rstrip("."), "role": "", "why": ""}]
                rec["options"] += [{"text": v, "role": "", "why": ""} for v in variants]
                rec["key_idx"] = {0}
                rec["form"] = "MCQ"
                rec["stem"] = (f"Rule {rule} — {C.RULES[rule][0].lower()}: which statement states the "
                               f"rule position?")
                log["rebuilt_items"].append((rid, "all options were keyed"))
            if degenerated(rec["options"]):
                repaired = 0
                for i, o in enumerate(rec["options"]):
                    if degenerated([o]):
                        new_text = option_from_rationale(it["rationale"], LETTERS[i])
                        if new_text:
                            o["text"] = new_text
                            repaired += 1
                if degenerated(rec["options"]):
                    seen_rules = sum(1 for x in records if x.get("rebuilt") and x["rule"] == rule)
                    if seen_rules < 3:
                        rebuild_ruleid(rec, random.Random(f"{rid}-ruleid"))
                        log["rebuilt_items"].append((rid, "rule identification"))
                    else:
                        rebuild_keep_stem(rec, seen_rules, random.Random(f"{rid}-stmt"))
                        log["rebuilt_items"].append((rid, "rule statement"))
                    records.append(rec)
                    continue
                log["repaired_options"].append((rid, repaired))
                if is_mush(rec["stem"]):
                    rec["stem"] = stem_for(rule, rec["sub"], [o["text"] for o in rec["options"]],
                                           negative_stem(rec["stem"]))
                    log["rewritten_stems"].append((rid, it["stem"], rec["stem"]))
                records.append(rec)
                continue
            if rec["kind"] != "Calculation" and is_mush(rec["stem"]):
                new = stem_for(rule, rec["sub"], [o["text"] for o in rec["options"]],
                               negative_stem(rec["stem"]))
                log["rewritten_stems"].append((rid, rec["stem"], new))
                rec["stem"] = new

        # MSQ stems must state the number of keys the item actually has
        if rec["form"] == "MSQ":
            k = len(rec["key_idx"])
            fixed = re.sub(r"\b(one|two|three|four) \(\d\)", f"{WORDS[k]} ({k})", rec["stem"])
            fixed = re.sub(r"\(\d\)(?=\s|$| that)", f"({k})", fixed)
            if not re.search(r"\b(two|three|four) \(\d\)", fixed):
                fixed = fixed.rstrip(" .?:") + f" and pick the {WORDS[k]} ({k}) that are TRUE:"
            if fixed != rec["stem"]:
                log["msq_count_fixed"].append((rid, rec["stem"], fixed))
                rec["stem"] = fixed

        rec["stem"] = _tidy_stem(rec["stem"], rule)
        records.append(rec)

    for rec in records:
        for i, o in enumerate(rec["options"]):
            o["role"] = "Correct" if i in rec["key_idx"] else "Wrong"
            if rec["kind"] != "Calculation" and o["role"] == "Wrong":
                o["why"] = trap_of(_rationale_for(rec, LETTERS[i]))

    records.sort(key=lambda r: (_chapter_index(r["chapter"]), r["rule"], r["original_id"]))
    for n, rec in enumerate(records, start=1):
        rec["q"] = n

    log["dropped"] = []
    unique: dict[tuple, dict] = {}
    kept: list[dict] = []
    for rec in records:
        sig = (rec["stem"], tuple(o["text"] for o in rec["options"]))
        if sig in unique and rec["kind"] == "Calculation":
            # two scenarios came out of v9 with the same numbers: re-draw the
            # victim's pay so the item survives as its own question
            stem = rec["stem"]
            for nudge in (2600, 4100, 5600):
                m = re.search(r"basic pay Rs\. ([\d,]+)", stem)
                if not m:
                    break
                pay = int(m.group(1).replace(",", "")) + nudge
                nudged = stem.replace(m.group(1), inr(pay))
                gen = regenerate_calc(nudged, rec["id"] + f"-n{nudge}", C.BUILD["da_rate"])
                cand = [{"text": rs(v) if not isinstance(v, str) else v, "role": "",
                         "why": w} for v, w in gen["opts"]]
                for i, o in enumerate(cand):
                    o["role"] = "Correct" if i == 0 else "Wrong"
                trial = (gen["stem"], tuple(o["text"] for o in cand))
                if trial not in unique:
                    rec.update({"stem": gen["stem"], "options": cand, "key_idx": {0},
                                "steps": gen["steps"], "cue_text": gen["cue"], "sub": gen["sub"]})
                    sig = trial
                    break
            if sig in unique:
                log["dropped"].append((rec["id"], "duplicate of " + unique[sig]["id"]))
                continue
        if sig in unique:
            for k in (1, 2, 3):
                rebuild_keep_stem(rec, k + rec["q"] if "q" in rec else k,
                                  random.Random(f"{rec['id']}-dup{k}"))
                sig = (rec["stem"], tuple(o["text"] for o in rec["options"]))
                if sig not in unique:
                    break
            if sig in unique:
                log["dropped"].append((rec["id"], "duplicate of " + unique[sig]["id"]))
                continue
        unique[sig] = rec
        kept.append(rec)
    records = kept

    _assign_keys(records)

    used: set[str] = set()
    for rec in records:
        first_key = next(o for o in rec["options"] if o["role"] == "Correct")
        if negative_stem(rec["stem"]) and not rec.get("cue_text"):
            # the keyed option here is the FALSE statement, so the cue states the
            # rule's own position instead of quoting it
            card = C.RULES[rec["rule"]][1]
            source = re.split(r"(?<=\.)\s", card)[0]
        else:
            source = first_key["text"]
        cue = make_cue(rec.get("cue_text") or source, rec["rule"], rec["sub"])
        if cue in used:
            # vary the source, but never by quoting an option that states the
            # opposite of the rule
            alt = (f"{C.RULES[rec['rule']][0]}: {source}"
                   if negative_stem(rec["stem"]) else f"{C.RULES[rec['rule']][0]}: {first_key['text']}")
            cue = make_cue(alt, rec["rule"], rec["sub"])
        if cue in used:  # identical key text in two items: point to the question
            cue = cue[:-1] + f" (see Q.{rec['q']})."
        used.add(cue)
        rec["cue"] = cue
        rec["explanations"] = _explanations(rec)

    for rec in records:
        if len(rec["stem"]) < 60 or is_garbled(rec["stem"]):
            rec["stem"] = stem_for(rec["rule"], rec["sub"], [o["text"] for o in rec["options"]],
                                   negative_stem(rec["stem"]), len(rec["key_idx"]))
            log.setdefault("stems_expanded", []).append(rec["id"])
        rec["stem"] = _tidy_stem(rec["stem"], rec["rule"])
    for rec in records:
        rec["stem"] = typography(sanitise(rec["stem"]))
        rec["cue"] = typography(sanitise(rec["cue"]))
        rec["steps"] = [sanitise(x) for x in rec["steps"]]
        rec["explanations"] = [typography(sanitise(x)) for x in rec["explanations"]]
        for o in rec["options"]:
            o["text"] = typography(sanitise(o["text"]))
            o["why"] = sanitise(o["why"])

    stats = {
        "items": len(records),
        "mcq": sum(1 for r in records if r["form"] == "MCQ"),
        "msq": sum(1 for r in records if r["form"] == "MSQ"),
        "calc": len(log["regenerated_calc"]),
        "cues_unique": len({r["cue"] for r in records}),
        "keys": dict(Counter(LETTERS[r["correct_letter"]] for r in records)),
    }
    return records, {"log": log, "stats": stats}



def _looks_like_calc(item: dict) -> bool:
    """v9 tagged the Calculation items in its metadata, and missed a few."""
    stem = item["stem"]
    if not re.search(r"\b(Calculate|Compute|Work out|Verify this)\b", stem, re.I):
        return False
    money = sum(1 for v in item["options"].values() if re.match(r"^\s*Rs\.", v))
    return money >= 3


QUESTION = re.compile(r"\b(which|what|how|select|evaluate|identify|choose|state|pick|"
                      r"calculate|compute|work out|verify|mark)\b", re.I)


def _tidy_stem(stem: str, rule: int) -> str:
    t = " ".join(stem.split())
    if not re.search(r"[?:.]\s*$", t):
        t += "?" if re.match(r"(Which|What|Select|Evaluate|In which|How|A pension file)", t) else "."
    return t

def _chapter_index(numeral: str) -> int:
    return next(i for i, (n, *_r) in enumerate(C.CHAPTERS) if n == numeral)


def _rationale_for(rec: dict, letter: str) -> str:
    for part in rec.get("original_rationale", "").split(" | "):
        if re.match(rf"\({letter}\)", part.strip()):
            return part
    return ""


IDIOMS = {
    "timeline": ["moves the cut-off", "puts the wrong year on it",
                 "confuses the trigger with the deadline", "reads the date backwards"],
    "authority": ["names an office the rule does not empower",
                  "hands the decision to the wrong authority",
                  "assumes a discretion that is not there",
                  "mislocates the competence"],
    "quantum": ["uses the other rate", "applies the wrong multiple",
                "under-counts the periods", "carries the wrong ceiling"],
    "cross-rule": ["imports a provision from another chapter",
                   "borrows a rule that is not this one", "cross-wires two regimes"],
    "definition": ["widens the defined term", "reads the definition too narrowly",
                   "misses an exclusion inside the definition"],
    "conditions": ["drops a condition precedent", "reads the proviso as the rule",
                   "treats a discretion as a duty"],
    "default": ["misstates the position", "takes the wrong view of it",
                "asserts what the rule does not say"],
}
CORRECT_TAILS = ["That is the position under {ref}.",
                 "{ref} says exactly this.",
                 "The rule is to that effect under {ref}.",
                 "{ref}: this is the operative proposition.",
                 "That is what {ref} provides."]


def _trap_key(why: str) -> str:
    w = (why or "").lower()
    for key in ("timeline", "authority", "quantum", "cross-rule", "definition", "conditions"):
        if key in w:
            return key
    return "default"


def _explanations(rec: dict) -> list[str]:
    """One explanation per option, in the item's final letter order.

    The phrasing rotates by trap class and by item, so that a reader meeting the
    same defect twice does not meet the same sentence twice.
    """
    neg = negative_stem(rec["stem"])
    title = C.RULES[rec["rule"]][0].lower()
    ref = anchor(rec["rule"], rec["sub"])
    seed = sum(ord(c) for c in rec["id"])
    out = []
    for i, o in enumerate(rec["options"]):
        letter = LETTERS[i]
        txt = o["text"]
        if rec.get("rebuilt") == "rule-identification":
            if o["role"] == "Correct":
                out.append(f"({letter}) Correct — {txt}. The situation is exactly what this rule governs.")
            else:
                out.append(f"({letter}) Wrong — {txt} deals with a different subject, so it cannot "
                           f"answer a question on {ref}.")
        elif rec["kind"] == "Calculation":
            if o["role"] == "Correct":
                tail = ["because it is {w}", "— the figure that follows from {w}",
                        "as {w} requires"][seed % 3]
                out.append(f"({letter}) Correct — {txt}, " + tail.format(w=o["why"]) + ".")
            else:
                tail = ["results from {w}", "is what you get if you take {w}",
                        "comes from {w}"][(seed + i) % 3]
                out.append(f"({letter}) Wrong — {txt} " + tail.format(w=o["why"]) + ".")
        elif o["role"] == "Correct":
            if neg:
                out.append(f"({letter}) Correct — ‘{txt}’ is the statement that is FALSE: "
                           f"the {title} position is the opposite.")
            else:
                out.append(f"({letter}) Correct — ‘{txt}’. "
                           + CORRECT_TAILS[(seed + i) % len(CORRECT_TAILS)].format(ref=ref))
        else:
            if neg:
                out.append(f"({letter}) True statement — ‘{txt}’ is consistent with {ref}.")
            else:
                idioms = IDIOMS[_trap_key(o.get("why", ""))]
                idiom = idioms[(seed + i) % len(idioms)]
                out.append(f"({letter}) Wrong — ‘{txt}’. It {idiom}; {ref} does not provide for it.")
    return out


def _assign_keys(records: list[dict]) -> None:
    """Balanced keys, no adjacent repeats for MCQ, rotating combos for MSQ."""
    rng = random.Random("v10-keys")
    mcq = [r for r in records if r["form"] == "MCQ"]
    n = len(mcq)
    remaining = Counter({l: n // 4 + (1 if i < n % 4 else 0) for i, l in enumerate(LETTERS)})
    prev = None
    for rec in mcq:
        choices = [l for l in LETTERS if remaining[l] > 0 and l != prev]
        top = max(remaining[l] for l in choices)
        pick = rng.choice([l for l in choices if remaining[l] == top])
        remaining[pick] -= 1
        prev = pick
        _place(rec, {LETTERS.index(pick)})

    for k in (2, 3):
        group = [r for r in records if r["form"] == "MSQ" and len(r["key_idx"]) == k]
        combos = [set(c) for c in itertools.combinations(range(4), k)]
        rng.shuffle(combos)
        last = None
        for rec in group:
            options_left = [c for c in combos if c != last]
            pick = rng.choice(options_left[:max(2, len(options_left))])
            last = pick
            _place(rec, pick)


def _place(rec: dict, targets: set[int]) -> None:
    n = len(rec["options"])
    correct = [o for o in rec["options"] if o["role"] == "Correct"]
    wrong = [o for o in rec["options"] if o["role"] != "Correct"]
    targets = {t for t in targets if t < n}
    out: list = [None] * n
    for i in sorted(targets):
        out[i] = correct.pop(0)
    for i in range(n):
        if out[i] is None:
            out[i] = wrong.pop(0)
    rec["options"] = out
    rec["key_idx"] = set(targets)
    rec["correct_letter"] = min(targets) if targets else 0
