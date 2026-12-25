# CCS (Pension) Rules, 2021 — v9 "Gold Master" · Granular Audit

**File audited:** `CCS_Pension_Rules_2021_v9_Gold_Master_Landscape.pdf`
**SHA-256:** `ccc8de498c4190ddef005c7708d6bc14a276a6920f91a4dc95ed27067d66fce4` · 411,527 bytes · 94 pages · A4 landscape (841.89 × 595.28 pt) · PDF 1.4 · ReportLab · created `2026-12-25 17:30:41 UTC`
**Corpus:** 490 study items on G.S.R. 868(E) (CCS (Pension) Rules, 2021) + amendments to 2026
**Audit date:** 25 December 2026
**Audit build produced:** `CCS_Pension_Rules_2021_v9_AUDITED.pdf` (same text, add bookmarks/metadata/page labels)
**Reproduced by:** `audit/pension-v9/tools/{extract,checks,patch}.py` — every figure below is machine-derived from the PDF

---

## 0. Verdict in one page

This is a **strong content skeleton wrapped in a failing production layer**. The corpus is real, the numbers are mostly right, the answer-key balance is genuinely excellent — and yet the file cannot be handed to a paying aspirant as a "Gold Master", because:

1. **54% of all Cue boxes are cut mid-sentence or mid-word** (264 of 490). In the calculation chapters it is 100% (Emoluments 23/23) and 93% (Amount of Pension 25/27). The single most-used element of the book — the takeaway line — is truncated in more than half of its instances.
2. **Body type is 6.4 pt** (min 6.1 pt) with 1.28 leading. That is below the floor for A4 print, below the floor for comfortable screen reading, and it is self-inflicted: a 62 mm decorative notes column eats 22.4% of every page while the actual text is shrunk to fit.
3. **72% of the 1,960 option explanations are one of 16 generic sentences**; 78% of items explain the correct answer with nothing more than "matches Rule N". The cover simultaneously advertises `FALLBACK RATIONALES — 0`.
4. **The chapter architecture is invented.** The Rules have 14 chapters and 87 rules; the book prints **10** sections with four non-statutory titles, splits official Chapters III, V and VII across sections, and drops Rule 20 (qualifying service) and Rule 52 (dearness relief) into "Family Pension".
5. **Two headline legal citations are wrong in the very table that exists to prevent citation errors**: the cover attributes *service gratuity* to Rule 45(1) when it is Rule 44(2), and prints the file number `28/03/2024` as if it were an OM date (the OM is dated 30.05.2024).
6. **PDF production is empty**: no bookmarks, no page labels, no TOC, no links, no language, no tag tree, no embedded fonts, `Title = "(anonymous)"`, `Author = "(anonymous)"`.

**Score:** content ≈ B−, citation hygiene ≈ D, editorial finish ≈ F, typography ≈ D, PDF engineering ≈ F.
**Overall: C− — a promising v9 draft that needs one disciplined rebuild, not more items.**

> **See it, not just read it:** `ccs-pension-v9-defect-map-p2.png` and `ccs-pension-v9-defect-map-p6.png` annotate two real pages with the numbered defects below.

The corpus is worth saving. Most of what follows is cheap to fix once the document is generated from structured data instead of hand-assembled layout code.

---

## 1. Method (so the numbers can be challenged)

| Step | What was done |
|---|---|
| Extraction | `tools/extract.py` parsed the PDF text into 490 structured records (id, page, rule, form, difficulty, stem, 4 options, key, rationale, cue, source tag). **0 items failed structural parsing** — the corpus is machine-readable, which is the single best thing about this file. |
| Verification of law | Rule text and notification numbers checked against the Gazette notification G.S.R. 868(E) (20.12.2021), the CCS (Pension) Amendment Rules 2022 G.S.R. 770(E) (07.10.2022), the 2025 amendment G.S.R. 340(E) (22.05.2025), DoPPW O.M. No. 28/03/2024-P&PW(B)/Gratuity/9559 dated 30.05.2024, and the DoE DA order O.M. No. 1/2(i)/2026-E.II(B) dated 29.10.2026. |
| Corpus statistics | `tools/checks.py` → `out/pension-v9.metrics.json`, `out/pension-v9.issues.csv`, `out/pension-v9.cue_worklist.csv`, `out/pension-v9.calc_errors.csv`. |
| Typography | Font-size census by character count, line-pitch measurement, block geometry, margin measurement via PyMuPDF block boxes. |
| Arithmetic | Every `Calculation` item re-computed from its own STEPS box (rate × multiple, emoluments × 1.53, six-monthly conversions, ₹25 L cap, Rule 45 rounding proviso). |

