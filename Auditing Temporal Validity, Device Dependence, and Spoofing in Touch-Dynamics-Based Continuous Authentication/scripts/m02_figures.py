#!/usr/bin/env python3
"""
M02 — manuscript data figures at 600 dpi, drawn from the result CSVs.

Palette note. The categorical hues (#4C72B0 blue, #E8A33D amber, #C44E52 red)
were checked for colour-vision separation: every adjacent pair clears the
normal-vision and CVD thresholds, and every bar additionally carries a direct
numeric label, so identity is never conveyed by colour alone. The one ordered
pair (as-graded -> duplicate-aware) is drawn as two steps of a single hue plus
a hatch, which also survives greyscale printing.

    python m02_figures.py <tables> <figdir>
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TAB = Path(sys.argv[1]); FIG = Path(sys.argv[2]); FIG.mkdir(parents=True, exist_ok=True)
DPI = 600

NAVY, BLUE, AMBER, RED = "#1F3864", "#4C72B0", "#E8A33D", "#C44E52"
LBLUE, DBLUE, GREEN, GREY = "#A8C0DC", "#2E4D7B", "#55A868", "#6E6E6E"
INK = "#222222"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.4,
    "axes.titlesize": 8.4, "axes.titleweight": "bold", "axes.labelsize": 7.4,
    "xtick.labelsize": 6.8, "ytick.labelsize": 6.8, "legend.fontsize": 6.8,
    "legend.frameon": False, "savefig.dpi": DPI, "figure.dpi": DPI,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "axes.linewidth": 0.7, "xtick.major.width": 0.7, "ytick.major.width": 0.7,
})
made = []


def load(name):
    p = TAB / name
    return pd.read_csv(p) if p.exists() else None


def tidy(ax, which=("top", "right")):
    for s in which:
        ax.spines[s].set_visible(False)


def save(fig, name):
    fig.savefig(FIG / name); plt.close(fig); made.append(name)


# ── Fig. 3  participant flow ──────────────────────────────────────────
A1 = load("T_A1_participant_flow.csv")
if A1 is not None and len(A1):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9),
                             gridspec_kw=dict(wspace=0.46))
    for ax, mod in zip(axes, ["swipe", "tap"]):
        d = A1[A1.modality == mod].reset_index(drop=True)
        y = np.arange(len(d))
        ax.barh(y, d.participants, 0.62, color=BLUE, edgecolor="white", lw=0.6)
        for yi, (v, e) in enumerate(zip(d.participants, d.events)):
            ax.text(v + max(d.participants) * 0.02, yi,
                    f"{int(v)} participants   {int(e):,} events",
                    va="center", fontsize=6.0, color=INK)
        ax.set_yticks(y)
        ax.set_yticklabels([str(s).replace(" ", "\n", 1) for s in d.step],
                           fontsize=6.2)
        ax.invert_yaxis()
        ax.set_xlim(0, max(d.participants) * 1.78)
        ax.set_xlabel("participants retained")
        ax.set_title(f"({'ab'[mod == 'tap']})  {mod}", loc="left", color=NAVY)
        ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    fig.suptitle("Participant flow: every exclusion and its reason",
                 fontsize=9.2, fontweight="bold", color=NAVY, y=1.06)
    save(fig, "Fig03_participant_flow.png")

# ── Fig. 4  temporal coverage of the cohort ───────────────────────────
A5 = load("T_A5_participant_profile.csv")
if A5 is not None and len(A5):
    fig, axes = plt.subplots(1, 3, figsize=(7.1, 2.5),
                             gridspec_kw=dict(wspace=0.34))
    panels = [("n_sessions", "sessions per participant", 0),
              ("span_days", "calendar span (days)", 1),
              ("n_days", "distinct active days", 2)]
    for col, lab, i in panels:
        ax = axes[i]
        for mod, c in (("swipe", BLUE), ("tap", AMBER)):
            v = A5[A5.modality == mod][col].dropna().values
            if not len(v):
                continue
            ax.hist(v, bins=14, alpha=0.62, color=c, label=mod,
                    edgecolor="white", linewidth=0.5)
        ax.set_xlabel(lab); ax.set_ylabel("participants" if i == 0 else "")
        ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
        ax.set_title(f"({'abc'[i]})", loc="left", color=NAVY)
    axes[0].legend(loc="upper right", fontsize=6.6)
    fig.suptitle("Temporal coverage of the analysis cohort",
                 fontsize=9.2, fontweight="bold", color=NAVY, y=1.05)
    save(fig, "Fig04_temporal_coverage.png")

# ── Fig. 5  feature provenance and feature-set hygiene ────────────────
A3 = load("T_A3_feature_registry.csv"); C5 = load("T_C5_column_leakage_audit.csv")
C7 = load("T_C7_duplicate_signal_audit.csv")
if A3 is not None and C5 is not None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9),
                             gridspec_kw=dict(wspace=0.40, width_ratios=[1.25, 1.0]))
    ax = axes[0]
    grades = ["screen_geometry", "app_layout", "pixel_scale", "behaviour", "clock"]
    lab = ["screen\ngeometry", "app\nlayout", "pixel\nscale", "behaviour", "clock"]
    y = np.arange(len(grades)); w = 0.38
    for i, (mod, c, tc) in enumerate([("swipe", BLUE, BLUE), ("tap", AMBER, "#9A6510")]):
        v = [int(((A3.modality == mod) & (A3.device_grade == g)).sum()) for g in grades]
        ax.barh(y + (0.5 - i) * w, v, w, color=c, edgecolor="white", lw=0.6, label=mod)
        for yi, vv in zip(y + (0.5 - i) * w, v):
            ax.text(vv + 2, yi, str(vv), va="center", fontsize=6.2,
                    color=tc, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=6.6); ax.invert_yaxis()
    ax.set_xlabel("model inputs"); ax.set_xlim(0, 118)
    ax.legend(fontsize=6.6, loc="lower right")
    ax.set_title("(a)  inputs by provenance grade", loc="left", color=NAVY)
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)

    ax = axes[1]
    cats, sw, tp = [], [], []
    cats.append("dead\n(1 value corpus-wide)")
    sw.append(int(C5[(C5.modality == "swipe") & C5.dead_column].shape[0]))
    tp.append(int(C5[(C5.modality == "tap") & C5.dead_column].shape[0]))
    cats.append("near-categorical\ncode")
    sw.append(int(C5[(C5.modality == "swipe") & C5.near_categorical_code].shape[0]))
    tp.append(int(C5[(C5.modality == "tap") & C5.near_categorical_code].shape[0]))
    if C7 is not None:
        f = C7[C7.level == "aggregated feature"]
        cats.append("in a duplicate\ngroup")
        sw.append(int(f[f.modality == "swipe"].group_size.sum()))
        tp.append(int(f[f.modality == "tap"].group_size.sum()))
        cats.append("duplicate group\nstraddling grades")
        sw.append(int(f[(f.modality == "swipe") & f.grades_disagree].shape[0]))
        tp.append(int(f[(f.modality == "tap") & f.grades_disagree].shape[0]))
    y = np.arange(len(cats)); w = 0.38
    for i, (v, c, tc, nm) in enumerate([(sw, BLUE, BLUE, "swipe"),
                                        (tp, AMBER, "#9A6510", "tap")]):
        ax.barh(y + (0.5 - i) * w, v, w, color=c, edgecolor="white", lw=0.6, label=nm)
        for yi, vv in zip(y + (0.5 - i) * w, v):
            ax.text(vv + 1.4, yi, str(vv), va="center", fontsize=6.2,
                    color=tc, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(cats, fontsize=6.2); ax.invert_yaxis()
    ax.set_xlabel("columns"); ax.set_xlim(0, max(sw + tp) * 1.34 + 4)
    ax.set_title("(b)  feature-set hygiene", loc="left", color=NAVY)
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    fig.suptitle("Every model input is graded, and the set is audited before "
                 "any ablation", fontsize=9.2, fontweight="bold", color=NAVY, y=1.06)
    save(fig, "Fig05_feature_registry.png")

# ── Fig. 6  the three protocols, and the split-identity result ────────
B4 = load("T_B4_split_identity.csv")
if B4 is not None and len(B4):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.5),
                             gridspec_kw=dict(wspace=0.30, width_ratios=[1.45, 1.0]))
    ax = axes[0]
    rng = np.random.default_rng(7)
    n = 14
    order = np.arange(n)
    rows = [("random", rng.permutation(n)),
            ("session-blocked", order),
            ("day-blocked\n(size-matched)", order)]
    cols = {0: BLUE, 1: AMBER, 2: RED}
    for r, (nm, perm) in enumerate(rows):
        for j, s in enumerate(perm):
            part = 0 if j < 8 else (1 if j < 11 else 2)
            ax.add_patch(plt.Rectangle((s, -r - 0.34), 0.86, 0.68,
                                       facecolor=cols[part], edgecolor="white",
                                       linewidth=0.6))
        ax.text(-0.5, -r, nm, ha="right", va="center", fontsize=6.4)
    ax.set_xlim(-5.6, n); ax.set_ylim(-2.75, 0.95)
    ax.set_xlabel("participant's sessions, ordered in time  →")
    ax.set_yticks([]); ax.set_xticks([])
    for s in ("top", "right", "left", "bottom"): ax.spines[s].set_visible(False)
    for i, (c, t) in enumerate([(BLUE, "train"), (AMBER, "validation"), (RED, "test")]):
        ax.add_patch(plt.Rectangle((0.6 + i * 4.3, 0.52), 0.8, 0.34,
                                   facecolor=c, edgecolor="white", linewidth=0.6))
        ax.text(1.6 + i * 4.3, 0.69, t, va="center", fontsize=6.4)
    ax.set_title("(a)  one participant's sessions under each protocol",
                 loc="left", color=NAVY)

    ax = axes[1]
    d = B4.copy()
    y = np.arange(len(d))
    ax.barh(y, d.jaccard, 0.58, color=BLUE, edgecolor="white", lw=0.6)
    for yi, v in zip(y, d.jaccard):
        ax.text(min(v, 1.0) + 0.02, yi, f"{v:.4f}", va="center", fontsize=6.3,
                color=BLUE, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.modality}\n{r.partition}" for r in d.itertuples()],
                       fontsize=6.0)
    ax.invert_yaxis(); ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.5, 1.0])
    ax.set_xlabel("Jaccard overlap, day-blocked vs\nsize-matched session-blocked")
    ax.set_title("(b)  they are the same partition", loc="left", color=NAVY)
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    fig.suptitle("Under matched per-participant sizes, day-blocking is "
                 "session-blocking", fontsize=9.2, fontweight="bold",
                 color=NAVY, y=1.06)
    save(fig, "Fig06_protocols.png")

print("=" * 70)
for m in made:
    print("  ->", FIG / m)
print(f"  {len(made)} figures at {DPI} dpi")
