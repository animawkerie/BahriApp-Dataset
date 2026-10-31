#!/usr/bin/env python3
"""
M04 — manuscript result figures 12-16 at 600 dpi.

    python m04_figures.py <tables> <figdir>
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


# ── Fig. 12  EER estimator sensitivity ───────────────────────────────
E7 = load("T_E7_eer_estimator_sensitivity.csv")
if E7 is not None and len(E7):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.9),
                             gridspec_kw=dict(wspace=0.32))
    ests = ["nearest-ROC-vertex", "linear-interpolation",
            "dense-threshold-sweep", "ROC-convex-hull"]
    short = ["nearest ROC\nvertex", "linear\ninterpolation",
             "dense threshold\nsweep", "ROC convex\nhull"]
    cells = [(r.modality, r.protocol) for r in E7.itertuples()]
    ax = axes[0]
    x = np.arange(len(cells)); w = 0.19
    for j, (e, c) in enumerate(zip(ests, [BLUE, AMBER, DBLUE, RED])):
        v = [float(E7.iloc[i][f"eer_{e}"]) for i in range(len(E7))]
        ax.bar(x + (j - 1.5) * w, v, w, color=c, edgecolor="white", lw=0.5,
               label=short[j].replace("\n", " "))
    for i in range(len(E7)):
        hi = max(float(E7.iloc[i][f"eer_{e}"]) for e in ests)
        ax.text(x[i], hi + 0.22, f"spread {float(E7.iloc[i].spread_across_estimators_pp):.3f} pp",
                ha="center", fontsize=6.0, color=RED, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{m}\n{p}" for m, p in cells], fontsize=6.4)
    ax.set_xlim(-0.72, len(cells) - 0.28)
    ax.set_ylabel("pooled EER, swept on test (%)")
    ax.set_ylim(0, max(max(float(E7.iloc[i][f"eer_{e}"]) for e in ests)
                       for i in range(len(E7))) * 1.28)
    ax.legend(fontsize=6.0, loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2)
    ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(a)  four estimators of the same quantity", loc="left", color=NAVY)

    ax = axes[1]
    y = np.arange(len(E7))
    v = [float(E7.iloc[i]["user_eer_dense-threshold-sweep"]) for i in range(len(E7))]
    lo = [float(E7.iloc[i]["user_eer_dense-threshold-sweep_lo"]) for i in range(len(E7))]
    hi = [float(E7.iloc[i]["user_eer_dense-threshold-sweep_hi"]) for i in range(len(E7))]
    err = np.vstack([np.array(v) - np.array(lo), np.array(hi) - np.array(v)])
    ax.errorbar(v, y, xerr=err, fmt="o", ms=4.2, color=BLUE, ecolor="#333333",
                lw=1.0, capsize=2.6)
    for yi, (a, b) in enumerate(zip(v, hi)):
        ax.text(b + 0.18, yi, f"{a:.2f}", va="center", fontsize=6.3,
                color=BLUE, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{m}\n{p}" for m, p in cells], fontsize=6.4)
    ax.invert_yaxis()
    ax.set_xlabel("per-participant EER (%), participant-clustered interval")
    ax.set_xlim(0, max(hi) * 1.30)
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(b)  the uncertainty that does matter", loc="left", color=NAVY)
    fig.suptitle("Estimator choice moves the EER by at most 0.19 pp; "
                 "between-participant spread is an order of magnitude larger",
                 fontsize=8.8, fontweight="bold", color=NAVY, y=1.05)
    save(fig, "Fig12_eer_estimators.png")

# ── Fig. 13  Friedman ranks with the Nemenyi critical difference ─────
E2 = load("T_E2_friedman.csv"); E3 = load("T_E3_ranks.csv")
if E2 is not None and E3 is not None:
    cells = [(r.modality, r.protocol) for r in E2.itertuples()]
    fig, axes = plt.subplots(2, 2, figsize=(7.1, 4.1),
                             gridspec_kw=dict(wspace=0.46, hspace=0.70))
    for k, (mod, proto) in enumerate(cells):
        ax = axes[k // 2][k % 2]
        d = E3[(E3.modality == mod) & (E3.protocol == proto)].sort_values("mean_rank")
        row = E2[(E2.modality == mod) & (E2.protocol == proto)].iloc[0]
        y = np.arange(len(d))
        ax.plot(d.mean_rank, y, "o", ms=4.4, color=BLUE)
        for yi, (r_, nm) in enumerate(zip(d.mean_rank, d.model)):
            ax.text(r_ + 0.16, yi, f"{r_:.2f}", va="center", fontsize=6.0, color=BLUE)
        best = float(d.mean_rank.iloc[0]); cd = float(row.nemenyi_CD)
        ax.axvspan(best, best + cd, color=BLUE, alpha=0.11, lw=0)
        ax.axvline(best + cd, color=BLUE, lw=0.8, ls=(0, (3, 2)))
        ax.set_yticks(y); ax.set_yticklabels(d.model, fontsize=6.2)
        ax.invert_yaxis()
        ax.set_xlabel("mean rank over participants (1 = best)")
        ax.set_xlim(0.5, float(d.mean_rank.max()) + 1.5)
        ax.set_title(f"({'abcd'[k]})  {mod}, {proto}:  "
                     f"$\\chi^2$={row.chi2:.1f}, W={row.kendalls_W:.3f}, "
                     f"CD={row.nemenyi_CD:.2f}",
                     loc="left", color=NAVY, fontsize=7.2)
        ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    fig.suptitle("Friedman tests blocked on participant; models inside the shaded "
                 "band are not separated", fontsize=9.0, fontweight="bold",
                 color=NAVY, y=1.00)
    save(fig, "Fig13_statistics.png")

# ── Fig. 14  attacks by capability, and generator feasibility ────────
G2 = load("T_G2_attack_results.csv"); G3 = load("T_G3_generator_feasibility.csv")
if G2 is not None and G3 is not None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.0),
                             gridspec_kw=dict(width_ratios=[1.42, 1.0], wspace=0.34))
    ax = axes[0]
    order = ["A-zero-effort", "B-nearest-centroid", "C2-constraint-respecting",
             "C1-gaussian-injection", "D2-replay-HELD-OUT-genuine",
             "D1-replay-TRAINING"]
    lab = ["A  zero-effort", "B  nearest-centroid", "C2  feasible injection",
           "C1  Gaussian injection", "D2  replay (held-out)", "D1  replay (training)"]
    y = np.arange(len(order)); w = 0.38
    for i, (mod, c, tc) in enumerate([("swipe", BLUE, BLUE), ("tap", AMBER, "#9A6510")]):
        v = [G2.query(f"modality=='{mod}' and protocol=='session' and attack=='{a}'")
             .far_per_user_mean_pct.mean() for a in order]
        ax.barh(y + (0.5 - i) * w, v, w, color=c, edgecolor="white", lw=0.6, label=mod)
        for yi, vv in zip(y + (0.5 - i) * w, v):
            if np.isfinite(vv):
                ax.text(vv + 1.4, yi, f"{vv:.1f}", va="center", fontsize=6.3,
                        color=tc, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=6.4); ax.invert_yaxis()
    ax.set_xlim(0, 124)
    ax.set_xlabel("false acceptance at the frozen threshold (%)")
    ax.legend(fontsize=6.6, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(a)  attacks by stated capability", loc="left", color=NAVY)

    ax = axes[1]
    gens = ["C1-gaussian", "C2-constraint-respecting"]
    glab = ["C1 Gaussian", "C2 feasible"]
    x = np.arange(len(gens)); w = 0.34
    for i, (mod, c, tc) in enumerate([("swipe", BLUE, BLUE), ("tap", AMBER, "#9A6510")]):
        v = []
        for g in ["C1-gaussian-injection", "C2-constraint-respecting"]:
            # the session-blocked arm, to match the attack panel on the left
            r = G3[(G3.modality == mod) & (G3.protocol == "session") &
                   (G3.generator == g)]
            v.append(float(r.pct_samples_with_any_violation.iloc[0]) if len(r) else np.nan)
        ax.bar(x + (i - 0.5) * w, v, w, color=c, edgecolor="white", lw=0.6, label=mod)
        # stagger the two labels vertically; at 100 % they would otherwise collide
        for xi, vv in zip(x + (i - 0.5) * w, v):
            if np.isfinite(vv):
                ax.text(xi, vv + (2.6 if i == 0 else 8.4), f"{vv:.1f}%",
                        ha="center", fontsize=6.4, color=tc, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(glab, fontsize=6.8)
    ax.set_ylabel("samples violating ≥ 1 feasibility constraint (%)")
    ax.set_ylim(0, 126)
    ax.legend(fontsize=6.6, loc="upper right")
    ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(b)  are the generated vectors possible?", loc="left", color=NAVY)
    fig.suptitle("The high-FAR forgery result came from infeasible feature vectors",
                 fontsize=9.2, fontweight="bold", color=NAVY, y=1.04)
    save(fig, "Fig14_attacks.png")

# ── Fig. 15  fusion gain with participant-level intervals ────────────
H2 = load("T_H2_fusion_paired_gain.csv")
if H2 is not None and len(H2):
    protos = [p for p in ["session", "random"] if p in set(H2.protocol)]
    fig, axes = plt.subplots(1, len(protos), figsize=(7.1, 2.8),
                             gridspec_kw=dict(wspace=0.70), squeeze=False)
    for k, pr in enumerate(protos):
        ax = axes[0][k]
        d = H2[H2.protocol == pr].reset_index(drop=True)
        y = np.arange(len(d))
        err = np.vstack([d.mean_diff_pp - d.ci_lo, d.ci_hi - d.mean_diff_pp])
        ax.errorbar(d.mean_diff_pp, y, xerr=err, fmt="none", ecolor="#333333",
                    lw=1.0, capsize=2.6)
        for yi, (v, z) in enumerate(zip(d.mean_diff_pp, d.ci_excludes_zero)):
            ax.plot(v, yi, "o", ms=5.6,
                    markerfacecolor=(GREEN if bool(z) else "white"),
                    markeredgecolor=(GREEN if bool(z) else GREY),
                    markeredgewidth=1.3, zorder=3)
        ax.axvline(0, color=RED, lw=1.0, ls=(0, (3, 2)))
        ax.set_yticks(y)
        ax.set_yticklabels([f"{r.fusion.replace('fusion-', '')}\nvs {r.baseline}"
                            for r in d.itertuples()], fontsize=6.0)
        ax.invert_yaxis()
        ax.set_xlabel("paired accuracy gain (pp)")
        ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
        ax.set_title(f"({'ab'[k]})  {pr}-blocked" if pr == "session"
                     else f"({'ab'[k]})  random", loc="left", color=NAVY,
                     fontsize=7.8)
    axes[0][0].plot([], [], "o", ms=5.6, markerfacecolor=GREEN,
                    markeredgecolor=GREEN, label="interval excludes zero")
    axes[0][0].plot([], [], "o", ms=5.6, markerfacecolor="white",
                    markeredgecolor=GREY, markeredgewidth=1.3,
                    label="interval includes zero")
    axes[0][0].legend(fontsize=6.4, loc="upper center",
                      bbox_to_anchor=(1.25, -0.24), ncol=2)
    fig.suptitle("Fusion gain over each single modality, with participants as "
                 "the sampling unit", fontsize=9.0, fontweight="bold",
                 color=NAVY, y=1.04)
    save(fig, "Fig15_fusion_gain.png")

# ── Fig. 16  prior-method baseline and cross-modality replication ────
I1 = load("T_I1_prior_baseline.csv"); I4 = load("T_I4_cross_modality.csv")
if I1 is not None and I4 is not None:
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.1),
                             gridspec_kw=dict(wspace=0.30, width_ratios=[1.45, 1.0]))
    ax = axes[0]
    methods = sorted(I1.method.unique())
    protos = ["random", "session", "day"]
    x = np.arange(len(methods)); w = 0.26
    for j, (pr, c) in enumerate(zip(protos, [BLUE, AMBER, RED])):
        v = [float(I1[(I1.method == m) & (I1.protocol == pr)].rank1_accuracy.mean())
             if len(I1[(I1.method == m) & (I1.protocol == pr)]) else np.nan
             for m in methods]
        ax.bar(x + (j - 1) * w, v, w, color=c, edgecolor="white", lw=0.5,
               label=pr if pr != "session" else "session-blocked")
        for xi, vv in zip(x + (j - 1) * w, v):
            if np.isfinite(vv):
                ax.text(xi, vv + 1.3, f"{vv:.1f}", ha="center", fontsize=5.7)
    ax.set_xticks(x)
    nice = {"Touchalytics-SVM-RBF": "Touchalytics\nSVM-RBF",
            "Touchalytics-kNN(k=1)": "Touchalytics\nkNN (k=1)",
            "Touchalytics-kNN(k=5)": "Touchalytics\nkNN (k=5)",
            "this-work-model-on-TA-inputs": "this work,\nsame inputs"}
    ax.set_xticklabels([nice.get(m, m) for m in methods], fontsize=6.0)
    ax.set_ylabel("rank-1 accuracy (%)"); ax.set_ylim(0, 88)
    ax.legend(fontsize=6.2, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.20))
    ax.grid(axis="y", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(a)  prior method under all three protocols (swipe)",
                 loc="left", color=NAVY, fontsize=7.6)

    ax = axes[1]
    d = I4[I4.comparison.notna()].reset_index(drop=True)
    y = np.arange(len(d))
    err = np.vstack([d.mean_diff_pp - d.ci_lo, d.ci_hi - d.mean_diff_pp])
    ax.errorbar(d.mean_diff_pp, y, xerr=err, fmt="none", ecolor="#333333",
                lw=1.0, capsize=2.8)
    for yi, (v, z) in enumerate(zip(d.mean_diff_pp, d.ci_excludes_zero)):
        ax.plot(v, yi, "o", ms=6.0,
                markerfacecolor=(GREEN if bool(z) else "white"),
                markeredgecolor=(GREEN if bool(z) else GREY), markeredgewidth=1.3,
                zorder=3)
        ax.text(float(d.ci_hi.iloc[yi]) + 0.6, yi, f"{v:+.2f}", va="center",
                fontsize=6.2, color=INK)
    ax.axvline(0, color=RED, lw=1.0, ls=(0, (3, 2)))
    ax.set_yticks(y)
    ax.set_yticklabels([str(c).split("|")[-1].replace("-minus-", " \u2212 ")
                        for c in d.comparison], fontsize=6.4)
    ax.invert_yaxis()
    ax.set_xlabel("paired difference (pp), keystroke dynamics")
    ax.grid(axis="x", alpha=0.22, lw=0.5); tidy(ax)
    ax.set_title("(b)  the protocol effect does not replicate on keystroke",
                 loc="left", color=NAVY, fontsize=7.6)
    fig.suptitle("A prior method reproduces the protocol ordering; a second "
                 "modality from the same participants does not",
                 fontsize=8.8, fontweight="bold", color=NAVY, y=1.06)
    save(fig, "Fig16_baseline_crossmodal.png")

print("=" * 70)
for m in made:
    print("  ->", FIG / m)
print(f"  {len(made)} figures at {DPI} dpi")