Everything is reproducible:

```bash
python tools/extract.py <source.pdf> /tmp/items.json
python tools/checks.py /tmp/items.json <source.pdf> --out out
python tools/patch.py <source.pdf> /tmp/items.json ../../CCS_Pension_Rules_2021_v9_AUDITED.pdf
```

---

## 2. What the file gets right (verified, not assumed)

I attacked the cover's claims as marketing. Several of them survive.

| Cover claim | Verification | Verdict |
|---|---|---|
| `490 VERIFIED ITEMS (339 MCQ · 151 MSQ)` | 490 items parsed; 339 MCQ + 151 MSQ | ✅ **exact** |
| `87 / 87 OFFICIAL RULES` | Rules 1–87 each carry ≥ 2 items; none missing | ✅ nominal coverage complete |
| `16 / 16 2026 DoPPW OMs` | Appendix lists exactly 16 distinct OMs (8 × `1/39/2026…E-12002(1)–(8)`, 2 × `4/37/2026…(2)/(4)`, 4 × `12/16/2026…E-11922/1–4`, `44013/2/2010-Coord`, `57/05/2021…Compassionate/10593`) | ✅ internally consistent |
| `82 / 82 STEPWISE MATH (4-Line STEPS Boxes)` | 82 items carry a STEPS box; **all 82** contain Step 1→Step 4 | ✅ exact |
| `MCQ KEY BALANCE 85/85/85/84` | a = 85, b = 85, c = 85, d = 84; χ² = 0.00 (df = 3) | ✅ **excellent** — better than most commercial banks |
| Section counts (28/58/102/23/59/27/47/26/64/56) | Sum = 490, matches the item census exactly | ✅ |
| Rule 3 defines 26 terms (a)–(z), (z) = Treasury, PDA includes RBI-selected banks / Post Office / Treasury / Accounts Officer | Gazette text confirms all three | ✅ |
| Rule 8: Secretary / C&AG power, appeal u/r 8(6A) | G.S.R. 770(E) 07.10.2022 substituted 8(1) and inserted 8(6A) exactly as described | ✅ |
| ₹25 lakh gratuity ceiling | O.M. No. 28/03/2024-P&PW(B)/Gratuity/9559 dt 30.05.2024, w.e.f. 01.01.2024 | ✅ (amount right; see E-04 for the date error) |
| Death-gratuity multiples 2/6/12/20×, ½ per six-monthly, 33× cap; retirement gratuity ¼ per six-monthly, 16½× cap | Matches Rule 45(1)(a), (1)(b) | ✅ inside the body items |
| Pension 50% of emoluments/average emoluments, min ₹9,000, max ₹1,25,000 | Matches Rule 44(1) | ✅ |
| Additional-pension ladder 20/30/40/50/100% at 80/85/90/95/100 | Matches Rule 44 | ✅ |
| Rule 43 = voluntary retirement at 20 years, old Rule 48-A | Matches official Ch. VI | ✅ |

Also genuinely good: the **appendix table on p. 94** is the best page in the file — one line per instrument, with the amending provision and the date. And the **structural parseability** of the corpus (a regex can recover every item cleanly) means the content can be re-typeset, re-exported to Anki, or turned into a quiz app without re-keying.

---

## 3. Blocking defects (P0) — fix before this file is sold or printed

