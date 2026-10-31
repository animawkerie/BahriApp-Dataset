#!/usr/bin/env python3
"""Run the whole pipeline from the command line.

    python run_all.py <path-to-BahriApp-Dataset> [output-dir]

Equivalent to running the notebook top to bottom.
"""
import subprocess, sys, os
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "results_cose05892").resolve()
TAB = OUT / "tables"; CACHE = OUT / "cache"
for d in (TAB, CACHE, OUT / "figures", OUT / "splits", OUT / "manifest"):
    d.mkdir(parents=True, exist_ok=True)
S = Path(__file__).parent / "scripts"
PY = [sys.executable, "-I", "-u"]
BOOT = os.environ.get("BOOT", "1000")
# Windows consoles default to a legacy code page; force UTF-8 for the children.
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")

steps = [
    ("E01 defect forensics",   [S/"e01_defect_forensics.py", REPO, REPO, TAB]),
    ("E02 release survey",     [S/"e02_repo_survey.py", REPO, TAB]),
    ("E03 cohort",             [S/"e03_cohort.py", REPO, TAB, CACHE]),
    ("E04 protocols",          [S/"e04_protocols.py", CACHE, TAB, "5", BOOT]),
    ("E04b decomposition",     [S/"e04b_decomposition.py", CACHE, TAB, BOOT]),
    ("E05 device",             [S/"e05_device.py", CACHE, TAB, BOOT]),
    ("E06 pipeline",           [S/"e06_pipeline.py", CACHE, TAB, "500"]),
    ("E07 attacks",            [S/"e07_attacks.py", CACHE, TAB, BOOT]),
    ("E08 fusion",             [S/"e08_fusion.py", CACHE, TAB, BOOT]),
    ("E10 statistics",         [S/"e10_stats_reconcile.py", CACHE, TAB, BOOT]),
    ("E11 EER estimators",     [S/"e11_eer_estimators.py", CACHE, TAB, BOOT]),
    ("E12 leakage audit",      [S/"e12_leakage_audit.py", CACHE, TAB, BOOT]),
    ("E13 duplicate signals",  [S/"e13_duplicate_features.py", CACHE, TAB, BOOT]),
    ("E09 baseline",           [S/"e09_baseline_crossmodal.py", REPO, CACHE, TAB, BOOT]),
    ("E97 figures",            [S/"e97_figures.py", TAB, OUT/"figures"]),
    ("E98 reconciliation",     [S/"e98_reconciliation.py", TAB, OUT]),
    ("E99 traceability",       [S/"e99_traceability.py", OUT]),
    ("QC numeric lint",        [S/"qc_numbers.py", OUT]),
]
fails = []
for name, cmd in steps:
    print(f"\n{'='*70}\n  {name}\n{'='*70}", flush=True)
    r = subprocess.run(PY + [str(c) for c in cmd], env=ENV)
    if r.returncode != 0:
        fails.append(name); print(f"  [FAILED] {name}")
print("\n" + "=" * 70)
print("  FAILED STEPS:", fails if fails else "none")
print(f"  results -> {OUT}")
sys.exit(1 if fails else 0)
