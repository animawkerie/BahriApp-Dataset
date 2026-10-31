# Reproduction instructions
## COSE-D-26-05892 revised experimental package

Everything in `results/` is produced by executed code. This file explains how to
reproduce it from a clean environment on **Windows**, macOS or Linux.

---

## 1. What you need

| | |
|---|---|
| Python | 3.10 – 3.13 |
| RAM | 8 GB |
| Disk | ~1 GB (dataset + outputs) |
| Time | 40–90 min for a full run; 21 min measured with `BOOT = 60`, `N_SEEDS = 2` |

No GPU. No network access after the dataset is downloaded.

---

## 2. Get the data

```bash
git clone https://github.com/animawkerie/BahriApp-Dataset.git
```

The pipeline reads exactly two files from that folder:

```
BahriApp-Dataset/Swipe Data.csv
BahriApp-Dataset/Tap Data.csv
```

and, for the cross-modality experiment only:

```
BahriApp-Dataset/Keystroke Data English.csv
```

> **Do not open these CSVs in Excel and re-save them.** `Tap Data.csv` already
> stores `sessionId` in scientific notation; a spreadsheet round-trip can
> degrade other columns the same way. The pipeline detects and repairs the
> existing defect, but it cannot repair damage introduced after download.
> Verify your copy with the hashes in `manifest/file_manifest.csv`.

---

## 3. Install

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

`requirements.txt`:

```
numpy>=1.26
pandas>=2.0
scipy>=1.11
scikit-learn>=1.4
matplotlib>=3.7
lightgbm>=4.0
```

`lightgbm` is used only for the model-family sweep in E10. Everything else runs
on scikit-learn; if LightGBM is unavailable the sweep records the arm as
`failed` and continues.

---

## 4. Run

### Option A — the notebook (recommended)

Open `COSE_D_26_05892_revised_experiments.ipynb`, edit **one line** in the
Configuration cell:

```python
REPO = r"C:\path\to\BahriApp-Dataset"
```

then Run All. The notebook is self-contained — all modules are defined inline,
so there are no local imports to resolve, and it runs top to bottom from a clean
kernel.

For a fast smoke test first, set `BOOT = 200` and `N_SEEDS = 2`.

### Option B — the scripts

```bash
python scripts/e01_defect_forensics.py  <REPO> <REPO> results/tables
python scripts/e02_repo_survey.py       <REPO> results/tables
python scripts/e03_cohort.py            <REPO> results/tables cache
python scripts/e04_protocols.py         cache results/tables 5 1000
python scripts/e04b_decomposition.py    cache results/tables 2000
python scripts/e05_device.py            cache results/tables 1000
python scripts/e06_pipeline.py          cache results/tables 500
python scripts/e07_attacks.py           cache results/tables 1000
python scripts/e08_fusion.py            cache results/tables 1000
python scripts/e10_stats_reconcile.py   cache results/tables 1000
python scripts/e11_eer_estimators.py    cache results/tables 1000
python scripts/e12_leakage_audit.py     cache results/tables 1000
python scripts/e13_duplicate_features.py cache results/tables 1000
python scripts/e09_baseline_crossmodal.py <REPO> cache results/tables 1000
python scripts/e97_figures.py           results/tables results/figures
python scripts/e98_reconciliation.py    results/tables results
python scripts/e99_traceability.py      results
```

`e03_cohort.py` must run before anything that reads `cache/`.

Or, equivalently, `python run_all.py <REPO> [output-dir]`, which runs the same
steps in order and reports which (if any) failed.

---

## 5. What comes out

```
results/
├── tables/        machine-generated CSVs, one per experiment output
├── figures/       publication figures
├── splits/        split manifests: participant + session -> partition
├── manifest/
│   ├── environment.json      resolved library versions, seed, settings
│   ├── file_manifest.csv     sha256 of every input and output
│   └── final_validation.csv  pass/fail of the integrity checks
├── reviewer_concern_traceability.csv
├── manuscript_result_reconciliation.csv
├── experimental_reexecution_report.md
└── README_reproduction.md
```

### Table index