### P0-1 · 264 truncated Cues (54%)
`Cue:` is the takeaway line a reader actually memorises. It is chopped by a character cap:

```
CCS-R7-01  … subject to the Rs. 9,0  [Src: Rule 7 …
CCS-R8-01  … Under the Oct 2022 Amendment, Presi | G.S.R. 770(E) …
CCS-R3-01  … listing Post Offices and RBI-selected Banks a  [Src: Rule 3 …
```

The damage is not random — it is concentrated exactly where precision matters:

| Printed section | Items | Truncated | % |
|---|---|---|---|
| Ch. I Preliminary | 28 | 12 | 43% |
| Ch. II General Conditions | 58 | 31 | 53% |
| Ch. III Qualifying Service | 102 | 79 | 77% |
| **Ch. IV Emoluments** | 23 | **23** | **100%** |
| Ch. V Classes of Pensions | 59 | 30 | 51% |
| **Ch. VI Amount of Pension** | 27 | **25** | **93%** |
| Ch. VII Gratuity | 47 | 4 | 9% |
| Ch. VIII Family Pension | 26 | 6 | 23% |
| Ch. IX Determination & Auth | 64 | 40 | 62% |
| Ch. X Family Pension Process | 56 | 14 | 25% |

**Fix:** remove the character cap; generate the Cue from the same structured record as the item; add a build gate that rejects any Cue shorter than 120 characters or not ending in terminal punctuation. `out/pension-v9.cue_worklist.csv` lists all 264 with page, rule and the dangling tail, so the repair can be worked top-down.

### P0-2 · 6.4 pt body type, and the reason for it
Measured: 192,170 characters at 6.4 pt, 139,754 at 6.2 pt, 113,592 at 7.0 pt; minimum 6.1 pt; median line pitch 8.2 pt (1.28 leading). For comparison, a printed exam guide is normally 9–10 pt; even dense competitive-exam compendiums stay ≥ 8 pt.

The space went here: a **62.1 × 187.0 mm** "NOTES / WORKING / REVISION" panel, identical on every page, occupying **22.4% of page width** and printing the same 12 ruled lines 93 times.

**The type size problem is actually a redundancy problem.** With measured values (5,545 chars/page, 572 pt text column, 87.5 pt median item height):

| Change | Effect |
|---|---|
| Drop the notes column (+37% text width) | 5.3 → ~8 items/page at the same size |
| Dedupe Cues (335 duplicate instances) + collapse 16 stock rationales into a legend (−30% text) | 521k → ~365k characters |
| Recomputing capacity ≈ 7,600 × (6.4/s)² chars/page | **the same 94 pages then carry ≈ 9 pt type** |

For an 8 pt edition the book shrinks to ~75 pages. There is no need to trade legibility for page count — the page count is being spent on repetition.

### P0-3 · The chapter architecture does not exist in law
CCS (Pension) Rules, 2021 = **14 chapters, 87 rules**. The book prints **10** sections, four with titles that appear nowhere in the notification:

| Printed section (p.) | Rules inside | What those rules actually are |
|---|---|---|
| I Preliminary (2) | 1–4 | ✅ Ch. I |
| II General Conditions (6) | 5–10 | ✅ Ch. II |
| III Qualifying Service (16) | 11–30 **+ 37** | Ch. III — but Rule 37 (absorption) belongs to Ch. V |
| IV Emoluments (33) | 31–32 | ✅ Ch. IV |
| V Classes of Pensions (38) | 33–41 **+ 42–43** | Ch. V + Ch. VI *Premature and voluntary retirement* |
| VI "Amount of Pension" (49) | **44 only** | Ch. VII starts at 44 — the chapter is cut in half |
| VII "Gratuity" (56) | 45–49 | …the other half of Ch. VII |
| VIII "Family Pension" (67) | **20**, 50–51, **52** | Rule 20 = qualifying service (Ch. III); Rule 52 = dearness relief (Ch. IX) |
| IX "Determination & Auth" (72) | 53–70 | ✅ Ch. X |
| X "Family Pension Process" (83) | 71–87 | Ch. XI + XII + XIII + XIV welded together |

