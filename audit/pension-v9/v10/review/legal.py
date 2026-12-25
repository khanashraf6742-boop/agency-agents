"""Legal Compliance Checker — is every citation survivable?

Persona: support/support-legal-compliance-checker.md.
Reads the item text and the cards for cross-rule slips, out-of-range references,
and language that overclaims what a reference work can promise.
"""

from __future__ import annotations

import re
from collections import Counter

from .base import Context, Finding
from .. import content as C

PERSONA = "support/support-legal-compliance-checker.md"
NAME = "legal"

RULE_REF = re.compile(r"\bRule (\d{1,2})(\((\d+)\))?(\(([a-z])\))?")
OVERCLAIM = [
    (r"\b(binding|authoritative|definitive)\b", "overclaim: a study text is not authority"),
    (r"\bguaranteed?\b", "guarantee language in a legal reference"),
    (r"\bfinal answer\b", "finality claim"),
    (r"\bno other (?:rule|provision)", "absolute claim that a rule can be amended out of"),
]


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    items = ctx.items

    # 1. out-of-range rule references anywhere in the item text
    blob_parts = []
    for i in items:
        blob_parts += [i["stem"], i["cue"]] + [o["text"] for o in i["options"]] + i["explanations"] + i["steps"]
    blob = "\n".join(blob_parts)
    refs = Counter(int(m.group(1)) for m in RULE_REF.finditer(blob))
    bad = {r: c for r, c in refs.items() if not 1 <= r <= 87}
    out.append(Finding(
        NAME, "critical" if bad else "low",
        f"{sum(refs.values())} rule references, {len(bad)} outside 1–87: {dict(list(bad.items())[:5])}",
        "A reference to Rule 91 in a 87-rule instrument is a fabricated citation.",
        count=len(bad), fix="correct the reference"))

    # 2. the four traps the audit named must be stated correctly wherever they appear
    traps = [
        ("service gratuity belongs to Rule 44(2)", r"service gratuity",
         lambda s: "Rule 44(2)" in s or "Rule 44" in s, ["Rule 45(1)", "Rule 45"]),
        ("death gratuity carries a 33× cap", r"death gratuity",
         lambda s: "33" in s, ["unbounded table"]),
        ("All India Services exclusion sits at Rule 2(e)", r"All India Services",
         lambda s: "2(e)" in s, ["2(d)", "2(c)"]),
        ("undefined expressions go to the Fundamental Rules, 1922", r"words and expressions",
         lambda s: "1922" in s, ["Supplementary Rules"]),
    ]
    for label, needle, ok, wrongs in traps:
        hits = [s for s in blob_parts if re.search(needle, s, re.I)]
        offenders = [s for s in hits if not ok(s)]
        wrong_hits = [s for s in hits for w in wrongs if w in s and not ok(s)]
        out.append(Finding(
            NAME, "critical" if wrong_hits else "low",
            f"{label}: {len(hits)} mentions, {len(wrong_hits)} that contradict the rule",
            "These are the four citations the v9 audit found wrong; a relapse here is the "
            "single most damaging defect the book could carry.",
            count=len(wrong_hits), fix="rewrite the offending sentence",
            sample=[s[:90] for s in wrong_hits[:3]]))

    # 3. explanation must cite the item's own rule
    off_anchor = []
    for i in items:
        ref = f"Rule {i['rule']}"
        joined = " ".join(i["explanations"])
        if ref not in joined and i["kind"] != "Calculation":
            off_anchor.append(i["id"])
    out.append(Finding(
        NAME, "high" if off_anchor else "low",
        f"{len(off_anchor)} items explain themselves without citing their own anchor rule",
        "An explanation that never names the rule it sits under cannot be checked by a reader.",
        count=len(off_anchor), fix="cite the anchor rule in the explanation", sample=off_anchor[:6]))

    # 4. overclaiming language — only where the book speaks about itself
    front_back = "\n".join(ctx.pages[:5] + ctx.pages[-8:])
    found = []
    for pattern, why in OVERCLAIM:
        for m in re.finditer(pattern, front_back, re.I):
            found.append((m.group(0), why))
    out.append(Finding(
        NAME, "medium" if found else "low",
        f"{len(found)} overclaiming phrases in the front and back matter",
        "A reference work is evidence, not authority; the register should not promise otherwise.",
        count=len(found), fix="soften the phrase", sample=[f[:12] for f, _ in found[:5]]))

    # 5. sub-rule references that no card supports
    subs = Counter(m.group(0) for m in re.finditer(r"Rule \d+\(\d+\)(\([a-z]\))", blob))
    unsupported = [s for s in subs if not any(s in c for _r, c in C.RULES.values())]
    out.append(Finding(
        NAME, "medium" if len(unsupported) > 5 else "low",
        f"{len(unsupported)} lettered sub-rule citations are not echoed by any rule card",
        "A lettered reference the commentary never uses is either a stray from the source "
        "document or an error waiting to be printed.",
        count=len(unsupported), fix="either use it in the card or drop it", sample=unsupported[:6]))
    return out