| File | Contents | Reviewer |
|---|---|---|
| `T_F1`, `T_F2` | defect origin forensics and verdict | R1-1, R3-8 |
| `T_F3` | survey of every file in the release | R2-3 |
| `T_A1` | participant flow with exclusion reasons | R1-1 |
| `T_A2` | per-file provenance: size, sha256, row and column counts | R2-9 |
| `T_A5` | per-participant profile: sessions, events, span, day count | R3-1 |
| `T_A3` | feature registry: formula, units, device grade | R2-3 |
| `T_A4` | 5-vs-21 clock feature reconciliation | R2-8, R3-10 |
| `T_A6` | event-count verification | R3-10 |
| `T_B1`, `T_B2` | protocol arms and split diagnostics with real elapsed gaps | R2-2 |
| `T_B3` | paired protocol penalties, participants resampled | R2-6 |
| `T_B4` | session-vs-day split identity test | R2-2, R3-1 |
| `T_B5` | the individual arms the decomposition is built from | R3-1 |
| `T_B6` | penalty decomposition: cohort / size / ordering | R3-1 |
| `T_C1` | within-participant invariance audit | R2-3 |
| `T_C2`, `T_C3` | proxy ablations and paired deltas | R2-3, R3-4 |
| `T_C4` | same-device takeover | R2-3c, R3-4 |
| `T_D1`, `T_D2` | system comparison and configuration registry | R2-4 |
| `T_D3` | combined-effect measurement | R3-9 |
| `T_E1` | model sweep with training-accuracy guard | R2-8 |
| `T_E2`–`T_E5` | Friedman, ranks, paired pairwise, all-pairs equivalence | R2-6 |
| `T_E6` | tuned vs fixed configuration | R2-8, R3-2 |
| `T_E7` | EER estimator sensitivity (4 estimators) | R2-5 |
| `T_C5`, `T_C6` | per-column leakage audit; cost of the leaky group | R2-3 |
| `T_C7`, `T_C8` | duplicate-signal audit; duplicate-aware re-ablation | R2-3, R2-8 |
| `T_G1`–`T_G3` | attack capability, results, generator feasibility | R1-3, R2-7 |
| `T_H1`–`T_H3` | fusion results, paired gain, conditional dependence | R2-8, R3-7 |
| `T_I1`–`T_I5` | prior baseline, deviations, cross-modality, limitation | R1-2 |

---

## 6. Verification checks

The final notebook cell asserts:

- all 40 named result tables written, naming any that are missing;
- all six figures written;
- **no session appears in two partitions** of any split;
- **no reported arm has training accuracy below 60 %** (the underfitting guard);
- frozen-threshold and swept-EER columns are both present and distinct;
- the traceability matrix covers all three reviewers with no blank status.

Results land in `manifest/final_validation.csv`. If any check fails, the cell
says so rather than continuing silently.

A separate lint checks the prose deliverables against the tables:

```bash
python scripts/qc_numbers.py results
```

It extracts every percentage and percentage-point figure quoted in the three
markdown documents and verifies that each one appears as a cell in a result
table. On the delivered package all 160 quoted figures trace; numbers carried
over from the submitted manuscript are listed explicitly in the script and
excluded, since by construction they do not appear in the recomputed tables.

---

## 7. Determinism

A single seed (`SEED = 42`) governs splitting, model fitting and bootstrapping.
The random protocol is additionally repeated over `SEED … SEED + N_SEEDS - 1`.
Re-running on the same data and library versions reproduces every number.

Across *different* scikit-learn minor versions, tree-ensemble tie-breaking can
shift accuracies in the third decimal. The qualitative findings — the split
identity, the sign and order of magnitude of each effect — are not sensitive to
this.

---

## 8. Version control

This package is **not** yet a tagged release; no commit identifier is claimed.
To create one:

```bash
cd <package root>
git init
git add .
git commit -m "COSE-D-26-05892 revised experimental package"
git tag -a v1.0-cose05892 -m "Revision submitted to Computers & Security"
git remote add origin <your repository URL>
git push -u origin main --tags
```

Then cite the tag and the commit SHA in the manuscript's data-availability
statement, together with the dataset release the results were computed from.