Official chapters split across printed sections: **III, V, VII**. Printed sections holding rules from more than one official chapter: **III, V, VIII, X**.

Consequence: an aspirant who memorises "Chapter VII = Gratuity" has learned a false fact about a statute whose chapter numbers are examinable, and Rule 52 (dearness relief) is filed under family pension.

### P0-4 · Two wrong citations in the anti-error table
The cover's "EXAMINER'S TWIN-TRAP MATRIX" is the one table whose entire purpose is citation accuracy. Two of its eight rows are wrong:

| Row | Printed | Correct |
|---|---|---|
| Service gratuity | "**Rule 45(1)** vs. 45(1)(b) — Service Gratuity (<10 yrs QS): 1/2 emoluments × SMP" | **Rule 44(2)**. Rule 45(1)(a) is *retirement* gratuity (¼ per six-monthly, 16½× max); Rule 44(2) is service gratuity (½ per six-monthly). The body of the book states this correctly (CCS-R44-01) — the cover contradicts its own body. |
| Gratuity ceiling instrument | "**O.M. 28/03/2024** (Rs. 25L)" | O.M. **No. 28/03/2024-P&PW(B)/Gratuity/9559 dated 30.05.2024**, w.e.f. 01.01.2024. `28/03/2024` is the file number, printed as a date — 59 occurrences in the file. The appendix (p. 94) gets it right; the cover does not. |

### P0-5 · Cover masthead leads with the wrong instrument
Subtitle: `G.S.R. 770(E) · G.S.R. 410(E) · O.M. 28/03/2024 (Rs. 25L) · G.S.R. 340(E) · G.S.R. 775(E)`.
G.S.R. 770(E) is the **2022 amendment**. The parent notification — G.S.R. 868(E), 20.12.2021 — appears only in the footer. The masthead also gives no dates, no labels, and no ordering, so the reader cannot tell parent law from amendment. (868(E), 20.12.2021 → 770(E), 07.10.2022 → 410(E), 16.07.2024 → 340(E), 22.05.2025 → 775(E), Sept 2026.)

### P0-6 · The PDF is a picture of a document, not a document
| Property | Value | Needed |
|---|---|---|
| Outline / bookmarks | **0** | 3-branch tree (see `CCS_Pension_Rules_2021_v9_AUDITED.pdf`: 116 entries) |
| Page labels | **none** | decimal 1–94 |
| Internal links | **0** | rule index → page |
| Tag tree / `MarkInfo` | **absent** | tagged PDF for accessibility, screen readers, reflow |
| `/Lang` | **absent** | `en-IN` |
| Fonts | Helvetica, Helvetica-Bold, Helvetica-Oblique — **base-14, not embedded** | embed subsets; PDF/A-2b |
| `Title` / `Author` / `Subject` | `(anonymous)` / `(anonymous)` / `(unspecified)` | real metadata + XMP |

---

## 4. Verified legal errata (P1)

Each row is checked against the primary instrument named in the last column. Full wording, affected item IDs and replacement text: **`CCS_PENSION_V9_ERRATA.md`**.

