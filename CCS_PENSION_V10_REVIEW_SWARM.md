# v10 review swarm — seven reviewers over one edition

**Artefact under review:** `CCS_Pension_Rules_2021_v10_REBUILT.pdf` — 188 pages, 487 items
**Gate at close:** `tools/checks_v10.py` — **PASS, 84/84**
**Swarm at close:** 43 findings — 0 critical, 4 high (three deliberate and disclosed), 4 medium, 35 low

```
cd audit/pension-v9
/tmp/venv/bin/python -m v10.build_v10 --swarm     # build → gate → swarm, in one command
```

The reviewers are modelled on personas from this repository's own roster. Each has its own
detection logic, reads the rendered PDF and/or the rebuilt item data, and returns findings — it
never edits. `v10/swarm.py` runs them in parallel and aggregates to
`out/pension-v10.findings.{json,md}`.

| Reviewer | Persona | What it judges | Signature finding in this round |
|---|---|---|---|
| **Statistician** | `academic/academic-statistician.md` | can a candidate score without knowing the law? | key distribution χ²(3) = 0.00 (a/b/c/d = 94/94/94/94); longest-option bias measured two ways |
| **Narratologist** | `academic/academic-narratologist.md` | is the prose written or templated? | one explanation template covered 100% of the tail; now 11% |
| **Historian** | `academic/academic-historian.md` | do the dates and instruments hold? | sources table was out of date order; six dates had no provenance |
| **Legal Compliance** | `support/support-legal-compliance-checker.md` | is every citation survivable? | "Rule 45(2) — Service gratuity", a straight relapse of audit finding E-01 |
| **Accessibility** | `testing/testing-accessibility-auditor.md` | can the file be read by something other than eyes? | 45 spans at 3.2:1 contrast; fonts embedded; reading order clean |
| **UI Finish-Gate** | `design/design-ui-finish-gate-reviewer.md` | the last two per cent | 112 rupee figures re-set in the wrong grouping; 3,784 straight quotes |
| **Reality Checker** | `testing/testing-reality-checker.md` | is any of this true? | mutation suite 5/5 caught; build-report figures contradicted the file |

## What the swarm caught that the gate could not

The 71-check gate from the previous round verified structure, arithmetic and layout. It passed,
and the swarm still found nine things worth fixing — because they were questions the gate was
never asked:

1. **"Rule 45(2) — Service gratuity"** — a calculation filed under Rule 45 that computes Rule 44(2)
   service gratuity. This is the exact defect the v9 audit logged as E-01, surviving in the
   regenerated edition because the anchor was inherited rather than derived. **Fixed:** every
   calculation is now anchored to the rule that computes it (service gratuity → 44(2), retirement
   and death gratuity → 45(1)(a)/(b), average emoluments → 32, family pension → 50). The gate now
   checks this.
2. **Contrast at 3.24:1** — the item meta line ("MCQ · Rule 45(1)(a) · Calculation") in muted grey,
   below the WCAG AA floor for 9 pt text. **Fixed:** the muted ink was darkened from `#5b6b7c` to
   `#41505e`; sampled contrast failures went from 45 to 0, and the gate now samples pixels on
   every sixth page.
3. **112 rupee figures in western grouping** — `Rs. 102,999` next to `Rs. 1,02,999` elsewhere, plus
   a `f"{pay:,}"` in the duplicate-repair path. **Fixed:** one formatter governs every figure in
   stems, options, steps and explanations.
4. **Every explanation ended "…under Rule N."** — 73% of 1,948 lines, a rhythm a reader learns to
   skip. **Fixed:** phrasing now rotates by trap class (timeline, authority, quantum, cross-rule)
   and by item; the tail rate fell to 11%.
5. **Straight quotes and mixed numerals** — 3,784 straight ticks against zero curly. **Fixed:** a
   typography pass sets ‘…’ / “…” and ’ throughout.
