# v10 review swarm — findings

43 findings from 7 reviewers.

## [HIGH] accessibility — not tested: screen-reader traversal, tagged reading order, form/link semantics

The file has no structure tree (see the colophon), so assistive technology reads it as one text stream. This is the honest boundary of the edition's accessibility claim: navigation and contrast are engineered, semantics are not.

**Action:** tagged output — out of scope for this toolchain


## [HIGH] statistician — 20 option strings appear four or more times inside the same rule

Repeating an option inside one rule lets a candidate learn the option set instead of the rule; the same sentence reused across different rules is discrimination practice and is not counted here.

**Action:** vary the phrasing of the repeated distractors

- `5× Rule 3(2): Fundamental Rules (FRs) / Supplementary Rules (SR`
- `4× Rule 6(1): Shall NOT earn two pensions for same continuous s`
- `4× Rule 5(1): Rules in force on exact exit or death date`
- `5× Rule 5(2): Treated as the last working day of service`
- `4× Rule 6(2): No separate civil pension on re-employment (excep`
- `5× Rule 7(2) Proviso: Opportunity of being heard + reasons in w`

## [HIGH] statistician — 402 of 487 cues restate the keyed option

for those items the cue contains the keyed statement word for word, so a reader who reads the cue can score without knowing the rule

**Action:** either rewrite the cues as triggers rather than answers, or print the rule card and cue after the item and tell the reader to cover them — the latter is what this edition does, and How to use this book says so

- `Q`
- `.`
- `1`
- `;`
- ` `
- `Q`
- `.`
- `2`

## [MEDIUM] reality — gate result is produced by the same run that builds the PDF, not quoted from a log

checks_v10.py is invoked by build_v10.py as its final step; a green build means the gate ran against the bytes on disk.

**Action:** none


## [MEDIUM] statistician — 7 items carry one option more than 2.6× the length of another

Wildly uneven options make the keyed option conspicuous and the item harder to read at speed.

**Action:** even out option length

- `CCS-R2-02`
- `CCS-R18-02`
- `CCS-R33-05`
- `CCS-R35-02`
- `CCS-R36-01`
- `CCS-R38-01`

## [MEDIUM] statistician — difficulty tags in use: {'Med': 281, 'Hard': 206}

A three-band spread is the minimum for a mock-test bank; one band is a flat bank that cannot be used for staged revision.

**Action:** tag the untagged items


## [MEDIUM] statistician — 10 keyed propositions are reused in more than two items

The same correct answer repeated is a coverage gap disguised as volume.

**Action:** retire or re-scope the repeats

- `3× Rule 6(2): No separate civil pension on re-employment (excep`
- `3× Rule 6(1): Shall NOT earn two pensions for same continuous s`
- `3× Rule 7(2) Proviso: Opportunity of being heard + reasons in w`
- `3× Rule 8(2): 15 days notice (extendable by up to 15 days)`
- `5× Form 6-A eff. 13.11.2024 (G.S.R. 410(E))`
- `5× CPAO Scheme Booklet 6th Ed. (30 Apr 2026)`

## [LOW] accessibility — 6 fonts embedded, 0 not: []

An unembedded face is re-rendered with a substitute by the reader's viewer, which changes metrics and can silently drop glyphs.

**Action:** embed every face


## [LOW] accessibility — 0 text spans fall below the WCAG AA 4.5:1 contrast ratio (sampled every third page)

Body copy at 9 pt needs 4.5:1; muted greys on tinted boxes are where this fails.

**Action:** darken the muted and warning colours


## [LOW] accessibility — 0 sampled pages extract out of visual order

A screen reader follows the content stream, not the picture: out-of-order blocks are read aloud in the wrong sequence.

**Action:** flatten the tables or re-order the flowables


## [LOW] accessibility — type ladder in use: [7.4, 8.0, 8.5, 9.0, 9.5]

Without tagged headings a reader with a screen reader has size and the outline; both should be unambiguous.

**Action:** none


## [LOW] accessibility — document language: en-IN

Without /Lang a screen reader falls back to the application locale and may pronounce Indian-English dates and figures wrongly.

**Action:** none


## [LOW] finish_gate — 0 pages carry a running head that names the wrong chapter

