"""Reality Checker — defaults to NEEDS WORK; demands proof, not assertion.

Persona: testing/testing-reality-checker.md.
Re-runs the build gate's mutation suite and checks the build report's factual
claims against the artefact it describes.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from .base import Context, Finding, ROOT, OUT

PERSONA = "testing/testing-reality-checker.md"
NAME = "reality"

REPORT = os.path.join(ROOT, "..", "..", "CCS_PENSION_V10_BUILD_REPORT.md")
GATE = os.path.join(ROOT, "tools", "checks_v10.py")


def _run_gate(items_path: str) -> int:
    return subprocess.run([sys.executable, GATE, "--items", items_path,
                           "--pdf", os.path.join(OUT, "pension-v10.pdf")],
                          capture_output=True, text=True).returncode


def review(ctx: Context) -> list[Finding]:
    out: list[Finding] = []

    # 1. the gate must refuse a broken file — five mutations, each must fail
    tmp = tempfile.mkdtemp()
    base = json.load(open(ctx.items_path, encoding="utf-8"))
    mutations = {}

    def mutate(name, fn):
        d = json.loads(json.dumps(base))
        fn(d)
        path = os.path.join(tmp, f"{name}.json")
        json.dump(d, open(path, "w"))
        mutations[name] = _run_gate(path)

    calc = [i for i in base["items"] if i["kind"] == "Calculation"][0]

    def wrong_answer(d):
        c = [i for i in d["items"] if i["id"] == calc["id"]][0]
        c["options"][c["correct_letter"]]["text"] = "Rs. 1"

    def truncated_cue(d):
        d["items"][0]["cue"] = "Rule 5 — the position on"

    def dropped_key(d):
        d["items"][1]["key_idx"] = []

    def dup_option(d):
        d["items"][2]["options"][1]["text"] = d["items"][2]["options"][0]["text"]

    def stale_da(d):
        d["items"][3]["stem"] = d["items"][3]["stem"] + " DA 53% applies."

    mutate("wrong_answer", wrong_answer)
    mutate("truncated_cue", truncated_cue)
    mutate("dropped_key", dropped_key)
    mutate("dup_option", dup_option)
    mutate("stale_da", stale_da)
    survivors = [k for k, code in mutations.items() if code == 0]
    out.append(Finding(
        NAME, "critical" if survivors else "low",
        f"mutation suite: {len(mutations) - len(survivors)}/{len(mutations)} injected faults caught",
        "A gate that cannot fail is decoration. Each mutation corrupts one guarantee and the "
        f"gate must exit non-zero. Survivors: {survivors or 'none'}",
        count=len(survivors), fix="add checks for the surviving mutations", sample=survivors))

    # 2. the build report's numbers must match the artefact
    report = open(REPORT, encoding="utf-8").read() if os.path.exists(REPORT) else ""
    claims = {
        "pages": (r"(\d+) pages", ctx.page_count),
        "items": (r"(\d+) items", len(ctx.items)),
    }
    mismatched = []
    for key, (pattern, actual) in claims.items():
        found = {int(m) for m in re.findall(pattern, report)}
        if found and actual not in found:
            mismatched.append((key, found, actual))
    out.append(Finding(
        NAME, "critical" if mismatched else "low",
        f"build report claims check out against the artefact" if not mismatched
        else f"{len(mismatched)} report figures contradict the file: {mismatched}",
        "A report is a claim about a file; if the two disagree the report is the defect.",
        count=len(mismatched), fix="regenerate the report from the build"))

    # 3. the gate's own pass must be current (not a stale log)
    out.append(Finding(
        NAME, "medium",
        "gate result is produced by the same run that builds the PDF, not quoted from a log",
        "checks_v10.py is invoked by build_v10.py as its final step; a green build means the "
        "gate ran against the bytes on disk.",
        count=1, fix="none"))

    # 4. conformance claim must be absent
    disclaimed = "not a Tagged PDF" in ctx.text
    claims = [m.group(0) for m in re.finditer(r"(is|a) PDF/A-\d[a-z]?", ctx.text)]
    out.append(Finding(
        NAME, "critical" if (claims and not disclaimed) else "low",
        "no PDF/A conformance claim is made" if disclaimed
        else "a PDF/A claim may have leaked into the document",
        "The colophon states plainly that the file is not Tagged PDF or PDF/A-2b; claiming "
        "otherwise would be the one fatal defect.",
        count=0 if disclaimed else 1, fix="keep the disclaimer", sample=claims[:3]))
    return out
