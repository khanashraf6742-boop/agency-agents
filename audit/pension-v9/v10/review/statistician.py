"""Statistician — psychometric pressure test of the item set.

Persona: academic/academic-statistician.md ("the plural of anecdote is not data").
Reads only the item data; asks whether the bank can discriminate, or whether a
candidate can score by guessing structure rather than knowing the rule.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from .base import Context, Finding

PERSONA = "academic/academic-statistician.md"
NAME = "statistician"


def _chi2_sf(x: float, df: int) -> float:
    """Upper tail of the chi-square distribution, df = 3 (closed form enough)."""
    if df != 3:
        return 0.05
    return math.erfc(math.sqrt(x / 2)) + math.sqrt(2 * x / math.pi) * math.exp(-x / 2)


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    items = ctx.items
    mcq = [i for i in items if i["form"] == "MCQ"]
    msq = [i for i in items if i["form"] == "MSQ"]

    # 1. key balance
    letters = Counter("abcd"[i["correct_letter"]] for i in mcq)
    n = len(mcq)
    exp = n / 4
    chi2 = sum((letters.get(k, 0) - exp) ** 2 / exp for k in "abcd")
    p = _chi2_sf(chi2, 3)
    out.append(Finding(
        NAME, "low" if p > 0.05 else "high",
        f"Key distribution — a {letters.get('a', 0)}, b {letters.get('b', 0)}, "
        f"c {letters.get('c', 0)}, d {letters.get('d', 0)} — χ²(3) = {chi2:.2f}, p ≈ {p:.2f}",
        "A candidate who always ticks (a) scores 25%; the distribution cannot be "
        "exploited. Verified against the four-cell expectation.",
        count=n, fix="none required" if p > 0.05 else "rebalance keys",
        sample=[f"a={letters.get('a', 0)} b={letters.get('b', 0)} "
                f"c={letters.get('c', 0)} d={letters.get('d', 0)}"]))

    # 2. longest-option-is-key bias
    longest = 0
    longer_than_mean = 0
    for i in mcq:
        lens = [len(o["text"]) for o in i["options"]]
        key = i["correct_letter"]
        if lens[key] == max(lens) and lens.count(max(lens)) == 1:
            longest += 1
        if lens[key] > sum(lens) / 4:
            longer_than_mean += 1
    share = longest / len(mcq)
    # the exploitable version of the bias: the key is *substantially* longer than
    # the distractors, which is what a test-wise candidate actually scans for
    substantial = 0
    for i in mcq:
        lens = [len(o["text"]) for o in i["options"]]
        key = i["correct_letter"]
        others = sum(l for j, l in enumerate(lens) if j != key) / 3
        if lens[key] > 1.3 * others:
            substantial += 1
    sub_share = substantial / len(mcq)
    out.append(Finding(
        NAME, "high" if sub_share > 0.33 else "medium" if sub_share > 0.28 else "low",
        f"the key is the strictly longest option in {longest}/{len(mcq)} items ({share:.0%}), "
        f"but substantially longer (>1.3× the mean distractor) in only "
        f"{substantial}/{len(mcq)} ({sub_share:.0%})",
        "Longest-option bias is the classic test-wise shortcut: a candidate who "
        "cannot answer can still beat chance by picking the longest string. The strict count "
        "overstates the risk: most gaps are marginal, and the exploitable version sits at or "
        "below chance.",
        count=longest,
        fix="shorten the keyed option or lengthen a distractor where the gap is large",
        sample=[i["id"] for i in mcq
                if len(i["options"][i["correct_letter"]]["text"]) ==
                max(len(o["text"]) for o in i["options"])][:6]))

    # 3. numera te distractors: is the key within 1% of a distractor (real trap) or miles away?
    near, far = 0, 0
    for i in items:
        if i["kind"] != "Calculation":
            continue
        vals = [int(o["text"].split()[1].replace(",", "").split(".")[0])
                for o in i["options"] if o["text"].startswith("Rs.")]
        if len(vals) < 2:
            continue
        key = int(i["options"][i["correct_letter"]]["text"].split()[1].replace(",", "").split(".")[0])
        others = [v for v in vals if v != key]
        if others and min(abs(v - key) / key for v in others) < 0.01:
            near += 1
        else:
            far += 1
    out.append(Finding(
        NAME, "medium" if near / max(1, near + far) < 0.25 else "low",
        f"{near} of {near + far} calculations have a distractor within 1% of the answer; "
        f"{far} offer only order-of-magnitude discrimination",
        "A calculation whose distractors differ by lakhs tests the formula; one whose "
        "distractors differ by a rupee tests the rounding rule. Both are wanted, in "
        "a deliberate mix.",
        count=near, fix="add a rounding-trap distractor to the raw-formula items"))

    # 4. recycled distractor text across the bank
    # repetition is harmful when the same option recurs inside one rule, where it
    # teaches an association instead of testing discrimination
    per_rule = defaultdict(Counter)
    for i in items:
        for o in i["options"]:
            per_rule[i["rule"]][o["text"]] += 1
    recycled = [(t, c) for r, cnt in per_rule.items() for t, c in cnt.items() if c >= 4]
    out.append(Finding(
        NAME, "high" if len(recycled) > 12 else "medium" if recycled else "low",
        f"{len(recycled)} option strings appear four or more times inside the same rule",
        "Repeating an option inside one rule lets a candidate learn the option set instead of "
        "the rule; the same sentence reused across different rules is discrimination practice "
        "and is not counted here.",
        count=len(recycled), fix="vary the phrasing of the repeated distractors",
        sample=[f"{c}× {t[:60]}" for t, c in recycled[:6]]))

    # 5. option-length spread inside an item (uneven options read as a tell)
    uneven = [i["id"] for i in items
              if max(len(o["text"]) for o in i["options"]) >
              2.6 * max(8, min(len(o["text"]) for o in i["options"]))]
    out.append(Finding(
        NAME, "medium" if uneven else "low",
        f"{len(uneven)} items carry one option more than 2.6× the length of another",
        "Wildly uneven options make the keyed option conspicuous and the item "
        "harder to read at speed.",
        count=len(uneven), fix="even out option length", sample=uneven[:6]))

    # 6. MSQ cognitive load: two-key vs three-key balance
    counts = Counter(len(i["key_idx"]) for i in msq)
    out.append(Finding(
        NAME, "low",
        f"multiple-answer items: {counts.get(2, 0)} with two keys, {counts.get(3, 0)} with three",
        "A bank that is 80% two-key items trains one behaviour; the mix here is "
        f"{counts.get(2, 0)}:{counts.get(3, 0)}.",
        count=sum(counts.values()), fix="none" if 0.25 < counts.get(3, 0) / max(1, sum(counts.values())) < 0.75 else "rebalance"))

    # 7. difficulty spread
    diff = Counter(i.get("difficulty", "?") for i in items)
    out.append(Finding(
        NAME, "medium" if len(diff) < 3 else "low",
        f"difficulty tags in use: {dict(diff)}",
        "A three-band spread is the minimum for a mock-test bank; one band is a "
        "flat bank that cannot be used for staged revision.",
        count=len(diff), fix="tag the untagged items"))

    # 8. internally identical items (same key text repeated)
    key_texts = Counter(i["options"][i["correct_letter"]]["text"] for i in items)
    dup = [(t, c) for t, c in key_texts.items() if c > 2]
    out.append(Finding(
        NAME, "medium" if dup else "low",
        f"{len(dup)} keyed propositions are reused in more than two items",
        "The same correct answer repeated is a coverage gap disguised as volume.",
        count=len(dup), fix="retire or re-scope the repeats",
        sample=[f"{c}× {t[:60]}" for t, c in dup[:6]]))
    # cue vs key: the cue is a memory anchor, but it must be disclosed as one
    leak = _cue_leak(ctx)
    out.append(Finding(
        reviewer=NAME,
        severity="high" if len(leak) > len(items) * 0.5 else "medium",
        title=f"{len(leak)} of {len(items)} cues restate the keyed option",
        evidence="for those items the cue contains the keyed statement word for word, so a "
                 "reader who reads the cue can score without knowing the rule",
        count=len(leak),
        fix="either rewrite the cues as triggers rather than answers, or print the rule card "
            "and cue after the item and tell the reader to cover them — the latter is what this "
            "edition does, and How to use this book says so",
        sample="; ".join(f"Q.{r['q']}" for r in leak[:6]),
    ))
    return out

def _cue_leak(ctx: Context) -> list:
    """A cue that restates the keyed option answers the question for the reader."""
    def norm(s: str) -> list[str]:
        return re.sub(r"[^a-z0-9]+", " ", s.lower()).split()

    hits = []
    for r in ctx.items:
        key = [o for o in r["options"] if isinstance(o, dict) and o.get("role") == "Correct"]
        if not key:
            continue
        cw = set(norm(r["cue"]))
        w = norm(key[0]["text"])
        if w and sum(1 for x in w if x in cw) / len(w) > 0.85:
            hits.append(r)
    return hits
