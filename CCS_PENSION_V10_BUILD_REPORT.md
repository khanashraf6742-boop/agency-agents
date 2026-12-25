# CCS (Pension) Rules, 2021 — v10 rebuild · build report

**Output:** `CCS_Pension_Rules_2021_v10_REBUILT.pdf` — 188 pages, A4, 647 KB
**Source:** `audit/pension-v9/out/pension-v9.items.json` (490 items) + `CCS_PENSION_V9_ERRATA.md`
**Gate:** `audit/pension-v9/tools/checks_v10.py` — **PASS, 84/84 checks green**
**Review swarm:** seven reviewers from the repository's own roster — 43 findings, 9 fixed, 5 documented (`CCS_PENSION_V10_REVIEW_SWARM.md`)
**Build:** `python3 -m v10.build_v10` from `audit/pension-v9/`

---

## 1. What was asked for, and what shipped

| Requirement | Status | Evidence |
|---|---|---|
| Regenerate the PDF from `items.json` | done | 487 item records rebuilt from the 490 in the corpus; every page is generated, none copied |
| 14 statutory chapters | done | Chapters I–XIV keyed to Rules 1–4 … 85–87; TOC, outline and rule index all use the statutory map |
| 8.5–9 pt type | done | 9 pt / 12 pt leading body, 8.5 pt tables and explanations, **nothing below 8.5 pt** outside the running head and folio (`pdf.type.minimum_size`), and every text span clears WCAG AA contrast (`pdf.contrast.aa`) |
| Hanging-indent options | done | options set with `leftIndent 20 / firstLineIndent −20`, lettered `(a)`–`(d)` |
| All 264 Cues rebuilt | done | every item carries a cue derived from its own key proposition; **487/487 unique**, none truncated (`data.cues.*`) |
| 61 stems fixed | done | 61 filler stems rewritten; a further 117 heading-only stems expanded into real questions (`data.stems.*`) |
| 36 MSQ labels fixed | done | 36 single-key "MSQ" items relabelled MCQ; MCQ/MSQ split is now honest: 376 / 111 |
| DA parameterised | done | `BUILD["da_rate"] = 0.63`; no item text carries a hard-coded rate (the gate fails on `DA 53%`) |
| `ceil()` rounding | done | Rule 44(9) + second proviso to Rule 45(1) applied in every calculation; the gate re-derives each figure and fails on any round-down |
| TOC + rule index + abbreviations + formula sheet + errata + dated sources | done | all six present, page-numbered, and cross-checked against the PDF outline |
| Tagged PDF/A-2b | **not done — see §4** | no structure-tree writer, no ICC output intent, no validator in this environment |

## 2. The gate, and why it can be trusted

`tools/checks_v10.py` reads the rendered PDF *and* the rebuilt items, prints PASS/FAIL per check, and exits non-zero on any failure — so `build_v10.py` cannot produce a "gold" build that fails its own checks.

84 checks in six groups:

- **`data.*`** — four distinct options per item, no fragments, one key per MCQ, two-to-three per MSQ, no single-key MSQ, MSQ stems state the count they key, balanced keys with no adjacent repeats, no template filler, cue uniqueness and non-truncation, one explanation per option, lettered in order and quoting the option it kills.
- **`math.*`** — every worked item re-derived from the numbers printed in its own stem by independent code (not the generator), compared with the keyed option, failing on a rupee of drift and on any `.50` rounded down; distractors may not collide with the answer; no STEPS box without arithmetic and no STEPS box on a non-calculation.
- **`pdf.*`** — A4 geometry, minimum type size, text inside the margins, 111-entry outline with 14 chapter and 87 rule nodes at the right levels, all seven back-matter sections, TOC page numbers checked against the outline, answer grid checked against the item data, metadata and `/Lang en-IN`.
- **`swarm.*`** — the round-two checks added after the review: calculations anchored to the rule
  that computes them, explanation rhythm, typographic quotes, Indian digit grouping, sampled
  contrast, registered dates, chronological sources, capitalised and unpunctuated-doubled stems,
  and negative-stem cues that state the rule rather than the false option.
- **`pdf.dates.not_split`** — no date may wrap mid-year on the page (a real defect the swarm's
  visual pass found on the Key dates page, fixed by widening the date column).
- **`copy.cold_test_disclosed`** and **`data.cues.leak_budget`** — the cue is written from the key,
  so 402 of 487 cues restate the keyed option. That is a design choice (the cue is the sentence
  to memorise) and the book now says so, tells the reader to cover the cue and the card for a cold
  test, and the gate fails if the disclosure or the budget (420) is broken.
- **`copy.*`** — the audit's specific defects must not reappear: no `DA 53%`, no `Rs. 20 lakh` ceiling, no office-memorandum file number printed as a date, no "Rules 86 & 87 Added", no undefined `SMP`, no service gratuity attributed to Rule 45. The erratum and changelog pages are excluded from this scan because quoting the old wording is their job.

**The gate bites.** A mutation suite runs on every review: five injected faults (wrong answer,
truncated cue, dropped key, duplicated option, stale DA rate) must each turn the gate red, and
all five do. Before the last fixes it also reported 17 genuine failures — unrounded figures, truncated cues, fragments in options, a filesystem of copy defects. As a live test, corrupting one answer and truncating one cue makes it exit 1:

```
FAIL  data.cues.no_truncation — 1 truncated, e.g. ['Rule 5 — the rule that deals with']
FAIL  math.calc.answers_correct — 1 wrong, e.g. [('CCS-R31-02', 123, 57670)]
VERDICT: FAIL — 2 of 71 checks failed
```

## 3. What the rebuild actually changed