| # | Where | As printed | Should read | Authority |
|---|---|---|---|---|
| E-01 | Cover, twin-trap row 2 | Service gratuity under Rule **45(1)** | Rule **44(2)** | G.S.R. 868(E), R. 44(2) |
| E-02 | Cover, twin-trap row 2 | Death gratuity "(20+y) **1/2×SMP**"; cap ₹25 L | ½ of emoluments **for every completed six-monthly period, subject to a maximum of 33 times emoluments**, within the ₹25 L ceiling | R. 45(1)(b)(v) |
| E-03 | Cover masthead | Leads with `G.S.R. 770(E)` | Lead with `G.S.R. 868(E), 20.12.2021`; list amendments with dates | Gazette |
| E-04 | Cover + 59 places | `O.M. 28/03/2024 (Rs. 25L)` | `O.M. No. 28/03/2024-P&PW(B)/Gratuity/9559 dated 30.05.2024 (w.e.f. 01.01.2024)` | DoPPW O.M. |
| E-05 | Cover + appendix | `OFFICIAL RULES (Rules 86 & 87 Added)`; `Rule 86 (Added in v9)` | Rules 85–87 are original Chapter XIV (interpretation / relaxation / repeal). Say "first covered in v9", not "added" | R. 85–87 |
| E-06 | All 490 items | 10 invented sections | 14 statutory chapters (see P0-3) | R. 1–87 |
| E-07 | CCS-R2-16, CCS-R2-17 | AIS exclusion is `Rule 2(d)` | `Rule 2(e)` — 2(a) railway, (b) casual/daily-rated, (c) contingencies, **(d) CPF, (e) All India Services**, (f) locally recruited abroad, (g) contract, (h) Constitution-regulated | R. 2 |
| E-08 | CCS-R3-03, -06, -09, -11, -12 | `Rule 3(2): Fundamental Rules (FRs) / Supplementary Rules (SRs)` treated as the true statement | Rule 3(2) refers to the **Fundamental Rules, 1922 only** — no reference to Supplementary Rules, and the year matters | R. 3(2) |
| E-09 | All 68 calculation examples | `DA 53%` | DA is **60% w.e.f. 01.01.2026** and **63% w.e.f. 01.07.2026**; 53% is the July-2024 rate. Parameterise DA and print the assumption in every STEPS box | DoE O.M. 1/2(i)/2026-E.II(B), 29.10.2026 |
| E-10 | 20 Rule 45 calc items; 10 round **down** | ₹1 deviations on exact `.50` products (e.g. R45-03: 103,581 × 6.5 = 673,276.50 printed as 673,276) | Rule 45, second proviso: "shall be rounded off to **the next higher rupee**" → ₹6,73,277. Round-half-up in 10, round-half-down in 10 — a `round()` vs `ceil()` bug | R. 45 proviso 2 |
| E-11 | Cover | `MCQ KEY BALANCE — Max Streak = 1` | Longest run of identical consecutive MCQ keys = **2** (CCS-R3-09 key (b) → CCS-R2-12 key (b)). The distribution itself is excellent; the metric is over-claimed by one | corpus |
| E-12 | Cover | `FALLBACK RATIONALES (Down from 168 in v8) 0` | **1,418 of 1,960** option explanations (72%) are one of 16 generic sentences; **77%** of items have ≥ 3 of them; **78%** of items explain the key with a bare "matches Rule N" | corpus |

Nothing in the corpus required a *value* correction — the rates, ceilings, slab multiples and percentage ladders I recomputed are right. The errors are in **citation plumbing and rounding**, which is exactly the class of error a v10 build gate can eliminate.

---

## 5. Exam-design and psychometric audit

**Strong:** key balance (85/85/85/84, χ² = 0.00); no answer-leak (a correct option is quoted verbatim in the Cue in only 1 of 490 items); the stem-claims-N vs key-count consistency check passes on all 149 MSQs; negative-stem items are correctly keyed (75 items).

**Weak, in priority order:**

| # | Finding | Count | Why it matters |
|---|---|---|---|
| 1 | `Q` stem does not match its option set — the options answer a different question than the one asked (e.g. CCS-R2-04 "How does Rule 2 regulate Application & Cut-Off Date?" answered by "Members of All India Services"; CCS-R3-02 "which position applies to Definitions?" answered by "PAO / AG") | **61 (12%)** | Unanswerable from law; answerable only by having memorised the key. These are the items that destroy trust in a practice bank. |
| 2 | MSQ labelled items with a single key ("Which **one (1)** …") | **36** | Breaks the MCQ/MSQ taxonomy the cover is proud of, and inflates the "151 MSQ" headline. |
| 3 | Option explanations that are pure template | 72% of lines | A student who gets an item wrong learns the rule *number*, not the rule. |
| 4 | Duplicate Cues | 335 instances / 155 unique; one Cue printed **38×** (Rule 20), another **36×** (Rule 45) | Feels padded; and 38 identical boxes is where the truncation scream is loudest. |
| 5 | Difficulty: `Med 283 / Hard 207 / Easy 0`, no basis stated | 490 | No easy tier, no blueprint, no marks/time per item, no negative-marking rule → cannot be used as a timed mock. |
| 6 | Coverage skew vs weight | Rule 45 = 39 items, Rule 20 = 38, Rule 37 = 29; Rules 17, 46, 47, 48, 49, 52, 80, 86, 87 have **≤ 2** | Median is 3 items/rule, so "87/87" is nominal. Gratuity *payment* (R. 46–49) and dearness relief (R. 52) are high-yield and thin. |

