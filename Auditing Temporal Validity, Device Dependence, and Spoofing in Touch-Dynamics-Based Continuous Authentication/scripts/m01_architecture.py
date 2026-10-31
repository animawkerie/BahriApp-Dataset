#!/usr/bin/env python3
"""
M01 — System architecture diagrams for the revised manuscript, 600 dpi.

Fig. 1  Deployment architecture, with every block marked EVALUATED or
        PROPOSED-ONLY, and each evaluated block carrying the system
        identifier (S1-S4) that produced its reported number.   [R2-4]
Fig. 2  The audited evaluation framework, which is the block diagram of
        Algorithm 1 in the manuscript.                          [R2-2, R3-1]

Both are drawn with explicit coordinates and measured text extents so that
nothing overlaps at any raster size.

    python m01_architecture.py <out-figdir>
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

FIG = Path(sys.argv[1]); FIG.mkdir(parents=True, exist_ok=True)
DPI = 600

NAVY, BLUE, AMBER, RED = "#1F3864", "#4C72B0", "#E8A33D", "#C44E52"
LBLUE, DBLUE, GREY, INK = "#A8C0DC", "#2E4D7B", "#6E6E6E", "#222222"
PAPER = "#FFFFFF"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.2,
    "savefig.dpi": DPI, "figure.dpi": DPI,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.04,
    "savefig.facecolor": PAPER, "figure.facecolor": PAPER,
})


def box(ax, x, y, w, h, title, lines=(), face="#FFFFFF", edge=NAVY,
        lw=0.9, title_size=7.0, body_size=6.1, title_color=NAVY, ls="-"):
    """A rounded block. Text is laid out from the top so lines never collide."""
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.008,rounding_size=0.016",
                                linewidth=lw, edgecolor=edge, facecolor=face,
                                linestyle=ls, zorder=2))
    n = len(lines)
    # vertical layout: title block then body lines, centred as a group
    th = 0.052 if n else 0.0
    bh = 0.040 * n
    top = y + h / 2 + (th + bh) / 2
    ax.text(x + w / 2, top - 0.022, title, ha="center", va="center",
            fontsize=title_size, fontweight="bold", color=title_color, zorder=3)
    for i, t in enumerate(lines):
        ax.text(x + w / 2, top - th - 0.020 - 0.040 * i, t, ha="center",
                va="center", fontsize=body_size, color=INK, zorder=3)


def arrow(ax, p, q, color=NAVY, lw=0.9, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7,
                                 linewidth=lw, color=color, linestyle=ls,
                                 shrinkA=0, shrinkB=0, zorder=1,
                                 connectionstyle=f"arc3,rad={rad}"))


def tag(ax, x, y, text, face, edge, color="#FFFFFF", size=5.5):
    ax.add_patch(FancyBboxPatch((x, y), 0.001, 0.001,
                                boxstyle=f"round,pad=0.012,rounding_size=0.010",
                                linewidth=0.7, edgecolor=edge, facecolor=face,
                                zorder=4))
    ax.text(x, y, text, ha="center", va="center", fontsize=size,
            fontweight="bold", color=color, zorder=5)


# ═══════════════════════════════════════════════════════════════════════
#  Fig. 1  Deployment architecture: evaluated vs proposed-only
# ═══════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(7.1, 4.35))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

ax.text(0.5, 0.975, "Touch-dynamics continuous authentication: what was evaluated, "
                    "and what is proposed only",
        ha="center", va="center", fontsize=8.6, fontweight="bold", color=NAVY)

# legend for the two block classes
ax.add_patch(FancyBboxPatch((0.055, 0.905), 0.022, 0.026,
                            boxstyle="round,pad=0.004,rounding_size=0.008",
                            linewidth=0.9, edgecolor=NAVY, facecolor="#EAF0F8"))
ax.text(0.088, 0.918, "evaluated in this work (system id in tab)", ha="left",
        va="center", fontsize=6.3, color=INK)
ax.add_patch(FancyBboxPatch((0.555, 0.905), 0.022, 0.026,
                            boxstyle="round,pad=0.004,rounding_size=0.008",
                            linewidth=0.9, edgecolor=GREY, facecolor="#F4F4F4",
                            linestyle=(0, (2.4, 1.6))))
ax.text(0.588, 0.918, "proposed only — not implemented, not evaluated", ha="left",
        va="center", fontsize=6.3, color=INK)

# ── row 1: sensing and feature extraction ──────────────────────────────
box(ax, 0.035, 0.690, 0.185, 0.150, "Touch sensing",
    ["swipe / tap events", "x, y, t, pressure"], face="#EAF0F8")
box(ax, 0.258, 0.690, 0.205, 0.150, "Session assembly",
    ["key validated 1:1 against", "startTime and endTime"], face="#EAF0F8")
box(ax, 0.501, 0.690, 0.205, 0.150, "Feature extraction",
    ["245 swipe / 165 tap", "provenance-graded"], face="#EAF0F8")
box(ax, 0.744, 0.690, 0.221, 0.150, "Feature-set hygiene",
    ["duplicate groups merged", "dead columns dropped"], face="#EAF0F8")

for a, b in [(0.220, 0.258), (0.463, 0.501), (0.706, 0.744)]:
    arrow(ax, (a, 0.765), (b, 0.765))
ax.text(0.8545, 0.663, "new in this revision", ha="center", va="center",
        fontsize=5.8, style="italic", color=RED)

# ── row 2: the four systems actually built ─────────────────────────────
#  One arrow in, one arrow out. A fan-out of curved connectors would cross
#  the panel banner and the boxes, so the panel border carries the grouping.
arrow(ax, (0.500, 0.690), (0.500, 0.612))

ax.add_patch(Rectangle((0.030, 0.288), 0.940, 0.324, linewidth=0.9,
                       edgecolor=BLUE, facecolor="#F7FAFD", zorder=0))

box(ax, 0.045, 0.330, 0.215, 0.235, "S1  multiclass",
    ["one model, all identities", "full feature set", "uncalibrated"],
    face="#FFFFFF", edge=BLUE)
box(ax, 0.283, 0.330, 0.215, 0.235, "S2  multiclass",
    ["one model, all identities", "full feature set", "probability-calibrated"],
    face="#FFFFFF", edge=BLUE)
box(ax, 0.521, 0.330, 0.215, 0.235, "S3  per-user",
    ["one verifier per identity", "full feature set", "uncalibrated"],
    face="#FFFFFF", edge=BLUE)
box(ax, 0.759, 0.330, 0.211, 0.235, "S4  per-user",
    ["one verifier per identity", "device cues removed", "calibrated + per-user tau"],
    face="#FFFFFF", edge=DBLUE, lw=1.6)
ax.text(0.8645, 0.585, "the pipeline this figure describes",
        ha="center", va="center", fontsize=6.0, style="italic", color=DBLUE)
ax.text(0.050, 0.306, "Every headline number in this paper names which of S1-S4 "
                      "produced it; they are not interchangeable.",
        ha="left", va="center", fontsize=6.3, color=BLUE)

arrow(ax, (0.1525, 0.288), (0.1525, 0.246))

# ── row 3: decision, and the proposed-only controls ────────────────────
box(ax, 0.045, 0.096, 0.215, 0.150, "Operating point",
    ["threshold frozen on", "validation, then fixed"], face="#EAF0F8")
box(ax, 0.283, 0.096, 0.215, 0.150, "Accept / reject",
    ["FAR and FRR reported", "at that frozen threshold"], face="#EAF0F8")
box(ax, 0.521, 0.096, 0.215, 0.150, "Freshness control",
    ["re-authentication policy", "on score decay"], face="#F4F4F4", edge=GREY,
    title_color=GREY, ls=(0, (2.4, 1.6)))
box(ax, 0.759, 0.096, 0.211, 0.150, "Liveness control",
    ["injection and replay", "detection at the sensor"], face="#F4F4F4",
    edge=GREY, title_color=GREY, ls=(0, (2.4, 1.6)))

arrow(ax, (0.260, 0.171), (0.283, 0.171))
arrow(ax, (0.498, 0.171), (0.521, 0.171), color=GREY, ls=(0, (2.4, 1.6)))
arrow(ax, (0.736, 0.171), (0.759, 0.171), color=GREY, ls=(0, (2.4, 1.6)))

ax.text(0.5, 0.030, "Replay of genuine sessions held out of fitting is accepted "
                    "99.72 % of the time (swipe, session-blocked), so the two greyed "
                    "controls are load-bearing\nfor deployment. They are "
                    "recommendations, not results, and are marked as such.",
        ha="center", va="center", fontsize=6.2, color=RED)

fig.savefig(FIG / "Fig01_deployment_architecture.png")
plt.close(fig)
print("  ->", FIG / "Fig01_deployment_architecture.png")


# ═══════════════════════════════════════════════════════════════════════
#  Fig. 2  The audited evaluation framework (block diagram of Algorithm 1)
# ═══════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(7.1, 4.75))
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

ax.text(0.5, 0.977, "The audited evaluation framework (Algorithm 1)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
ax.text(0.5, 0.942, "Stages run top to bottom. A stage that fails its assertion "
                    "halts the run; it never degrades silently.",
        ha="center", va="center", fontsize=6.5, color=INK)

stages = [
    ("A", "Provenance and repair", 0.800,
     ["validate the session key against the session's own start and end stamps",
      "convert timestamps by explicit epoch difference, range-asserted"]),
    ("B", "Feature-set hygiene", 0.645,
     ["merge exactly-duplicated columns into one input; drop constant columns",
      "flag low-cardinality participant-constant codes before any ablation"]),
    ("C", "Size-matched partitioning", 0.490,
     ["derive per-participant (n_train, n_val, n_test) from the constrained arm",
      "force every other protocol onto those same counts and participants"]),
    ("D", "Fit with a capacity guard", 0.335,
     ["record training accuracy for every arm; an underfit arm is never read",
      "as evidence about the data"]),
    ("E", "Decide, then measure", 0.180,
     ["freeze the threshold on validation; report FAR and FRR at that threshold",
      "report any swept EER separately and label it retrospective"]),
    ("F", "Infer on the right unit", 0.025,
     ["resample participants, not configurations or sessions",
      "pair every comparison within participant"]),
]
for sid, title, y, lines in stages:
    box(ax, 0.145, y, 0.700, 0.115, title, lines, face="#EAF0F8",
        title_size=7.3, body_size=6.2)
    ax.add_patch(FancyBboxPatch((0.075, y + 0.0275), 0.050, 0.060,
                                boxstyle="round,pad=0.004,rounding_size=0.012",
                                linewidth=0.9, edgecolor=NAVY, facecolor=NAVY,
                                zorder=2))
    ax.text(0.100, y + 0.0575, sid, ha="center", va="center", fontsize=8.0,
            fontweight="bold", color="#FFFFFF", zorder=3)

for y in (0.800, 0.645, 0.490, 0.335, 0.180):
    arrow(ax, (0.495, y), (0.495, y - 0.040))

# right-hand rail: the failure each stage prevents
rail = [
    (0.8575, "a collapsed session key"),
    (0.7025, "an ablation that removes a name, not a signal"),
    (0.5475, "a size effect read as a time effect"),
    (0.3925, "a capacity failure read as a distribution shift"),
    (0.2375, "a retrospective statistic read as an operating result"),
    (0.0825, "repeated sessions counted as independent people"),
]
ax.text(0.875, 0.905, "the failure this stage prevents", ha="left", va="center",
        fontsize=6.3, fontweight="bold", color=RED)
for y, txt in rail:
    ax.plot([0.845, 0.868], [y, y], color=RED, lw=0.7, zorder=1)
    ax.text(0.875, y, txt, ha="left", va="center", fontsize=5.9, color=RED,
            wrap=True)

fig.savefig(FIG / "Fig02_audit_framework.png")
plt.close(fig)
print("  ->", FIG / "Fig02_audit_framework.png")
print(f"  2 architecture diagrams at {DPI} dpi")