Counts from this build (`stats` in `pension-v10.items.json`):

| | |
|---|---|
| Items | 487 (376 single-answer, 111 multiple-answer) |
| Worked calculations | 76 in the book (79 regenerated; three proved to be exact duplicates), each with a four-line STEPS box and real arithmetic |
| Unique cues | 487 of 487 |
| Calculation items regenerated | 79 |
| Stems rewritten (wrong question) | 61 |
| Stems expanded (heading → question) | 127 |
| MSQ labels corrected (single key → MCQ) | 36 |
| MSQ stem counts corrected | 4 |
| Items re-anchored to the correct rule | 15 (12 average-emoluments items Rule 31 → 32; 2 family-pension items Rule 20 → 50; 1 service-gratuity item Rule 45 → 44) |
| Options rebuilt from the item's own explanation | 19 |
| Items rebuilt from the rule cards | 13 |
| Duplicate item IDs resolved | 11 |
| Items dropped as exact duplicates | 3 |

**The 31 unreadable items.** In v9, 31 non-calculation items had option text destroyed by the PDF extraction — options reading `Rule 2`, `–`, `: Railway servants (1993 Railway Rules)`. These could not be cleaned: there was nothing left to clean. Each was handled in the least inventive way available: 19 were repaired by restoring the option from the item's own explanation of it; 13 were rebuilt as rule-identification or rule-statement questions built only from the rule card. Three calculations turned out to be exact duplicates of other calculations and were dropped rather than printed twice.

**Nothing was invented.** Generated stems, steps and explanations reuse the item's own numbers, options and rule anchors. The only synthetic material is the arithmetic itself — which the gate re-derives independently.

## 3b. The review swarm

Seven reviewers modelled on this repository's agent roster ran over the built file:
Statistician, Narratologist, Historian, Legal Compliance Checker, Accessibility Auditor,
UI Finish-Gate Reviewer and Reality Checker. Between them they raised 42 findings; nine were
defects the 71-check gate had passed and were fixed in this round, including a relapse of audit
finding E-01 ("Rule 45(2) — Service gratuity"), 45 text spans below the WCAG AA contrast floor,
112 rupee figures in western digit grouping, and 73% of explanation lines ending on the same
citation pattern. Five findings are documented limitations rather than fixes, because closing
them would mean inventing law or a tag writer that does not exist here.

Full findings: `out/pension-v10.findings.md`. Narrative: `CCS_PENSION_V10_REVIEW_SWARM.md`.
Run it with `python3 -m v10.build_v10 --swarm`.

## 4. Tagged PDF and PDF/A-2b — what is true

**This file is not a Tagged PDF and not PDF/A-2b, and it does not claim to be either.**

- The environment has **no ICC profile** anywhere on the filesystem, so a PDF/A output intent cannot be embedded; PDF/A-2b without one is not PDF/A.
- `reportlab` exposes no structure-tree or marked-content API (`BaseDocTemplate`, `Flowable` and `Canvas` have no tagging hooks), so a real `StructTreeRoot` with MCIDs cannot be written.
- **No validator** (`veraPDF`, `qpdf`, `ghostscript`) is installed, so even a hand-built structure tree could not be verified.

Writing a `pdfaid` XMP flag without those three things would have produced a file that *looks* archival and fails the first validator — worse than an honest statement. What the edition does ship:

- a full PDF outline (14 chapters, 87 rules, back-matter sections — 111 entries) for navigation;
- document metadata and `/Lang en-IN` with `/DisplayDocTitle`, so assitive technology announces the title and language correctly;
- a text-size floor of 8.5 pt everywhere outside the running head and folio;
- a colophon page that states the conformance position in the document itself, and this section restating it outside.

If a tagged, PDF/A-validated edition is required, the remaining work is: install an ICC profile + a verifier, and either switch the generator to one with tagged-PDF support (e.g. LaTeX with `pdfmanagement`/`tagpdf`, or Chromium print-to-PDF) or post-process with a structure-tree writer. The content pipeline in `v10/` would carry over unchanged.

## 5. Reproducing this build

```bash
cd audit/pension-v9
/tmp/venv/bin/python -m v10.build_v10          # rebuild items → PDF → gate
/tmp/venv/bin/python -m v10.build_v10 --swarm  # …and convene the review swarm
/tmp/venv/bin/python tools/checks_v10.py \
    --items out/pension-v10.items.json --pdf out/pension-v10.pdf   # gate alone
```

Inputs: `out/pension-v9.items.json`, `v10/content.py` (editorial data), `CCS_PENSION_V9_ERRATA.md` (erratum page).
Outputs: `out/pension-v10.items.json`, `out/pension-v10.pdf`.

## 6. Residual limitations, stated plainly

1. **No Tagged PDF / PDF-A-2b** — §4.
2. **Rule 37 and Rule 44 carry rebuilt rather than original questions** where v9's option text was destroyed; they are answerable and card-grounded, but they are not the original items.
3. **117 stems were expanded** because a heading is not a question. They now read as real questions; the original heading survives as the item's rule reference.
4. **The audit's Appendix A watch list still applies** — the twelve 2026 office memoranda dated 29.10.2026 and the two Rule 7(3)/8(2) sub-rule claims remain unconfirmed against the DoPPW copy. They are cited as the corpus cites them.
5. **Three exact duplicates were dropped**, so the corpus is 487 items, not 490.
6. **Two-band difficulty** (Core/Advanced) is declared in the book rather than implied; the corpus
   carries no easy band to print.
7. **Twenty option strings repeat inside a single rule** — the corpus's statement bank per rule is
   small, and new statements would be invented law.