The head is the only orientation cue on a 180-page reference; a head that trails one chapter behind is worse than no head at all.

**Action:** drive the head from the page map, not from flow order


## [LOW] finish_gate — 0 pages end on a heading with nothing under it

A heading stranded at the foot of a page reads as a printing fault.

**Action:** add a conditional page break before headings


## [LOW] finish_gate — 0 western-grouped and 0 ungrouped rupee figures

Indian digit grouping (1,25,000) is the register the rest of the book uses; a single 1,250,000 in the middle of it looks like a different currency.

**Action:** route every figure through one formatter


## [LOW] finish_gate — 0 double spaces, 0 spaces before punctuation

Invisible individually, cumulative at 180 pages.

**Action:** clean the generated strings


## [LOW] finish_gate — quotation marks: 39 straight, 1969 curly

Mixing the two in one book is the tell of a generated document.

**Action:** normalise to one style


## [LOW] finish_gate — 0 pages are less than 45% full

Half-empty pages break the reading rhythm and usually mean a KeepTogether is fighting the frame.

**Action:** relax the keep-together rules


## [LOW] finish_gate — 5 distinct box fills in use on sampled pages

A reference book should have a small, learnable palette: cue, steps, card, warning.

**Action:** fold the extra tints into the palette

- `242× (0.91, 0.937, 0.969)`
- `45× (0.949, 0.961, 0.976)`
- `42× (0.969, 0.976, 0.984)`
- `1× (0.071, 0.227, 0.369)`
- `1× (0.624, 0.714, 0.8)`

## [LOW] historian — 0 dates appear in the book that are in neither the source register nor the Key dates table

Instrument dates and cut-off dates are the only two kinds the book may print; anything else is a fact with no provenance.

**Action:** add to the register or remove the date


## [LOW] historian — G.S.R. numbers cited: 5; not in the register: []

An unregistered G.S.R. number is a citation a reader cannot check.

**Action:** register it with its date


## [LOW] historian — sources page lists 8 dates; chronological order holds

A sources table that is not in date order is a reading hazard in a book whose whole argument is 'as amended'.

**Action:** sort the table by date

- `2021-12-20`
- `2022-10-07`
- `2024-05-30`
- `2024-07-16`
- `2025-05-22`
- `2026-04-22`
- `2026-09-02`
- `2026-10-29`

## [LOW] historian — 'law stated as on 25.12.2026' against 0 later instruments

The edition claims a cut-off; an instrument dated after it would make the claim false.

**Action:** advance the cut-off or remove the instrument


## [LOW] historian — 0 rules are amended by a registered instrument; 0 cards do not mention any amendment

If a rule was substituted, the card that summarises it should say so — that is the difference between a commentary and a printout.

**Action:** add the amendment citation to those cards


## [LOW] legal — 4286 rule references, 0 outside 1–87: {}

A reference to Rule 91 in a 87-rule instrument is a fabricated citation.

**Action:** correct the reference


## [LOW] legal — service gratuity belongs to Rule 44(2): 39 mentions, 0 that contradict the rule

These are the four citations the v9 audit found wrong; a relapse here is the single most damaging defect the book could carry.

**Action:** rewrite the offending sentence


## [LOW] legal — death gratuity carries a 33× cap: 98 mentions, 0 that contradict the rule

These are the four citations the v9 audit found wrong; a relapse here is the single most damaging defect the book could carry.

**Action:** rewrite the offending sentence


## [LOW] legal — All India Services exclusion sits at Rule 2(e): 3 mentions, 0 that contradict the rule

These are the four citations the v9 audit found wrong; a relapse here is the single most damaging defect the book could carry.

**Action:** rewrite the offending sentence


## [LOW] legal — undefined expressions go to the Fundamental Rules, 1922: 0 mentions, 0 that contradict the rule

These are the four citations the v9 audit found wrong; a relapse here is the single most damaging defect the book could carry.

**Action:** rewrite the offending sentence


## [LOW] legal — 0 items explain themselves without citing their own anchor rule

An explanation that never names the rule it sits under cannot be checked by a reader.

**Action:** cite the anchor rule in the explanation


## [LOW] legal — 0 overclaiming phrases in the front and back matter

A reference work is evidence, not authority; the register should not promise otherwise.

**Action:** soften the phrase