Repair order for item quality: fix the 61 mismatches → relabel the 36 single-key MSQs → rewrite the stock rationales for the ~380 "matches Rule N" items → top up the nine thin rules → only then add new items.

---

## 6. Layout, typography and print

| Metric | Measured | Target |
|---|---|---|
| Body size / min size | 6.4 pt / 6.1 pt | ≥ 8 pt |
| Leading | 1.28 | 1.35–1.45 |
| Margins (L/R/T/B) | 10.0 / 10.0 / 5.4 / 5.6 mm | 15 mm inner (binding), 12 mm outer, 15 mm head/foot |
| Bleed | none | 3 mm + crop marks if commercially printed |
| Notes panel | 62.1 × 187.0 mm, 22.4% of width, repeated 93× | remove, or convert to a real per-item work box on calc items only |
| Item chrome | every item boxed + alternating tint | hairline rules between items; boxes reserved for STEPS |
| Option indent | wrapped option lines fall back to the left margin, so `(d) Appointed substantively before / 01.04.2004` reads as two lines | hanging indent, 2.5 mm, align continuation under option text |
| Orphan banners | printed chapter banners stranded at page foot on **pp. 6, 16, 33** | keep-with-next |
| Pagination | page **93 carries one item** and ~85% white space | rebalance; the appendix on p. 94 is also half-empty — move the appendix up and end the book on a full page |
| Pagination labels | `Page 2 of 94` (header) **and** `2/94` (footer); cover shows only `1/94` | one numbering system, one place |
| Run-in headers | three competing header strings across the file | one header, left = chapter, right = page |

---

## 7. Provenance, versioning, trust

* **`VERIFIED_COMPENDIUM_2026`** appears on 450 items and is the only source authority given. There is no source list, no URL, no date-accessed, no per-item pinpoint (rule + sub-rule + proviso). For a document that uses the word *verified* 490 times, this is the weakest link: the reader cannot audit the auditor.
* No **errata page**, no version history, no changelog from v8 → v9, despite "Down from 168 in v8" implying one exists. No "as on" date anywhere.
* Three citation shapes coexist (`Rule 1 [G.S.R. 868(E), 20.12.2021]`, `Rule 2 [G.S.R. 868(E)…(VERIFIED_COMPENDIUM_2026+AMEND/OM)]`, `Rule 37 [G.S.R. 340(E), 22.05.2025]`) with no legend explaining what `AMEND/OM` means.
* **Companion artefacts promised, not shipped**: the cover tells the reader to "print the companion Practice Workbook PDF" and to import `CCS_Pension_Rules_2021_v9_Anki.txt`. Neither exists alongside this file.
* In-house abbreviations (`SMP`, `QS`, `PDA`, `PSA`, `HoO`, `RG`, `DR`) are used without a glossary; `SMP` alone appears 20+ times and is never defined.

---

## 8. Coverage map (items per rule)

Full table in `out/pension-v9.metrics.json`. Summary:

* **Heavy:** R45 = 39 · R20 = 38 · R37 = 29 · R44 = 27 · R8 = 25
* **Median:** 3 items per rule — for 55 of 87 rules the entire statutory content is represented by 3 items
* **Thin (≤ 2):** R17, R46, R47, R48, R49, R52, R80, R86, R87
* Chapters with the highest item density (III: 102, IX: 64) are also the chapters with the worst truncation (77%, 62%) — volume of items is not correlated with editorial care.

