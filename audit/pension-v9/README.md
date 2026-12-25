# Pension v9 audit toolkit

Reproducible audit of `CCS_Pension_Rules_2021_v9_Gold_Master_Landscape.pdf` and the
generator for the navigable build `CCS_Pension_Rules_2021_v9_AUDITED.pdf`.

The report lives at the repository root: **`CCS_PENSION_V9_AUDIT.md`**, with the
verified corrections in **`CCS_PENSION_V9_ERRATA.md`**.

## Requirements

```bash
python -m venv .venv && . .venv/bin/activate
pip install pymupdf      # tested with PyMuPDF 2.3 / pymupdf 1.26 API
```

No other third-party dependency: extraction, checks and patching use PyMuPDF plus
the standard library.

## Run

```bash
# 1. parse the PDF into 490 structured item records
python tools/extract.py ../../CCS_Pension_Rules_2021_v9_Gold_Master_Landscape.pdf /tmp/items.json

# 2. recompute every number in the audit report
python tools/checks.py /tmp/items.json ../../CCS_Pension_Rules_2021_v9_Gold_Master_Landscape.pdf --out out

# 3. rebuild the navigation-ready PDF (text is never touched; verified by hash)
python tools/patch.py ../../CCS_Pension_Rules_2021_v9_Gold_Master_Landscape.pdf /tmp/items.json \
    ../../CCS_Pension_Rules_2021_v9_AUDITED.pdf
```

## Outputs

| File | Contents |
|---|---|
| `out/pension-v9.metrics.json` | file, typography, layout, corpus, chapter and arithmetic facts |
| `out/pension-v9.issues.csv` | defect register: severity, area, finding, evidence, fix, affected items |
| `out/pension-v9.cue_worklist.csv` | 264 truncated Cues with page, rule and the dangling tail |
| `out/pension-v9.calc_errors.csv` | 20 rupee-rounding/arithmetic deviations |

## Design notes

* `extract.py` reconstructs the item grammar (`header → stem → options → Answer → rationale → Cue → [Src]`).
  Wrapped lines are flattened, so downstream checks are string-exact.
* `checks.py` resolves printed chapter banners **in reading order** — a page that carries
  the tail of one chapter and the banner of the next is split correctly — then compares
  the result against the statutory 14-chapter map of G.S.R. 868(E).
* `patch.py` adds metadata, page labels and a three-branch bookmark tree
  (printed sections / official 14-chapter map / all 87 rules) and refuses to write the
  output if the extracted text hash changes.

## Using this as a v10 gate

`checks.py` already computes the acceptance metrics listed in §10 of the audit report.
Point it at the v10 PDF and require:

```
truncated_cues == 0
duplicate_ids == {}
calc_off_by_one == 0
stock_share_pct < 10
items_with_3plus_stock_pct < 5
mcq_key_chi_square < 7.81  and  max_identical_mcq_key_run == 1
msq_single_key == 0
min_size_pt >= 8
printed_count == 14  and  official_chapters_split_across_sections == []
struct_tree == True  and  lang set  and  outlines > 0
```

Wiring that list into CI is the difference between a v10 that is better and a v10
that is *provably* better.
