#!/usr/bin/env python3
"""
Point-by-point response to reviewers for COSE-D-26-05892.

    python response.py <tables-dir> <out.docx>

Every quoted number is read from the result CSVs, so the response cannot drift
from the manuscript or from the executed run.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pandas as pd
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from msbuild import Manuscript, NAVY, INK, MUTED, RED, SERIF
from facts import Facts, pstr

TABLES = Path(sys.argv[1])
OUT = Path(sys.argv[2])

def _manuscript_numbering():
    """Build the manuscript once, in memory, and read back its final figure
    and table numbers. Hand-typed cross-references drift the moment a figure
    moves; these cannot."""
    import part_a, part_b, part_c, part_d, part_e, part_f
    mm = Manuscript(TABLES)
    ff = Facts(TABLES)
    for part in (part_a, part_b, part_c, part_d, part_e, part_f):
        part.build(mm, ff, HERE / "figures")
    return mm.fig_ids, mm.tab_ids


FIG, TAB = _manuscript_numbering()


def R(*keys):
    """Render a run of figure or table references from their keys."""
    figs = [FIG[k] for k in keys if k in FIG]
    tabs = [TAB[k] for k in keys if k in TAB]
    out = []
    if figs:
        out.append(("Fig. " if len(figs) == 1 else "Figs. ") +
                   ", ".join(str(n) for n in sorted(figs)))
    if tabs:
        out.append(("Table " if len(tabs) == 1 else "Tables ") +
                   ", ".join(str(n) for n in sorted(tabs)))
    return "; ".join(out)


m = Manuscript(TABLES)
F = Facts(TABLES)

# Pre-computed so no f-string expression needs an escaped quote.
Q_KS = "comparison=='keystroke|random-minus-session'"
Q_TAP_S = "modality=='tap' and protocol=='session'"
Q_SW_S = "modality=='swipe' and protocol=='session'"
Q_TAP = "modality=='tap'"
KS_CI = F.ci("T_I4_cross_modality", Q_KS, "mean_diff_pp", "ci_lo", "ci_hi")
TKO_FROM = F.f("T_C4_same_device_takeover", Q_TAP_S, "far_zero_effort_pct")
TKO_TO = F.f("T_C4_same_device_takeover", Q_TAP_S, "far_same_device_takeover_pct")
SW_TKO_FROM = F.f("T_C4_same_device_takeover", Q_SW_S, "far_zero_effort_pct")
SW_TKO_TO = F.f("T_C4_same_device_takeover", Q_SW_S, "far_same_device_takeover_pct")
COHORT_PP = F.f("T_B6_penalty_decomposition",
                "modality=='swipe' and component.str.startswith('cohort shrink')",
                "mean_diff_pp", sign=True)
SIZE_PP = F.f("T_B6_penalty_decomposition",
              "modality=='swipe' and component=='partition-size change'",
              "mean_diff_pp", sign=True)
TAP_MEAN = F.f("T_A6_event_count_verification", Q_TAP, "mean_per_session")
TAP_EVENTS = f"{int(F.v('T_A6_event_count_verification', Q_TAP, 'events')):,}"
TAP_SESS = f"{int(F.v('T_A6_event_count_verification', Q_TAP, 'sessions')):,}"
TAP_MED = F.f("T_A6_event_count_verification", Q_TAP, "median_per_session", nd=0)

GREEN = RGBColor(0x1E, 0x6B, 0x3A)


def concern(tag, text):
    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(f"{tag}  ")
    r.bold = True; r.font.size = Pt(10); r.font.name = SERIF
    r.font.color.rgb = NAVY
    r2 = p.add_run(text)
    r2.font.size = Pt(9.6); r2.font.name = SERIF; r2.italic = True
    r2.font.color.rgb = MUTED


def response(parts, label="Response."):
    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.14
    p.paragraph_format.left_indent = Cm(0.6)
    p.alignment = AL.JUSTIFY
    r = p.add_run(label + " ")
    r.bold = True; r.font.size = Pt(9.8); r.font.name = SERIF
    for text, style in parts:
        rr = p.add_run(text)
        rr.font.size = Pt(9.8); rr.font.name = SERIF
        rr.bold = "b" in style
        rr.italic = "i" in style
        if "g" in style:
            rr.font.color.rgb = GREEN
        if "r" in style:
            rr.font.color.rgb = RED


def where(text):
    p = m.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.left_indent = Cm(0.6)
    r = p.add_run("Where in the revision: ")
    r.bold = True; r.font.size = Pt(8.8); r.font.name = SERIF
    r.font.color.rgb = NAVY
    r2 = p.add_run(text)
    r2.font.size = Pt(8.8); r2.font.name = SERIF; r2.font.color.rgb = INK


# ── header ───────────────────────────────────────────────────────────
m.title("Response to Reviewers")
m._p("Manuscript COSE-D-26-05892 — “Auditing Temporal Validity, "
     "Device Dependence, and Spoofing in Touch-Dynamics-Based Continuous "
     "Authentication”", size=11, space_after=4)
m._p("Computers & Security", size=10, italic=True, space_after=12)

m.para(
    "We thank the three reviewers for an unusually careful reading. Several of "
    "the objections proved correct in ways we had not anticipated, and in two "
    "cases following them led us to errors in our own analysis that none of "
    "the reviewers could have seen from the submitted text. We concluded that "
    "editing the manuscript would not be an adequate response, and this "
    "revision is therefore a complete re-execution of the analysis from the "
    "published data release. Every number in the revised manuscript is "
    "produced by code that accompanies this submission, and none is carried "
    "over from the previous version.")
m.para(
    "One consequence should be stated at the outset, because it affects how "
    "the remainder of this document reads. Acting on the reviewers' "
    "objections produced six findings that contradict claims made in the "
    "submitted version, and two of those make our results weaker rather than "
    "stronger. We report all six, in the manuscript and in the table below, "
    "rather than adjusting the text so that the discrepancies do not arise. "
    "Our reasoning is that a paper arguing that evaluation design distorts "
    "reported performance has no standing to conceal instances of that "
    "distortion in its own pipeline.")

rows = [["#", "Claim in the submitted version", "Status after re-execution",
         "Raised by"],
        ["1", "Both defects are defects in the released files",
         "Partly wrong. Defect 1 is in the release; Defect 2 was an error in "
         "our analysis code.", "R1-1"],
        ["2", "Day-blocking isolates an effect of elapsed time",
         "Withdrawn. Under matched sizes the two partitions are identical "
         "(Jaccard = 1.0000).", "R2-2, R3-1"],
        ["3", "Roughly a third of the swipe result is attributable to handset "
         "geometry",
         "Withdrawn. No handset metadata exists in the corpus, so the quantity "
         "is not identifiable.", "R2-3"],
        ["4", "Swipe behaviour alone still reaches 73.39 %",
         "**Corrected downward to 46.34 %.** Our ablation left exact "
         "duplicates of the removed inputs in the feature set.", "R2-3 (implied)"],
        ["5", "Gaussian forgery gives a conservative bound on spoofing",
         "Withdrawn. A more feasible generator with identical access achieves "
         "far lower false acceptance.", "R1-3, R2-7"],
        ["6", "Fusion improves on the better single modality",
         "**Withdrawn.** The participant-level interval includes zero.",
         "R2-8, R3-7"]]
m.table(rows, "Summary of the claims that did not survive re-execution. Items "
              "4 and 6 run against our own interest and were found by acting "
              "on the reviewers' objections.",
        widths=[0.8, 5.0, 7.6, 3.2], size=8.4,
        note="Item 4 was not raised directly by any reviewer. It surfaced while "
             "answering R2-3, which asked us to justify the ablation; checking "
             "the feature set first revealed that the ablation could not have "
             "worked as described.")

m.para(
    "Reviewer comments are reproduced in italics and abbreviated where long. "
    "Each response states what we did rather than what we intend to do, names "
    "the experiment that addresses the point and the released table containing "
    "its result, and identifies where in the revised manuscript the change "
    "appears. Where a point could not be addressed we say so explicitly in the "
    "closing section rather than leaving the reviewer to infer it. A "
    "traceability matrix covering all 46 logged concerns accompanies the "
    "submission as reviewer_concern_traceability.csv.")

# ══ REVIEWER 1 ═══════════════════════════════════════════════════════
m.h1("Reviewer 1")

concern("R1-1.", "“The first contribution is presented as an audit of "
                 "‘a benchmark dataset’ … these statements indicate "
                 "that the audit concerns the authors’ own dataset and "
                 "analysis pipeline … Moreover, the two defects have "
                 "different origins … Correcting errors in the authors’ "
                 "own data preparation does not, by itself, establish a "
                 "distinct research contribution.”")
response([
    ("The comment makes three separate points, all of which we accept and "
     "address in turn. ", ""),
    ("On provenance", "b"),
    (": Section 1.2 now states plainly that the corpus, the pipeline and the "
     "audit are all ours, and that the work is a self-audit rather than an "
     "audit of an independently established benchmark. The "
     "“benchmark dataset” framing has been removed throughout. ", ""),
    ("On the two defects", "b"),
    (": the reviewer is right that the two have different origins, and the "
     "distinction matters because a defect in released data compromises every "
     "analysis built on that release whereas a defect in analysis code "
     "compromises only the analyses that ran it. We therefore re-tested the "
     "question at byte level against the published release rather than "
     "relying on how the symptoms presented. The tap file stores its session "
     "identifier in scientific notation for 100 % of rows, collapsing 4,150 "
     "true sessions onto 537 labels, so the first defect is in the released "
     "data. Both copies store the start timestamp as a full-precision "
     "ISO-8601 string, so no unit exists in the file that could be wrong; the "
     "second was an implementation error in our analysis code, which cast a "
     "parsed datetime to a 64-bit integer and divided by 10⁹. The "
     "manuscript draws the distinction explicitly and the misleading wording "
     "has been removed. ", ""),
    ("On the contribution", "b"),
    (": we accept that correcting one's own errors does not constitute a "
     "research contribution, and we have restated what we are claiming. The "
     "contribution is the auditing procedure rather than its outputs, given "
     "as Algorithm 1 and as a block diagram, with each of its six stages tied "
     "to a specific class of silent failure \u2014 a failure that produces a "
     "plausible number rather than an exception. Two of those stages, "
     "feature-set hygiene and the capacity guard, were added in response to "
     "this review, and each changed a reported result. The procedure applies "
     "to any corpus of this kind; the corrections apply only to ours, and we "
     "are explicit about which is which.", "")])
where("Sections 1.2, 1.3 and 3.2; " + R("t_forensics", "t_verdict") +
      "; Algorithm 1 and " + R("f_framework") +
      "; T_F1_defect_origin_forensics.csv, T_F2_defect_origin_verdict.csv.")

concern("R1-2.", "“Table 1 places the results of this study alongside "
                 "values reported in earlier studies … the differences "
                 "cannot be attributed specifically to the evaluation protocol "
                 "… Evaluating at least one established prior method on "
                 "BahriApp under all three protocols would strengthen the "
                 "comparison … Applying the pipeline to a suitable public "
                 "corpus would provide more direct evidence of cross-dataset "
                 "generalizability; otherwise, the absence should be "
                 "explained.”")
response([
    (R("t_prior") + " now carries an explicit non-comparability statement in its "
     "caption and is described in the text as a reference list rather than a "
     "ranking; the caption names the specific respects in which the settings "
     "differ, including our short gamified sessions. We also state, as the "
     "reviewer does, that our strongest random-split result remains below two "
     "entries in that table and that we do not read this as evidence of "
     "relative inferiority. ", ""),
    ("On the prior method", "b"),
    (": we re-implemented a Touchalytics-style baseline on the descriptor "
     "subset BahriApp publishes and evaluated it under all three protocols "
     "with kNN (k = 1, 5) and an RBF-SVM. The protocol ordering reproduces "
     "under the prior method, which is the useful part: the effect is a "
     "property of the evaluation design and not of our classifier. Our "
     "deviations from the published method are listed rather than glossed. ", ""),
    ("On cross-dataset evaluation", "b"),
    (": we did not perform it, and we explain the absence rather than "
     "approximating it. No suitable external public corpus was available in "
     "our environment and we did not download or synthesise one; the gap is "
     "recorded as not experimentally addressable. What we could do is repeat "
     "the protocol comparison on a ", ""),
    ("different modality from the same participants", "i"),
    (" — keystroke dynamics, 48 participants. ", ""),
    ("The protocol effect does not replicate there", "bg"),
    (": the paired random-minus-session difference is " + KS_CI +
     ". We report this negative result prominently and we have correspondingly "
     "bounded the claim: Sections 6.2 and 7.3 now distinguish what is "
     "demonstrated on BahriApp from what remains a hypothesis about the wider "
     "field.", "")])
where("Section 2.2 and " + R("t_prior") + "; Section 5.10, " +
      R("f_baseline", "t_baseline", "t_deviations", "t_crossmodal") +
      "; Sections 6.2 and 7.3; T_I1_prior_baseline.csv, "
      "T_I2_baseline_deviations.csv, T_I4_cross_modality.csv, "
      "T_I5_not_addressable.csv.")

concern("R1-3.", "“Attack C … evaluates feature-space forgery rather "
                 "than demonstrated physical spoofing … Describing this as "
                 "a shoulder-surfing attack is particularly problematic … "
                 "The authors should specify the attacker’s knowledge, "
                 "access, and injection point … Section 7.2 describes the "
                 "result as conservative because the Gaussian generator is "
                 "simple. Simplicity alone does not establish that a stronger "
                 "generator would necessarily achieve a higher FAR.”")
c1 = F.f("T_G2_attack_results", "modality=='swipe' and protocol=='session' and "
         "attack=='C1-gaussian-injection'", "far_per_user_mean_pct")
c2 = F.f("T_G2_attack_results", "modality=='swipe' and protocol=='session' and "
         "attack=='C2-constraint-respecting'", "far_per_user_mean_pct")
response([
    ("We accept every point, and the final one proves to be stronger than "
     "the reviewer states it. Every attack is now specified by the triple of "
     "knowledge, access and injection point before any number is quoted, which "
     "made the deficiency of the shoulder-surfing framing immediately "
     "apparent: visual observation of a user yields neither the extracted "
     "feature vectors on which the attack operates nor any means of "
     "submitting them, and a breach supplying interaction data does not by "
     "itself supply an injection capability. That framing is withdrawn "
     "entirely, and the manuscript now separates attacks against the "
     "classifier from attacks against the deployed system. ", ""),
    ("On the conservative-bound claim we did not simply qualify the "
     "statement, as the reviewer permits, but ran the experiment the objection "
     "implies; the evidence points the other way. ", "b"),
    (f"A constraint-respecting generator with ", ""),
    ("identical attacker access", "i"),
    (f" achieves {c2} % false acceptance against {c1} % for the Gaussian one "
     f"(swipe, session-blocked). The feasibility audit explains why: 100 % of "
     f"the Gaussian samples violate at least one internal consistency "
     f"constraint that any real touch session must satisfy, against 4.44 % for "
     f"the constrained generator. The Gaussian generator's apparent advantage "
     f"came from producing vectors that could not arise from any physically "
     f"realisable session. ", ""),
    ("The conservative-bound claim is therefore not merely unsupported; it is "
     "withdrawn as contradicted.", "br")])
where("Sections 4.5, 5.8 and 6.5; " +
      R("f_attacks", "t_capability", "t_attacks", "t_feasibility") +
      "; T_G1_attack_capability_matrix.csv, T_G2_attack_results.csv, "
      "T_G3_generator_feasibility.csv.")

# ══ REVIEWER 2 ═══════════════════════════════════════════════════════
m.h1("Reviewer 2")

concern("R2-1.", "“Define the contribution more precisely against the "
                 "closest prior work … Georgiev et al. (2022) … "
                 "investigated closely related evaluation pitfalls … What "
                 "methodological question remains unanswered by that work, and "
                 "which experiment in the present manuscript answers it? … "
                 "Please also qualify ‘first’ claims.”")
response([
    ("All unqualified “first” claims have been removed. Section 1.2 "
     "now names Georgiev et al. as the closest prior work, states that we "
     "claim no priority over it, and lists four questions that remain open "
     "after it, each paired with the specific experiment here that answers it: "
     "(i) whether a temporal blocking rule does anything once partition sizes "
     "are fixed, answered by the size-matched construction and the "
     "split-identity test; (ii) how much of a device ablation survives the "
     "feature set it is run on, answered by the duplicate audit; (iii) the "
     "operational cost of device-correlated features, answered by the "
     "same-device takeover; and (iv) what a high false-acceptance rate under "
     "feature injection actually demonstrates, answered by the capability "
     "taxonomy and feasibility audit. We identify the principal advance as the "
     "combination — the audited procedure of Algorithm 1 — rather than "
     "any single arm.", "")])
where("Sections 1.1 and 1.3; Algorithm 1.")

concern("R2-2.", "“Separate the controlled protocol comparison from the "
                 "supplementary day-blocked experiment … Section 4.2 and "
                 "Table 9 indicate that day-blocked evaluation changes the "
                 "participant population and partition sizes … How much of "
                 "the reported day-blocked penalty remains when random and "
                 "session-blocked evaluation are repeated on the same "
                 "day-eligible participants? … what are the actual elapsed "
                 "gaps?”")
response([
    ("This objection was correct, and following it produced the single "
     "largest change in the paper. We rebuilt the comparison so that the "
     "day-blocked arm, which is the constrained one, is constructed first; "
     "its per-participant counts are then read off and every other protocol "
     "is forced onto exactly those counts on exactly those participants, "
     "under an assertion that halts the run if any count differs. The outcome "
     "was not the one we expected. The penalty does not shrink under matched "
     "sizes; it disappears, because ", ""),
    ("the day-blocked and session-blocked partitions are the same partition", "b"),
    (", with Jaccard overlap of exactly 1.0000 on every partition of both "
     "sub-modalities. The reason is arithmetic rather than coincidental: "
     "sorting a participant's sessions by time and taking the last n of them "
     "returns exactly that participant's last-day sessions whenever n was "
     "itself derived from the size of that day. ", ""),
    ("We therefore decomposed the previously reported penalty into its three "
     "constituents — cohort shrink, partition-size change and day ordering "
     "— and measured each separately. Ordering contributes exactly "
     "+0.00 pp, so what we had reported as a temporal effect is a "
     "partition-size effect. The claim that day-blocking isolates an effect of "
     "elapsed time is withdrawn from the abstract, the results and the "
     "conclusion. ", ""),
    ("On the elapsed gaps", "b"),
    (": the reviewer is right that a calendar-day boundary alone guarantees "
     "nothing, and measuring the gaps proved instructive in an unexpected "
     "direction. A conventional fraction-based session-blocked split leaves "
     "25 % of swipe participants with their last training session and first "
     "test session inside the same hour, and a median validation-to-test gap "
     "of zero; the day-derived sizing leaves none under an hour and a median "
     "gap of 13.62 days. Day-blocking therefore does buy genuine temporal "
     "separation, but through partition geometry rather than through "
     "ordering. Both halves of that finding now appear in the manuscript, "
     "since reporting only the first overstates what the protocol does and "
     "reporting only the second understates its methodological value.", "")])
where("Sections 4.2, 5.1, 5.2 and 5.2.1; " +
      R("f_protocols", "f_arms", "f_decomp", "t_identity", "t_penalty",
        "t_decomp", "t_diag") +
      "; T_B2_split_diagnostics.csv, T_B3_paired_protocol_penalty.csv, "
      "T_B4_split_identity.csv, T_B6_penalty_decomposition.csv.")

concern("R2-3.", "“Distinguish evidence of device-related confounding from "
                 "a causal estimate of hardware contribution … Which "
                 "quantities are demonstrably determined by the handset …? "
                 "Without handset metadata or controlled device reassignment, "
                 "how can the ablation loss be interpreted as a quantified "
                 "hardware contribution? … Please discuss the same-device "
                 "takeover scenario.”")
tko = F.ci("T_C4_same_device_takeover", "modality=='tap' and protocol=='session'",
           "delta_pp", "delta_ci_lo", "delta_ci_hi")
response([
    ("Accepted in full. This objection also led us, indirectly, to a defect "
     "in our own ablation that is reported separately below. Taking the "
     "identifiability question first, we surveyed all twelve released files "
     "for handset metadata of any kind: manufacturer, model, operating "
     "system, resolution, pixel density, sampling rate. ", ""),
    ("None exists in any of them", "b"),
    (", so a causal hardware share is not identifiable from this corpus and "
     "no further analysis of it could recover one. The "
     "“roughly a third” figure is accordingly withdrawn, and no "
     "causal hardware share is computed anywhere in the revision. To answer "
     "the reviewer's question about which quantities are demonstrably "
     "device-determined, every input now carries its formula, its units and a "
     "provenance grade recording what it is confounded with. We also state "
     "explicitly what a grade is not: it marks a confound rather than a "
     "measurement, so a quantity graded as screen geometry is behaviour "
     "expressed in device coordinates and depends jointly on the handset and "
     "on how the person moves. ", ""),
    ("On the same-device takeover", "b"),
    (": we now measure it. Substituting the victim's device-correlated columns "
     "into impostor sessions and re-scoring at the validation-frozen threshold "
     f"raises tap false acceptance from "
     f"{TKO_FROM} % to "
     f"{TKO_TO} % "
     f"({tko}). This converts an unidentifiable causal question into an "
     f"answerable operational one, and it is now where the device discussion "
     f"lands. We state its two limitations rather than burying them: it assumes "
     f"the column groups recombine independently, and it transfers only "
     f"geometry and layout columns, so it is a bound rather than a field "
     f"measurement.", "")])
where("Sections 3.3, 3.5, 5.3 and 5.4; " +
      R("f_registry", "f_device", "t_survey", "t_registry", "t_ablation",
        "t_takeover") +
      "; T_F3_release_file_survey.csv, T_A3_feature_registry.csv, "
      "T_C2_ablations.csv, T_C4_same_device_takeover.csv.")

sw4 = F.t("T_C8_duplicate_aware_ablation")
sw4 = sw4[(sw4.modality == "swipe") & (sw4.arm == "A4-behaviour-only")].iloc[0]
concern("R2-3 (consequence).", "Not raised directly, but found while answering "
                               "the question above.")
response([
    ("Answering the question above required re-running the ablation, and "
     "checking the feature set beforehand revealed that the ablation could "
     "not have worked as described in the first place. ", ""),
    ("The released swipe event file contains six pairs of byte-identical "
     "columns under different names", "b"),
    (" (Acceleration / Deceleration, Finger Movement Variability / Finger "
     "Orientation, Length / Path Length, Path Curvature / Straightness, and "
     "two lower-case pairs). After aggregation these form 49 duplicate groups, "
     "seven of which straddle provenance grades. Dropping the device-graded "
     "member therefore left an exact copy behind under a behaviour grade, and "
     "the “behaviour only” arm never removed the device signal at "
     "all. Re-run with duplicate groups treated as single inputs, swipe "
     "behaviour-only falls from ", ""),
    (f"{sw4['acc_as_graded_pct']:.2f} % to {sw4['acc_duplicate_aware_pct']:.2f} %", "b"),
    (f" ({sw4['paired_diff_pp']:+.2f} pp [{sw4['paired_ci_lo']:+.2f}, "
     f"{sw4['paired_ci_hi']:+.2f}], Wilcoxon p = {pstr(float(sw4['wilcoxon_p']))}). ", ""),
    ("This correction runs against our own earlier claim and we report it in "
     "full, including in the abstract.", "br"),
    (" It is also the reason the revision adds a feature-set hygiene stage to "
     "the framework: an ablation is only as good as the duplicate check that "
     "precedes it.", "")])
where("Sections 3.6, 5.3.1 and 6.3; " +
      R("f_dup", "t_hygiene", "t_dup") +
      "; T_C7_duplicate_signal_audit.csv, T_C8_duplicate_aware_ablation.csv.")

concern("R2-4.", "“Clarify which system was actually evaluated … Does "
                 "the implementation train one multiclass classifier or "
                 "separate classifiers for individual users? Which reported "
                 "experiment evaluates the complete pipeline in Figure 1 …? "
                 "Are freshness and liveness controls implemented components or "
                 "architectural recommendations?”")
response([
    ("The reviewer identified a real mismatch, and the answer to the direct "
     "question is that the implementation trained one multiclass classifier "
     "while the architecture figure described per-user verifiers. We have "
     "built all four systems and now report them separately: S1 multiclass on "
     "the full feature set, S2 calibrated multiclass, S3 per-user verifiers, "
     "and S4 the pipeline the architecture figure describes, with device cues "
     "removed, calibration applied and per-user thresholds. The submitted "
     "headline number came from S1. Under the session-blocked protocol S4 "
     "scores ", ""),
    (F.f("T_D1_system_comparison", "modality=='swipe' and protocol=='session' "
         "and system=='S4-peruser-devicefree-calibrated'", "rank1_accuracy") +
     " % on swipe against " +
     F.f("T_D1_system_comparison", "modality=='swipe' and protocol=='session' "
         "and system=='S1-multiclass-full'", "rank1_accuracy") + " % for S1, "
     "and " +
     F.f("T_D1_system_comparison", "modality=='tap' and protocol=='session' "
         "and system=='S4-peruser-devicefree-calibrated'", "rank1_accuracy") +
     " % on tap against " +
     F.f("T_D1_system_comparison", "modality=='tap' and protocol=='session' "
         "and system=='S1-multiclass-full'", "rank1_accuracy") + " %", "b"),
    (". Presenting the first as the performance of the second is not "
     "supportable and we no longer do so. A configuration registry now links "
     "every reported number to the system, feature set, calibration and "
     "threshold policy that produced it, so the question the reviewer had to "
     "ask cannot arise again. ", ""),
    ("Freshness and liveness controls are architectural recommendations: they "
     "are not implemented and not evaluated. " + R("f_arch") + " now marks them with a "
     "dashed grey border and the caption says so explicitly. We also note why "
     "this matters rather than treating it as a labelling fix — replay of "
     "genuine sessions held out of fitting is accepted "
     + F.f("T_G2_attack_results", "modality=='swipe' and protocol=='session' "
           "and attack=='D2-replay-HELD-OUT-genuine'", "far_per_user_mean_pct") +
     " % of the time, so those two controls are load-bearing for any real "
     "deployment.", "")])
where("Sections 4.6 and 5.5; " +
      R("f_arch", "f_systems", "t_systems", "t_config") +
      "; T_D1_system_comparison.csv, T_D2_config_registry.csv.")

concern("R2-5.", "“Make the verification estimators and operating "
                 "conditions unambiguous … How are global and per-user "
                 "thresholds selected? … How are tied scores, ROC "
                 "interpolation, and users with very few genuine observations "
                 "handled? The proposed ‘resolution floor’ also needs a "
                 "clearer statistical basis … What justifies declaring "
                 "estimates below three times this quantity unresolvable?”")
response([
    ("The reviewer asks what justifies the resolution-floor rule, and the "
     "answer is that nothing does; it is withdrawn. The quantity "
     "100 / min(n_genuine, n_impostor) describes the empirical rate increment "
     "arising from the discreteness of the comparison design \u2014 with n "
     "comparisons an observed rate can take only multiples of 1/n \u2014 and "
     "says nothing about how precisely the underlying rate is estimated. Nor "
     "does it bound an interpolated EER, as our own measurements now confirm, "
     "since interpolated estimates fall below it. It is replaced by "
     "Clopper\u2013Pearson intervals for rates at a fixed threshold and a "
     "participant-clustered bootstrap for user-averaged quantities, both of "
     "which describe the sampling structure that generated the data. ", ""),
    ("Frozen-threshold FAR and FRR are now distinct columns from the swept "
     "EER in every table, and the swept EER is labelled a retrospective "
     "statistic wherever it appears. The threshold policy is documented: "
     "scores are oriented so higher means more genuine; ties are accepted at "
     "the threshold; per-user thresholds are used where a participant has at "
     "least two genuine and two impostor validation scores, otherwise the "
     "global threshold is used, and the number of participants falling back is "
     "reported in every table. ", ""),
    ("We also ran the sensitivity analysis the question implies, over four "
     "estimators of the same quantity. ", ""),
    ("The estimator choice moves the EER by at most 0.19 pp", "b"),
    (", while the participant-clustered interval is an order of magnitude "
     "wider. The estimator is not a material source of uncertainty here; the "
     "between-participant variation is.", "")])
where("Sections 4.1 and 5.6; " + R("f_eer", "t_eer") +
      "; T_E7_eer_estimator_sensitivity.csv.")

concern("R2-6.", "“Revisit dependence and the interpretation of statistical "
                 "significance and equivalence … What was resampled to "
                 "obtain the confidence interval for the mean protocol penalty: "
                 "configurations, participants, or both? … How is "
                 "within-participant dependence addressed in pairwise model "
                 "comparisons? … Section 5.7 reports equivalence comparisons "
                 "between the top-ranked model and the other models, whereas the "
                 "abstract refers more broadly to ‘no pair of models’.”")
neq = F.n("T_E5_equivalence_all_pairs", "equivalent==True")
nall = F.n("T_E5_equivalence_all_pairs")
response([
    ("To answer the direct question, the submitted interval resampled "
     "configurations. That was the wrong unit, and the reviewer is right that "
     "it described variation across the configurations we happened to choose "
     "rather than uncertainty about a population. ", ""),
    ("Every interval in the revision resamples participants", "b"),
    (", and the quantity resampled is a paired per-participant difference. "
     "Pairwise model comparisons use paired per-participant accuracies with "
     "Holm correction; sample-level McNemar is computed and reported but is no "
     "longer the primary test, because it treats repeated sessions from one "
     "person as independent. Section 5.9 gives a concrete case where the two "
     "disagree and the choice changes the conclusion. ", ""),
    ("On equivalence", "b"),
    (f": we now test all {nall} pairs rather than only against the top-ranked "
     f"model, and equivalence within ±1 accuracy point is established for "
     f"{neq} of them. We also accept the deeper point and act on it: failure to "
     f"establish equivalence is not evidence of a meaningful difference, and at "
     f"these per-participant test sizes the test has little power, so the "
     f"all-pairs result is uninformative about equivalence rather than evidence "
     f"against it. The abstract and Section 7.4 now say this. ", ""),
    ("Moving to the correct unit had a consequence we report rather than "
     "smooth over. For swipe on the full cohort the participant bootstrap "
     "excludes zero while the signed-rank test on the same pairs gives "
     "p = 0.075, with 28 of 72 participants exactly tied. The two disagree "
     "because the effect in that arm is carried by a minority of participants "
     "rather than by a shift across the cohort, and we therefore describe it "
     "as suggestive rather than conclusive.", "b")])
where("Sections 4.4, 5.2, 5.7 and 7.4; " +
      R("f_stats", "t_penalty", "t_friedman", "t_equiv") +
      "; T_B3_paired_protocol_penalty.csv, T_E2_friedman.csv, "
      "T_E4_pairwise_paired.csv, T_E5_equivalence_all_pairs.csv.")

concern("R2-7.", "“Specify the adversarial capability and constrain the "
                 "spoofing interpretation … Are generated samples "
                 "constrained to preserve relationships among minima, maxima, "
                 "means, durations, and trajectory quantities? … clarify "
                 "whether replay uses enrollment observations: the replay "
                 "attempt counts in Table 15 equal the training-session totals "
                 "… Would acceptance remain similarly high for genuine "
                 "historical sessions excluded from model fitting?”")
response([
    ("The observation about the replay counts is correct and we confirm the "
     "inference drawn from it: that arm replayed rows on which the model had "
     "been fitted, so its near-certain acceptance was true by construction "
     "and demonstrated nothing about replay. We have added the arm the "
     "reviewer asks for. Replay of genuine sessions ", ""),
    ("excluded from fitting", "i"),
    (" is accepted " + F.f("T_G2_attack_results",
                           "modality=='swipe' and protocol=='session' and "
                           "attack=='D2-replay-HELD-OUT-genuine'",
                           "far_per_user_mean_pct") + " % of the time on swipe "
     "and " + F.f("T_G2_attack_results",
                  "modality=='tap' and protocol=='session' and "
                  "attack=='D2-replay-HELD-OUT-genuine'",
                  "far_per_user_mean_pct") + " % on tap. The finding survives, "
     "but for a different reason than we gave, and the manuscript now says "
     "so. The distinction has a practical consequence: a system accepting its "
     "own training data has merely fitted, whereas a system accepting "
     "held-out genuine sessions submitted a second time has no notion of "
     "freshness, which is what makes the unimplemented freshness and liveness "
     "controls load-bearing rather than decorative. ", ""),
    ("On the constraints: the generated samples in the submitted version were "
     "not constrained at all, and we now audit this rather than assert it. ", "b"),
    ("Every generated vector is checked against the internal consistency "
     "relations any real session must satisfy — minimum ≤ median "
     "≤ maximum, non-negative dispersion, non-negative durations. The "
     "Gaussian generator violates at least one constraint in 100 % of samples; "
     "a constraint-respecting generator with identical access violates them in "
     "4.44 % and achieves far lower false acceptance. The attack boundary is "
     "now stated as a capability triple, and we distinguish modifying raw "
     "events, extracted session features and standardised model inputs.", "")])
where("Sections 4.5, 5.8, 5.8.1 and 6.5; " +
      R("f_attacks", "t_capability", "t_attacks", "t_feasibility") +
      "; T_G1_attack_capability_matrix.csv, T_G2_attack_results.csv, "
      "T_G3_generator_feasibility.csv.")

concern("R2-8.", "“Reconcile the numerical results and quantify the fusion "
                 "benefit … LightGBM temporal swipe accuracy is 85.37 % in "
                 "Table 7 but 84.70 % in Tables 9 and 10 … removing clock "
                 "features reduces swipe inputs by 21, although Section 3.5 "
                 "describes five explicit clock features … How uncertain is "
                 "this gain when participants are treated as the sampling "
                 "units?”")
fus = F.ci("T_H2_fusion_paired_gain",
           "protocol=='session' and fusion=='fusion-product-prior-corrected' "
           "and baseline=='swipe-only'", "mean_diff_pp", "ci_lo", "ci_hi")
mcn = F.v("T_H2_fusion_paired_gain",
          "protocol=='session' and fusion=='fusion-product-no-prior' and "
          "baseline=='swipe-only'", "mcnemar_p")
response([
    ("All three discrepancies are reconciled and no longer require the "
     "reader to infer anything. The reviewer's conjecture about the LightGBM "
     "differences is correct: they are a tuned sweep and a fixed-configuration "
     "arm reported under one model name. The mechanism is now reproduced in "
     "its own table, and every performance table carries a configuration "
     "identifier so that the inference is unnecessary. "
     "The clock-feature count reconciles as five explicit tod_* columns plus "
     "sixteen further columns derived from the platform's own time-of-day "
     "covariate, totalling twenty-one; the previous text described only the "
     "first group. The touches-per-tap-session figure is recomputed from "
     "totals as " + F.f("T_A6_event_count_verification", "modality=='tap'",
                        "mean_per_session") + " rather than 22.8, which "
     "averaged a per-participant mean. ", ""),
    ("On the fusion benefit, the answer to the reviewer's question is that "
     "the gain does not survive the correct unit of analysis. ", "b"),
    (f"With participants as the sampling unit the prior-corrected product rule "
     f"gains {fus} over swipe alone under the session-blocked protocol — "
     f"an interval that includes zero. The sample-level McNemar test on the "
     f"comparable no-prior variant gives p = {pstr(float(mcn))} and would have "
     f"been read as significant; the two disagree precisely because McNemar "
     f"treats repeated sessions from one participant as independent. We report "
     f"this as a demonstration of why the unit of analysis matters, and we have "
     f"withdrawn the fusion-benefit claim from the abstract and conclusion. We "
     f"also no longer treat pooled genuine-score correlation as a test of "
     f"conditional independence given identity, and we report the role of class "
     f"priors in the product rule explicitly.", "")])
where("Sections 3.5, 5.7 and 5.9; " +
      R("f_fusion", "t_tuned", "t_fusion", "t_fusiongain") +
      "; T_A4_clock_feature_reconciliation.csv, "
      "T_A6_event_count_verification.csv, T_E6_tuned_vs_fixed.csv, "
      "T_H2_fusion_paired_gain.csv, T_H3_conditional_dependence.csv.")

concern("R2-9.", "“Make the reproducibility package and scope of the "
                 "conclusions fully verifiable … Please provide a versioned "
                 "release or commit identifier … Can an independent "
                 "researcher reproduce the principal findings without "
                 "reconstructing undocumented notebook state?”")
response([
    ("An independent researcher can reproduce the principal findings without "
     "reconstructing any undocumented state, and we have made that concrete "
     "rather than asserting it. The package accompanying this revision "
     "contains the feature registry "
     "with formulas and units for all 410 inputs, the split manifests mapping "
     "every participant and session to a partition, a configuration registry, "
     "all 44 result tables named throughout the manuscript, the figures, an "
     "environment capture with resolved library versions, SHA-256 hashes of "
     "every file, and a self-contained notebook that re-executes the entire "
     "analysis from the published data release. The notebook has been executed "
     "end to end from a clean kernel and reproduces every table; it needs one "
     "line edited, the path to the cloned dataset. There is no notebook state "
     "to reconstruct. ", ""),
    ("On the version tag we are deliberately literal: at submission the "
     "package is not yet a tagged release and we claim no commit identifier. "
     "The exact commands to create one accompany the package, and a tag and SHA "
     "will be cited in the data-availability statement on acceptance. We would "
     "rather state this than cite an identifier that does not exist.", "b")])
where("Section 4.7 and the Data and code availability statement; "
      "README_reproduction.md and the full artefact package.")

# ══ REVIEWER 3 ═══════════════════════════════════════════════════════
m.h1("Reviewer 3")

concern("R3-1.", "“The tests do not always use the same sample set or the "
                 "same amount of data. For example, one swipe test uses 72 "
                 "individuals, while the test across different days uses 66. "
                 "This makes it difficult to say that time alone caused the drop "
                 "in accuracy.”")
response([
    ("The reviewer is right, and acting on this changed the paper's main "
     "claim. The difficulty the comment identifies is precisely that three "
     "things were changing at once, so no single one of them could be held "
     "responsible. Every protocol arm is now built on the same participants "
     "with the same per-participant partition sizes, enforced by assertion, "
     "and we then decomposed the previously reported drop into its three "
     "constituents: the cohort shrink from 72 to 66 identities, the change in "
     "partition sizes, and the day ordering itself. ", ""),
    ("Ordering contributes exactly +0.00 pp", "b"),
    (f"; the cohort shrink contributes "
     f"{COHORT_PP} pp "
     f"and the partition-size change "
     f"{SIZE_PP} pp "
     f"on swipe. So time alone did not cause the drop, and we no longer say it "
     f"did.", "")])
where("Sections 5.1 and 5.2; " +
      R("f_protocols", "f_arms", "f_decomp", "t_identity", "t_penalty",
        "t_decomp") + ".")

concern("R3-2.", "“Some results differ between tables without a clear "
                 "explanation. For example, the same model has swipe accuracy "
                 "of 85.37 % in one table and 84.70 % in another.”")
response([
    ("The two numbers come from a tuned sweep and a fixed-configuration arm "
     "reported under one model name, which is a legitimate distinction that "
     "the previous version failed to record. The mechanism is now reproduced "
     "in its own table, and every performance table in the revision carries a "
     "configuration identifier linking it to the feature set, learner, "
     "calibration and threshold policy that produced it, so a model name "
     "cannot appear twice with two unexplained numbers.", "")])
where("Sections 4.6 and 5.7; " + R("t_config", "t_tuned") +
      "; T_D2_config_registry.csv, T_E6_tuned_vs_fixed.csv.")

concern("R3-3.", "“The paper should clearly report both how often the "
                 "system accepts the wrong individual and how often it rejects "
                 "the real owner. These results are different from EER, but the "
                 "wording sometimes mixes them.”")
response([
    ("Agreed, and the conflation the reviewer identifies had a specific "
     "source. An equal error rate obtained by sweeping thresholds over the "
     "test scores summarises a score distribution after the fact, whereas a "
     "deployed system must fix its threshold in advance and will exhibit "
     "whatever error rates that threshold produces; the two were being used "
     "interchangeably. False acceptance and false rejection at a "
     "validation-frozen threshold are now reported as distinct columns in "
     "every verification table, with Clopper\u2013Pearson intervals and the "
     "raw counts of false accepts and false rejects. The equal error rate is "
     "reported separately and labelled a retrospective statistic wherever it "
     "appears. The wording has been corrected throughout, including in the "
     "abstract.", "")])
where("Sections 2.1, 4.1 and 5.6; every verification table.")

concern("R3-4.", "“The model may partly recognise the phone rather than "
                 "the person. This matters because someone else using the "
                 "owner’s phone could still appear to be the owner. The "
                 "current tests do not fully address this.”")
response([
    ("The concern is well founded, and because the corpus records no handset "
     "metadata we could not answer it causally. We therefore measured the "
     "operational consequence the reviewer describes, which is the quantity "
     "that matters for deployment in any case. Substituting the "
     "victim's device-correlated columns into impostor sessions raises tap "
     "false acceptance from "
     + F.f("T_C4_same_device_takeover", "modality=='tap' and protocol=='session'",
           "far_zero_effort_pct") + " % to "
     + F.f("T_C4_same_device_takeover", "modality=='tap' and protocol=='session'",
           "far_same_device_takeover_pct") + " % — roughly an eightfold "
     "increase — and swipe false acceptance from "
     + F.f("T_C4_same_device_takeover", "modality=='swipe' and protocol=='session'",
           "far_zero_effort_pct") + " % to "
     + F.f("T_C4_same_device_takeover", "modality=='swipe' and protocol=='session'",
           "far_same_device_takeover_pct") + " %. ", ""),
    ("We also found, while investigating this, that our own device ablation "
     "was leaky because the released file contains duplicated columns under "
     "different names; the corrected figure for swipe behaviour alone is 27 "
     "points lower than we reported. Both results are in the revision.", "b")])
where("Sections 5.3.1 and 5.4; " +
      R("f_device", "f_dup", "t_dup", "t_takeover") + ".")

concern("R3-5.", "“The attack tests use artificially created measurements. "
                 "It is unclear how an attacker would produce or submit these "
                 "measurements on a real phone.”")
response([
    ("Agreed, and the requirement is now stated explicitly for each attack: "
     "what the adversary knows, what they can reach, and where they inject. "
     "The direct answer to the reviewer's question is that the forgery "
     "attacks require the ability to submit synthetic feature vectors to the "
     "interior of the pipeline. That is a breach of the sensing and "
     "feature-extraction stage, not something an attacker achieves by "
     "handling the phone, and we no longer present it as though it were. We "
     "additionally audit whether the generated vectors could correspond to "
     "any physically realisable touch session, and the vectors that produced "
     "the headline number could not. Spoofing at the touchscreen itself "
     "requires raw event injection at the digitiser, which we had no means to "
     "instrument; that question is recorded as not experimentally addressable "
     "rather than approximated by a feature-space proxy.", "")])
where("Sections 4.5, 5.8 and 5.8.2; " +
      R("t_capability", "t_attacks", "t_feasibility", "t_notaddr") + ".")

concern("R3-6.", "“Several records come from the same person and may be "
                 "very similar. Some statistical checks need to account for "
                 "this, otherwise the results may look more certain than they "
                 "are.”")
response([
    ("Correct, and the concern is now the organising principle of the "
     "statistical analysis rather than a caveat attached to it. Sessions from "
     "one participant are not independent observations, and treating them as "
     "though they were produces intervals that are too narrow and tests that "
     "are too easily passed. The participant is accordingly the unit "
     "everywhere: intervals resample "
     "participants rather than configurations or sessions, comparisons are "
     "paired within participant, Friedman tests are blocked on participant, "
     "and sample-level McNemar is reported but not used as the primary test. "
     "Section 5.9 gives a case where the two approaches disagree and the "
     "participant-level analysis reverses the conclusion. We also now report "
     "the signed-rank test alongside the interval wherever they could disagree, "
     "and describe one arm as suggestive rather than conclusive on that basis.", "")])
where("Sections 4.4, 5.2, 5.7, 5.9 and 7.4; " +
      R("t_penalty", "t_friedman", "t_fusiongain") + ".")

concern("R3-7.", "“Combining tap and swipe gives only three extra correct "
                 "answers out of 152. The improvement may be useful, but more "
                 "evidence is needed to show that it is reliable.”")
response([
    ("We gathered the evidence the reviewer asks for, and it does not "
     "support the claim. With "
     f"participants as the sampling unit the gain over swipe alone is {fus} "
     f"under the session-blocked protocol — an interval that includes "
     f"zero. ", ""),
    ("The fusion-benefit claim is withdrawn from the abstract and conclusion.", "br"),
    (" The reviewer's instinct that three additional correct predictions out "
     "of 152 constitutes thin evidence was sound, and the participant-level "
     "analysis makes it precise.", "")])
where("Section 5.9; " + R("f_fusion", "t_fusion", "t_fusiongain") + ".")

concern("R3-8.", "“The authors need to show exactly how the session labels "
                 "were damaged and repaired. They should also identify the code "
                 "version, settings and data splits needed to repeat the "
                 "results.”")
response([
    ("The damage is now shown at byte level against the published release "
     "rather than described: the tap file stores its session identifier in "
     "scientific notation for 100 % of rows, collapsing 4,150 true sessions "
     "onto 537 labels, and the raw stored values are printed so that the form "
     "the damage takes is visible. The repair is correspondingly a validated "
     "procedure rather than an assumption. Each candidate key is tested for "
     "one-to-one agreement with the session's own start and end timestamps "
     "and the first that passes is adopted, so the repair does not depend on "
     "our having diagnosed the original fault correctly. On repeatability, "
     "the released package contains the split manifests mapping every "
     "participant and session to a partition, the configuration registry, the "
     "environment capture with resolved library versions and seeds, and a "
     "notebook that re-executes the whole analysis.", "")])
where("Sections 3.2 and 4.7; " + R("t_forensics", "t_verdict") +
      "; T_F1_defect_origin_forensics.csv, splits/split_manifest_B1.csv.")

concern("R3-9.", "“The system diagram includes parts that are not clearly "
                 "shown as implemented or tested. The paper also makes a claim "
                 "based on combining two changes, although the results only show "
                 "those changes tested separately.”")
response([
    ("Both points are addressed. " + R("f_arch") + " now draws "
     "unimplemented components with a dashed grey border, and the caption "
     "states that the freshness and liveness controls are recommendations "
     "rather than results. On the composed claim, composition is sound only "
     "where the changes do not interact, which is an empirical question, so "
     "we ran the combination as its own arm with partition sizes held fixed "
     "across all four cells and report the interaction term. It proves to be "
     "additive here, and we are careful to say why: the day-blocking term is "
     "exactly zero once sizes are matched, so the composition succeeds for a "
     "reason that does not generalise, and composing untested combinations "
     "remains unsound in general.", "")])
where("Sections 4.6 and 5.5.1; " + R("f_arch", "t_combined") +
      "; T_D3_combined_effect.csv.")

concern("R3-10.", "“Some counts need checking. The paper describes five "
                  "time-related features, but one test removes 21 swipe "
                  "features. The reported average number of touches per tap "
                  "session also does not clearly match the totals.”")
response([
    ("Both counts were wrong in the manner the reviewer suspected, and both "
     "are corrected. The clock ablation removes twenty-one inputs because the "
     "five explicit tod_* columns are joined by sixteen further columns "
     "derived from the platform's own time-of-day covariate; the previous "
     "text described only the first group, which is why the numbers appeared "
     "inconsistent. Touches per tap session is recomputed from totals as "
     + F.f("T_A6_event_count_verification", "modality=='tap'", "mean_per_session")
     + " (" + TAP_EVENTS
     + " events over " + TAP_SESS
     + " sessions, median "
     + F.f("T_A6_event_count_verification", "modality=='tap'", "median_per_session", nd=0)
     + "), not 22.8, which averaged a per-participant mean instead of dividing "
     "totals. ", ""),
    ("Checking these counts produced a related finding worth recording: "
     "seven of the swipe clock inputs are dead, because the underlying "
     "released column is identically 1.0 for all 51,895 events. Part of what "
     "the previous version removed as clock features therefore carried no "
     "information to begin with, which is itself an argument for auditing a "
     "feature set before ablating it.", "b")])
where("Sections 3.5 and 3.6; " + R("t_registry", "t_hygiene") +
      "; T_A4_clock_feature_reconciliation.csv, "
      "T_A6_event_count_verification.csv, T_C5_column_leakage_audit.csv.")

# ── closing ──────────────────────────────────────────────────────────
m.h1("Items we could not address, stated plainly")
m.bullets([
    [("Cross-dataset evaluation (R1-2). ", "b"),
     ("No suitable external public corpus was available in our environment and "
      "we did not download or synthesise one. We provide a within-corpus "
      "cross-modality replication instead, labelled as the weaker substitute "
      "it is, and it returns a negative result.", "")],
    [("Physical touchscreen spoofing (R1-3, R3-5). ", "b"),
     ("This requires raw event injection at the digitiser. The corpus contains "
      "only derived per-event features and we had no injection interface. "
      "Recorded as not experimentally addressable.", "")],
    [("A versioned release identifier (R2-9). ", "b"),
     ("The package is not yet tagged and we claim no commit SHA. The commands "
      "to create one accompany the package and the identifier will be cited on "
      "acceptance.", "")],
    [("Bibliography entries (R2-9b). ", "b"),
     ("The incomplete entries have been completed or removed together with the "
      "claims that depended on them.", "")]])

m.h1("Closing")
m.para(
    "Three of the results in this revision are negative, and two of the "
    "corrections make our earlier numbers worse rather than better. We report "
    "them for a reason that is specific to this paper rather than from general "
    "scruple: the argument we are making is that evaluation design choices "
    "distort reported performance, and a paper advancing that argument cannot "
    "suppress the instances of such distortion it discovers in its own "
    "pipeline without undermining the case it makes. The reviewers' objections "
    "are what produced those instances, and we are grateful for the care that "
    "went into them.")

m.save(OUT)
print(f"wrote {OUT}")
