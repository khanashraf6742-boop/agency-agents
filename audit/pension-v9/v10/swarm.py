#!/usr/bin/env python3
"""Run the review swarm: eight reviewers in parallel over one built edition.

    python3 -m v10.swarm            # review the current build
    python3 -m v10.swarm --strict   # exit non-zero if anything HIGH or CRITICAL remains

Each reviewer is modelled on a persona from this repository's own roster, has
its own detection logic, and reports findings — it never fixes. The aggregate is
written to out/pension-v10.findings.{json,md}.
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, ROOT)

from v10.review.base import Context, Finding, write_report  # noqa: E402

REVIEWERS = ["legal", "statistician", "narratologist", "historian",
             "accessibility", "finish_gate", "reality"]

SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}

# Findings that have been triaged and accepted, with the reason. --strict fails
# on any critical, and on any high that is not on this list.
ACCEPTED = {
    "not tested: screen-reader traversal":
        "no structure-tree writer or validator in this environment; the colophon says so",
    "option strings appear four or more times inside the same rule":
        "the corpus's statement bank per rule is small; new statements would be invented law",
    "cues restate the keyed option":
        "the cue is the sentence to memorise, written from the rule; How to use this book tells "
        "the reader to cover it and the card for a cold test, and the answer grid gives letters only",
}


def acceptance(f: Finding) -> str:
    for prefix, reason in ACCEPTED.items():
        if f.title.startswith(prefix) or prefix in f.title:
            return reason
    return ""
SEV_MARK = {"critical": "CRIT", "high": "HIGH", "medium": "MED ", "low": "low "}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", default=None)
    ap.add_argument("--pdf", default=None)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--only", default=None, help="comma-separated reviewer names")
    args = ap.parse_args(argv)

    t0 = time.time()
    print("convening the swarm…", flush=True)
    ctx = Context(args.items, args.pdf)

    names = [n for n in REVIEWERS if not args.only or n in args.only.split(",")]
    mods = {n: importlib.import_module(f"v10.review.{n}") for n in names}

    def run(name: str) -> list[Finding]:
        mod = mods[name]
        try:
            return mod.review(ctx)
        except Exception as exc:  # a crashing reviewer is a finding, not a silence
            return [Finding(name, "high", f"reviewer crashed: {exc!r}",
                            "The review did not complete, so its area is unaudited.", 1,
                            "fix the reviewer")]

    findings: list[Finding] = []
    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        for result in pool.map(run, names):
            findings.extend(result)

    findings.sort(key=lambda f: (SEV_ORDER[f.severity], f.reviewer))

    print()
    for f in findings:
        print(f"{SEV_MARK[f.severity]}  {f.reviewer:14s} {f.title}")
        if f.severity in ("critical", "high") and f.fix:
            print(f"      → {f.fix}")

    counts = {s: sum(1 for f in findings if f.severity == s) for s in SEV_ORDER}
    open_high = [f for f in findings if f.severity in ("critical", "high") and not acceptance(f)]
    accepted = [f for f in findings if f.severity in ("critical", "high") and acceptance(f)]
    if accepted:
        print("\naccepted (triaged, not fixed):")
        for f in accepted:
            print(f"  · {f.reviewer}: {f.title[:70]} — {acceptance(f)}")
    print("\n" + "=" * 74)
    print("  ".join(f"{s}: {counts[s]}" for s in SEV_ORDER))
    print(f"  open critical/high: {len(open_high)}   accepted: {len(accepted)}")
    print(f"  {len(findings)} findings from {len(names)} reviewers in {time.time() - t0:.1f}s")
    print("=" * 74)

    out_json = os.path.join(ROOT, "out", "pension-v10.findings.json")
    write_report(findings, out_json)
    out_md = os.path.join(ROOT, "out", "pension-v10.findings.md")
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("# v10 review swarm — findings\n\n")
        fh.write(f"{len(findings)} findings from {len(names)} reviewers.\n\n")
        for f in findings:
            fh.write(f"## [{f.severity.upper()}] {f.reviewer} — {f.title}\n\n")
            fh.write(f"{f.evidence}\n\n")
            if f.fix:
                fh.write(f"**Action:** {f.fix}\n\n")
            for s in f.sample[:8]:
                fh.write(f"- `{s}`\n")
            fh.write("\n")
    print(f"written: {out_json}\n         {out_md}")

    if args.strict and open_high:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