---

## 9. What I can do to make this file best

Ranked by impact ÷ effort. Tiers are additive.

### Tier 0 — already done in this session (no content change, ~0 risk)

**`CCS_Pension_Rules_2021_v9_AUDITED.pdf`** — byte-for-byte identical text (verified by SHA-256 of extracted text), plus:

* 116-entry, three-branch bookmark tree: *(A)* sections as printed, *(B)* the official 14-chapter map of G.S.R. 868(E) pointing at the first page of each chapter, *(C)* all 87 rules → first item page;
* real page labels 1–94;
* full metadata (title, author, subject, keywords, creator) replacing `(anonymous)`;
* 11% smaller file (411 KB → 367 KB) with the same glyphs.

Instant usability win: a 94-page landscape PDF becomes navigable in one click per rule, which is how these books are actually used the week before an exam.

### Tier 1 — v10 rebuild (~1–2 days of agent work, all of it mechanical)

The corpus already parses into structured records, so v10 should be **generated**, never hand-laid-out:

1. **Source of truth:** `items.json` (+ a small `errata.json` overlay). One record per item: `id, chapter, rule, subrule, topic, form, difficulty, stem, options, key, rationale[4], cue, sources[]`.
2. **Fix the 12 errata** (E-01…E-12) as data edits, not text edits.
3. **Re-architect to 14 chapters**; print Chapter = statutory chapter; add sub-rule labels inside each chapter.
4. **Typography:** A4 landscape, drop the notes column, 8.5–9 pt on 11.5 pt leading, hanging-indent options, hairline separators, boxes only for STEPS → same page count, ~2× legibility (see P0-2 arithmetic).
5. **Content surgery:** regenerate all 264 truncated Cues; dedupe to 155 unique Cues with cross-references; compile the 16 stock explanations into a one-page "distractor logic legend" and rewrite the remaining 78% of key explanations; fix the 61 stems and 36 MSQ labels.
6. **Navigation furniture:** title page, "as on" date + source list, contents with page numbers, 87-rule index, abbreviations and formula sheet, errata/changelog page, answer key appendix, and a **spoiler-free practice pass** (questions only, 12–14 pages) so the book works for self-testing and not just for reading.
7. **Production:** embed font subsets (DejaVu/Noto, or a licensed text face), 3 mm bleed, 15 mm inner margin, tagged PDF with `/Lang`, PDF/A-2b output, single page-numbering system, keep-with-next on all headings, widow/orphan pass.
8. **Build gates (CI):** 0 truncated Cues; 0 duplicate IDs; every Cue ≥ 120 chars ending in terminal punctuation; every item 4 options + valid key; MSQ key count = stem claim; key-balance χ² < 7.81 and no run > 1; all calc items recompute to the rupee with `ceil`; DA printed in every STEPS box; PDF/A-2b validation; min font ≥ 8 pt; page-count and file-size budget.

### Tier 2 — product extensions once the corpus is clean (~1–2 weeks)

| Deliverable | Why it is cheap now |
|---|---|
| **Practice Workbook PDF** (questions only, answer key + explanations separate) | Same records, different renderer — this is the artefact the cover already promises |
| **Anki deck** (`CCS_Pension_Rules_2021_v9_Anki.txt`, promised but missing) | 490 cloze/basic cards generated from `cue` + `rule` + `sources` |
| **Hinglish comic series** in the repo's existing CCS pipeline (`CCS_*_COMIC_WORKFLOW.md`, 155 panels already shipped) | The Cue field *is* a comic caption; the 12 worst errata become "trap" panels |
| **Timed mock generator** | Blueprint by rule weight + difficulty; prints marks, timing, negative-marking rules — the thing the current file cannot do |
| **Web quiz with spaced repetition** | Static export from `items.json`; no backend needed if hosted on Pages |
| **Bilingual edition** (Hindi/Hinglish) | The audience for CCS pension material is heavily Hindi-medium; the repo already has the Hinglish voice |
| **Yearly amendment pipeline** | Re-run `checks.py` against each new OM/GSR; the erratum becomes a data diff instead of a rewrite |

