#!/usr/bin/env python3
"""
M03 — manuscript result figures 7-16 at 600 dpi, drawn from the result CSVs.

    python m03_figures.py <tables> <figdir>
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


def load(n):
    p = TAB / n
    return pd.read_csv(p) if p.exists() else None


def tidy(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def save(fig, n):
    fig.savefig(FIG / n); plt.close(fig); made.append(n)


# ── Fig. 7  protocol arms, sizes matched by construction ─────────────
B1 = load("T_B1_protocol_results.csv")
if B1 is not None and len(B1):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9),
                             gridspec_kw=dict(wspace=0.28))
    for ax, mod in zip(axes, ["swipe", "tap"]):
        d = B1[B1.modality == mod]
        groups = [("full cohort\nrandom", "cohort=='full' and protocol=='random'"),
                  ("full cohort\nsession", "cohort=='full' and protocol=='session'"),
                  ("day-eligible\nrandom", "cohort=='day-eligible' and protocol=='random'"),
                  ("day-eligible\nsession = day", "cohort=='day-eligible' and protocol=='session'")]
        x = np.arange(len(groups))
        m = [d.query(q).rank1_accuracy.mean() if len(d.query(q)) else np.nan for _, q in groups]
        sd = [d.query(q).rank1_accuracy.std() if len(d.query(q)) > 1 else 0 for _, q in groups]
        ax.bar(x, m, 0.60, yerr=sd, color=[BLUE, AMBER, BLUE, AMBER],
               edgecolor="white", lw=0.6, capsize=2.6,
               error_kw=dict(lw=0.8, ecolor="#333333"))
        for xi, v, s in zip(x, m, sd):
            if np.isfinite(v):
                ax.text(xi, v + (s if np.isfinite(s) else 0) + 2.4, f"{v:.1f}",
                        ha="center", fontsize=6.8, fontweight="bold")
        ax.set_xticks(x); ax.set_xticklabels([g for g, _ in groups], fontsize=6.2)
        ax.set_ylabel("rank-1 accuracy (%)"); ax.set_ylim(0, 110)
        ax.set_title(f"({'ab'[mod == 'tap']})  {mod}", loc="left", color=NAVY)
        ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
    fig.suptitle("Protocol arms with per-participant partition sizes matched by "
                 "construction", fontsize=9.2, fontweight="bold", color=NAVY, y=1.05)
    save(fig, "Fig07_protocol_arms.png")

# ── Fig. 8  decomposition of the day-blocked penalty ─────────────────
B6 = load("T_B6_penalty_decomposition.csv")
if B6 is not None and len(B6):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.8),
                             gridspec_kw=dict(wspace=0.30))
    prefixes = ["cohort shrink", "partition-size change", "day ordering", "TOTAL"]
    names = {"cohort shrink": "cohort\nshrink", "partition-size change": "partition\nsize",
             "day ordering": "day\nordering", "TOTAL": "TOTAL"}
    for ax, mod in zip(axes, ["swipe", "tap"]):
        d0 = B6[B6.modality == mod]
        rows, lab = [], []
        for pre in prefixes:
            hit = d0[d0.component.str.startswith(pre)]
            if len(hit):
                rows.append(hit.iloc[0]); lab.append(names[pre])
        d = pd.DataFrame(rows).reset_index(drop=True)
        x = np.arange(len(d))
        err = np.vstack([d.mean_diff_pp - d.ci_lo, d.ci_hi - d.mean_diff_pp])
        cols = [GREY if "TOTAL" not in l else NAVY for l in lab]
        cols = [BLUE if (l != "TOTAL") else NAVY for l in lab]
        ax.bar(x, d.mean_diff_pp, 0.58, yerr=err, color=cols, edgecolor="white",
               lw=0.6, capsize=2.6, error_kw=dict(lw=0.8, ecolor="#333333"))
        ax.axhline(0, color="#333333", lw=0.8)
        for xi, v, hi in zip(x, d.mean_diff_pp, d.ci_hi):
            ax.text(xi, hi + 1.0 if v >= 0 else hi + 1.0, f"{v:+.2f}",
                    ha="center", fontsize=6.6, fontweight="bold")
        ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=6.4)
        ax.set_ylabel("contribution to the penalty (pp)")
        ax.set_title(f"({'ab'[mod == 'tap']})  {mod}", loc="left", color=NAVY)
        ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
    fig.suptitle("The day-blocked penalty is a partition-size effect; ordering "
                 "contributes exactly zero", fontsize=9.2, fontweight="bold",
                 color=NAVY, y=1.05)
    save(fig, "Fig08_penalty_decomposition.png")

# ── Fig. 9  device proxies and same-device takeover ──────────────────
C2 = load("T_C2_ablations.csv"); C4 = load("T_C4_same_device_takeover.csv")
if C2 is not None and C4 is not None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.1),
                             gridspec_kw=dict(width_ratios=[1.30, 1.0], wspace=0.36))
    ax = axes[0]
    arms = ["A0-full", "A2-no-geometry", "A3-no-geometry-no-layout",
            "A4-behaviour-only", "P1-geometry-only"]
    lab = ["full set", "− geometry", "− geom − layout",
           "behaviour only", "geometry ONLY"]
    y = np.arange(len(arms)); w = 0.38
    for i, (mod, c, tc) in enumerate([("swipe", BLUE, BLUE), ("tap", AMBER, "#9A6510")]):
        v = [C2.query(f"modality=='{mod}' and protocol=='session' and arm=='{a}'")
             .rank1_accuracy.mean() for a in arms]
        ax.barh(y + (0.5 - i) * w, v, w, color=c, edgecolor="white", lw=0.6, label=mod)
        for yi, vv in zip(y + (0.5 - i) * w, v):
            if np.isfinite(vv):
                ax.text(vv + 1.3, yi, f"{vv:.1f}", va="center", fontsize=6.4,
                        color=tc, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=6.6); ax.invert_yaxis()
    ax.set_xlim(0, 106); ax.set_xlabel("rank-1 accuracy, session-blocked (%)")
    ax.legend(fontsize=6.6, loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2)
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(a)  device-correlated proxy ablation", loc="left", color=NAVY)

    ax2 = axes[1]
    d = C4[C4.protocol == "session"].reset_index(drop=True)
    x = np.arange(len(d)); w = 0.34
    ax2.bar(x - w / 2, d.far_zero_effort_pct, w, color=BLUE, edgecolor="white",
            lw=0.6, label="impostor on their own device")
    ax2.bar(x + w / 2, d.far_same_device_takeover_pct, w, color=RED,
            edgecolor="white", lw=0.6, label="impostor on the VICTIM's device")
    for xi, a, b in zip(x, d.far_zero_effort_pct, d.far_same_device_takeover_pct):
        ax2.text(xi - w / 2, a + 0.6, f"{a:.1f}", ha="center", fontsize=6.4,
                 color=BLUE, fontweight="bold")
        ax2.text(xi + w / 2, b + 0.6, f"{b:.1f}", ha="center", fontsize=6.4,
                 color=RED, fontweight="bold")
    ax2.set_xticks(x); ax2.set_xticklabels(d.modality, fontsize=7.0)
    ax2.set_ylabel("false acceptance at the frozen threshold (%)")
    ax2.set_ylim(0, max(d.far_same_device_takeover_pct) * 1.25)
    ax2.legend(fontsize=6.4, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=1)
    ax2.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax2)
    ax2.set_title("(b)  same-device takeover", loc="left", color=NAVY)
    fig.suptitle("Device-correlated features: what they carry, and what they cost",
                 fontsize=9.2, fontweight="bold", color=NAVY, y=1.04)
    save(fig, "Fig09_device.png")

# ── Fig. 10  duplicate-aware ablation ────────────────────────────────
C8 = load("T_C8_duplicate_aware_ablation.csv")
if C8 is not None and len(C8):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9),
                             gridspec_kw=dict(wspace=0.30))
    arms = ["A0-full", "A2-no-geometry", "A3-no-geometry-no-layout", "A4-behaviour-only"]
    lab = ["full set", "− geometry", "− geom − layout", "behaviour only"]
    for ax, mod in zip(axes, ["swipe", "tap"]):
        d = C8[C8.modality == mod].set_index("arm")
        y = np.arange(len(arms)); w = 0.36
        a = [d.loc[k, "acc_as_graded_pct"] if k in d.index else np.nan for k in arms]
        b = [d.loc[k, "acc_duplicate_aware_pct"] if k in d.index else np.nan for k in arms]
        ax.barh(y - w / 2, a, w, color=LBLUE, edgecolor=DBLUE, lw=0.6,
                hatch="////", label="as graded")
        ax.barh(y + w / 2, b, w, color=DBLUE, edgecolor="white", lw=0.6,
                label="duplicate-aware")
        for yi, v in zip(y - w / 2, a):
            if np.isfinite(v):
                ax.text(v + 1.3, yi, f"{v:.1f}", va="center", fontsize=6.3, color=INK)
        for yi, v in zip(y + w / 2, b):
            if np.isfinite(v):
                ax.text(v + 1.3, yi, f"{v:.1f}", va="center", fontsize=6.3,
                        color=DBLUE, fontweight="bold")
        for i, k in enumerate(arms):
            if k not in d.index:
                continue
            lo, hi = float(d.loc[k, "paired_ci_lo"]), float(d.loc[k, "paired_ci_hi"])
            if lo * hi > 0 and abs(float(d.loc[k, "paired_diff_pp"])) > 1:
                ax.annotate("duplicates kept the signal in",
                            xy=(min(float(d.loc[k, "acc_duplicate_aware_pct"]) + 16, 62),
                                i + w / 2), fontsize=5.9, color=RED, va="center",
                            style="italic")
        ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=6.6); ax.invert_yaxis()
        ax.set_xlim(0, 106); ax.set_xlabel("rank-1 accuracy, session-blocked (%)")
        ax.set_title(f"({'ab'[mod == 'tap']})  {mod}", loc="left", color=NAVY)
        ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    axes[0].legend(fontsize=6.6, loc="upper center", bbox_to_anchor=(1.08, -0.20), ncol=2)
    fig.suptitle("Exactly-duplicated columns made the swipe ablation leaky",
                 fontsize=9.2, fontweight="bold", color=NAVY, y=1.05)
    save(fig, "Fig10_duplicate_aware_ablation.png")

# ── Fig. 11  which system was evaluated ──────────────────────────────
D1 = load("T_D1_system_comparison.csv")
if D1 is not None and len(D1):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9),
                             gridspec_kw=dict(wspace=0.30))
    sysl = ["S1-multiclass-full", "S2-multiclass-full-calibrated",
            "S3-peruser-full", "S4-peruser-devicefree-calibrated"]
    lab = ["S1\nmulticlass", "S2\nmulticlass\n+ calibration", "S3\nper-user",
           "S4\nper-user\n+ device-free\n+ calibration"]
    for ax, mod in zip(axes, ["swipe", "tap"]):
        d = D1[(D1.modality == mod) & (D1.protocol == "session")].set_index("system")
        x = np.arange(len(sysl))
        v = [d.loc[s, "rank1_accuracy"] if s in d.index else np.nan for s in sysl]
        cols = [BLUE, BLUE, BLUE, DBLUE]
        ax.bar(x, v, 0.58, color=cols, edgecolor="white", lw=0.6)
        for xi, vv in zip(x, v):
            if np.isfinite(vv):
                ax.text(xi, vv + 1.8, f"{vv:.2f}", ha="center", fontsize=6.6,
                        fontweight="bold")
        ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=6.2)
        ax.set_ylabel("rank-1 accuracy, session-blocked (%)"); ax.set_ylim(0, 102)
        ax.set_title(f"({'ab'[mod == 'tap']})  {mod}", loc="left", color=NAVY)
        ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
        if np.isfinite(v[0]) and np.isfinite(v[3]):
            top = max(v[0], v[3]) + 9.0
            ax.plot([-0.26, -0.26, 3.30, 3.30], [v[0] + 4.0, top, top, v[3] + 2.0],
                    color=RED, lw=0.85, solid_joinstyle="miter")
            ax.plot([3.30], [v[3] + 2.0], marker="v", ms=3.2, color=RED)
            ax.text(1.5, top + 1.6, f"S4 − S1 = {v[3] - v[0]:+.2f} pp",
                    ha="center", fontsize=6.6, color=RED, fontweight="bold")
    fig.suptitle("The architecture figure describes S4; the submitted headline "
                 "numbers came from S1", fontsize=9.2, fontweight="bold",
                 color=NAVY, y=1.05)
    save(fig, "Fig11_system_comparison.png")

print("=" * 70)
for m in made:
    print("  ->", FIG / m)
print(f"  {len(made)} figures at {DPI} dpi")