## [LOW] legal — 3 lettered sub-rule citations are not echoed by any rule card

A lettered reference the commentary never uses is either a stray from the source document or an error waiting to be printed.

**Action:** either use it in the card or drop it

- `Rule 50(8)(j)`
- `Rule 51(8)(a)`
- `Rule 51(8)(c)`

## [LOW] narratologist — one explanation template covers 0% of the 1948 explanation lines

Most common shape: '(a) Wrong — <RS> is what you get if you take <N>% of the lower of the two figures.' — used 8 times. A reader who meets the same sentence 300 times stops reading it.

**Action:** vary the sentence per trap class and per rule

- `8× (a) Wrong — <RS> is what you get if you take <N>% of the lower of the `
- `8× (d) Wrong — <RS> comes from DA left out of emoluments.`
- `7× (d) Wrong — <RS> is what you get if you take dearness relief added to `
- `6× (d) Wrong — ‘<RULE>: The Head of Office may waive the statutory ceilin`

## [LOW] narratologist — the most repeated stem shape accounts for 4% of items

Shape: '<RULE> — Retirement gratuity: <N> years’ qualifying service, basic pay <RS> DA <N>%. What retirement gratuity ' (21 items). Distinct stems matter less than distinct *asks*: two items with the same shape read as one item twice.

**Action:** rewrite the surplus stems around their own key proposition

- `21× <RULE> — Retirement gratuity: <N> years’ qualifying service, basic pay`
- `12× <RULE> — Average emoluments: a Section Officer drew <RS> for <N> month`
- `12× <RULE> — Death gratuity: the employee died in service with <N> years’ `
- `10× <RULE> — Additional pension: basic pension <RS>; the pensioner attains`

## [LOW] narratologist — card paragraphs average 30 words; 0 still exceed 60 after the split

Cards are the revision layer — they are meant to be re-read at speed, which a 90-word paragraph defeats.

**Action:** split the longest cards into position + figures


## [LOW] narratologist — 11% of explanation lines end with 'under Rule N…'

Ending every sentence with the same citation is a rhythm the eye learns to skip; the phrasing now rotates by trap class and item.

**Action:** cite at the start of some lines and inline in others


## [LOW] reality — mutation suite: 5/5 injected faults caught

A gate that cannot fail is decoration. Each mutation corrupts one guarantee and the gate must exit non-zero. Survivors: none

**Action:** add checks for the surviving mutations


## [LOW] reality — build report claims check out against the artefact

A report is a claim about a file; if the two disagree the report is the defect.

**Action:** regenerate the report from the build


## [LOW] reality — a PDF/A claim may have leaked into the document

The colophon states plainly that the file is not Tagged PDF or PDF/A-2b; claiming otherwise would be the one fatal defect.

**Action:** keep the disclaimer


## [LOW] statistician — Key distribution — a 94, b 94, c 94, d 94 — χ²(3) = 0.00, p ≈ 1.00

A candidate who always ticks (a) scores 25%; the distribution cannot be exploited. Verified against the four-cell expectation.

**Action:** none required

- `a=94 b=94 c=94 d=94`

## [LOW] statistician — the key is the strictly longest option in 176/376 items (47%), but substantially longer (>1.3× the mean distractor) in only 84/376 (22%)

Longest-option bias is the classic test-wise shortcut: a candidate who cannot answer can still beat chance by picking the longest string. The strict count overstates the risk: most gaps are marginal, and the exploitable version sits at or below chance.

**Action:** shorten the keyed option or lengthen a distractor where the gap is large

- `CCS-R1-05-B`
- `CCS-R2-01`
- `CCS-R2-03`
- `CCS-R2-04`
- `CCS-R2-12`
- `CCS-R3-01`

## [LOW] statistician — 33 of 76 calculations have a distractor within 1% of the answer; 43 offer only order-of-magnitude discrimination

A calculation whose distractors differ by lakhs tests the formula; one whose distractors differ by a rupee tests the rounding rule. Both are wanted, in a deliberate mix.

**Action:** add a rounding-trap distractor to the raw-formula items


## [LOW] statistician — multiple-answer items: 47 with two keys, 64 with three

A bank that is 80% two-key items trains one behaviour; the mix here is 47:64.

**Action:** none