### Top 12 fixes by leverage

| # | Fix | Effort | Effect |
|---|---|---|---|
| 1 | Regenerate the 264 truncated Cues | 1–2 h | Removes the defect a reader notices within 10 seconds |
| 2 | Re-key to the 14 official chapters | 2–3 h | Makes the book legally trustworthy |
| 3 | Drop the notes column, set 9 pt | 3–4 h | Doubles legibility at the same page count |
| 4 | Fix E-01…E-05 on the cover | 30 min | Removes the two wrong citations from the anti-error table |
| 5 | Replace 68 `DA 53%` with a parameter + assumption line | 1 h | Makes every worked example true for a 2026 sitting |
| 6 | `ceil()` everywhere + recompute test | 30 min | Kills the ₹1 errors |
| 7 | Fix the 61 stem/option mismatches | 2–3 h | Converts dead items into answerable ones |
| 8 | Rewrite the 380 "matches Rule N" explanations | 1 day | Turns the book from a key into a teacher |
| 9 | Abbreviations + formula sheet + source list + "as on" date | 2 h | Closes the "verified by whom?" gap |
| 10 | Answer key appendix + spoiler-free practice pass | 3 h | Makes self-testing possible |
| 11 | Tagged PDF, embedded fonts, PDF/A-2b | 2 h | Institutional/print acceptance, screen readers |
| 12 | Ship the promised workbook + Anki deck | 3 h | Delivers what the cover already sells |

---

## 10. Acceptance gate for v10 ("gold" means these all pass)

```
[ ] 490 items, 87 rules, 14 statutory chapters, 0 duplicate IDs
[ ] 0 truncated Cues; every Cue >= 120 chars and ends in . ) ] or %
[ ] every item: 4 options, key ⊆ options, MSQ key count = stem claim
[ ] MCQ key balance chi-square < 7.81 and max identical run = 1
[ ] 0 stock-only explanations; every key explanation names the sub-rule
[ ] all calc items recompute to the rupee with ceil(); DA printed in the STEPS box
[ ] every chapter/rule citation resolves against G.S.R. 868(E) + amendment list
[ ] PDF/A-2b valid, tagged, /Lang set, fonts embedded, min font >= 8 pt
[ ] single page-numbering system; 0 orphaned headings; 0 pages < 50% full
[ ] source list with URL + date accessed; errata/changelog page; "as on" date
[ ] workbook + Anki deck shipped or the promise removed
```

---

## 11. Files delivered with this audit

| Path | What it is |
|---|---|
| `CCS_PENSION_V9_AUDIT.md` | this report |
| `CCS_PENSION_V9_ERRATA.md` | the 12 verified errata with as-printed / should-read / authority / affected item IDs |
| `CCS_Pension_Rules_2021_v9_AUDITED.pdf` | same text, navigable build (bookmarks, page labels, metadata, −11% size) |
| `ccs-pension-v9-defect-map-p2.png`, `-p6.png` | annotated real pages showing the defects in place |
| `audit/pension-v9/out/pension-v9.metrics.json` | every measured fact behind this report |
| `audit/pension-v9/out/pension-v9.items.json` | the 490 items as structured records — the corpus v10 should be built from |
| `audit/pension-v9/out/pension-v9.issues.csv` | 19-row defect register (severity / area / evidence / fix / affected IDs) |
| `audit/pension-v9/out/pension-v9.cue_worklist.csv` | 264 truncated Cues, page + rule + dangling tail |
| `audit/pension-v9/out/pension-v9.calc_errors.csv` | 20 arithmetic/rounding deviations |
| `audit/pension-v9/tools/` | `extract.py`, `checks.py`, `patch.py` — re-runnable on v10 |