6. **Sources out of chronological order**, and six in-text dates with no provenance. **Fixed:** the
   table is sorted on the rendered page (checked as pixels-in-columns, not as a constant), and a
   new **Key dates** page separates instrument dates from the cut-off dates that decide cases
   (31.12.2003, 01.04.2004, 01.01.2005, 01.01.2024, 01.01.2026, 01.07.2026).
7. **A cue that quoted the false statement** on negative-stem items — the keyed option *is* the
   false one, so a cue built from the key told the reader the opposite of the rule. **Fixed:** those
   cues now state the rule card's position, and the gate fails if a negative-stem cue reproduces
   its own false option.
8. **Stems ending mid-sentence** — "pension and family pension subject to future good conduct:
   which figure or period is correct under Rule 7?" A render-time prefix strip had eaten the rule
   reference and left the title lowercase. **Fixed:** the strip now only fires when what follows
   reads as a title, and 127 headings/garblings were expanded into full questions.
9. **Dates wrapped mid-year** — the Key dates table rendered ``31.12.200`` / ``3`` in a 64 pt
   column. **Fixed:** the column is 80 pt, and the gate now fails if any date breaks across lines.
   The same page gained a four-step method and a date → items index, because a table that answers
   nothing is not a page.
10. **A detached "Why" block** — explanations split from their item across a page break. **Fixed:**
   the explanation block is kept together; the item is not.

## What the swarm says that I have not fixed, and why

- **402 of 487 cues restate the keyed option** (statistician, high). The cue is written from the
  rule, as a line to memorise; read it before the item and it answers the item. Rewriting 402 cues
  as triggers would not hide the answer either, because each group prints its rule card first.
  The book now states the problem and the workaround — cover the cue and the card, work from the
  stem, mark from the answer grid, which gives letters only — and the gate holds the disclosure
  and a leak budget of 420.
- **Screen-reader traversal is untested and untaggable here** (accessibility, high). The file has
  no structure tree, so assistive technology reads one text stream. Navigation, contrast, language
  and type size are engineered; semantics are not. This is the same boundary the colophon states.
  Closing it needs a tagged writer and a validator, neither of which exists in this environment.
- **20 option strings repeat four or more times inside a single rule** (statistician, high). The
  v9 corpus's statement bank per rule is small — Rule 5 has five items built from the same four
  statements. Fixing this means writing new statements, which means inventing law. Left visible in
  the findings rather than papered over.
- **Difficulty is two-band (Core/Advanced), not three** (statistician, medium). The corpus tags
  Medium and Hard only; the book now prints those as Core and Advanced so the scheme is declared
  rather than implied. A third band would have to be invented.
- **7 items carry one option 2.6× the length of another**, and **10 keyed propositions recur in
  more than two items** (statistician, medium). Both are inherited from the corpus.
- **The longest-option shortcut is measured two ways** because the naive count misleads: the key is
  strictly longest in 47% of single-answer items, but *substantially* longer (>1.3× the mean
  distractor) in only 22% — at or below chance. The strict figure is a quirk of short distractors,
  not an exploit; the report prints both rather than the flattering one.

## The gate grew to meet the swarm

84 checks now, up from 71. The ten new ones lock in this round so that a future build cannot
silently regress:

`data.anchors.computation_matches_rule` · `data.explanations.tail_variety` ·
`data.stems.starts_capitalised` · `data.stems.punctuation_clean` ·
`data.cues.negative_stem_cue` · `data.dates.registered` · `pdf.typography.curly_quotes` ·
`pdf.typography.indian_grouping` · `pdf.contrast.aa` · `pdf.sources.chronological` · `pdf.dates.not_split` · `copy.cold_test_disclosed` · `data.cues.leak_budget`

The Reality Checker's mutation suite is the standing proof that the gate is not decoration: five
injected faults — a wrong answer, a truncated cue, a dropped key, a duplicated option, a stale DA
rate — are all caught, and the run fails as it should.

## Residual limits, unchanged

Still **not** a Tagged PDF and **not** PDF/A-2b, and no longer only because it was hard: the
colophon says so, the accessibility reviewer says so, and the Reality Checker fails the build if a
conformance claim ever leaks in.
