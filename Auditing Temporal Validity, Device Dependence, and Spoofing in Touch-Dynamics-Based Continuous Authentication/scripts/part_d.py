#!/usr/bin/env python3
"""Results."""
from pathlib import Path
import pandas as pd
from facts import pstr


def pct(v, r=None):
    return "" if pd.isna(v) else f"{v:.2f}"


def build(m, F, figdir):
    figdir = Path(figdir)
    m.h1("5. Results")
    m.para(
        "Unless stated otherwise, results are reported under the "
        "session-blocked protocol on the full cohort using system S1 for "
        "identification, with per-participant intervals obtained from a "
        "participant-clustered bootstrap. Every table names the source file in "
        "the released package from which it is generated, so that any figure in "
        "this section can be traced to the run that produced it.")

    # ── 5.1 split identity ───────────────────────────────────────────
    m.h2("5.1. Day-blocking and session-blocking are the same partition")
    m.para(
        "The first question is whether the day-blocked arm constitutes a "
        "distinct protocol once partition sizes are matched. It does not. "
        "Sorting a participant's sessions by time and taking the last n of them "
        "yields exactly that participant's last-day sessions whenever n was "
        "itself derived from the size of that day, so the two rules select the "
        "same indices by construction rather than by coincidence.")
    m.csv_table(
        "T_B4_split_identity.csv",
        "Split-identity test. For each partition of each sub-modality, the "
        "day-blocked index set is compared with the session-blocked index set "
        "built to the same per-participant sizes on the same participants. The "
        "overlap is exact in all six cases. Source: T_B4_split_identity.csv.",
        cols=["modality", "partition", "n_day", "n_session_matched",
              "n_intersection", "jaccard", "identical"],
        headers=["Modality", "Partition", "Day-blocked n", "Session-blocked n",
                 "Intersection", "Jaccard", "Identical?"],
        lead="{ref} reports the test.",
        key="t_identity", widths=[2.0, 2.0, 2.6, 2.8, 2.4, 2.0, 2.0],
        size=8.2, align_right={2, 3, 4, 5},
        fmt={"jaccard": lambda v, r: f"{v:.4f}",
             "identical": lambda v, r: "yes" if v else "no",
             "n_day": lambda v, r: f"{int(v):,}",
             "n_session_matched": lambda v, r: f"{int(v):,}",
             "n_intersection": lambda v, r: f"{int(v):,}"},
        note="This is an identity, not a coincidence. Sorting a participant's "
             "sessions by time and taking the last n of them yields exactly the "
             "last day's sessions when n was itself derived from that day's "
             "count. The claim in the previous version that day-blocking "
             "isolates an effect of elapsed time is therefore withdrawn.")

    # ── 5.2 the protocol effect that survives ────────────────────────
    m.h2("5.2. The protocol effect that survives, and its decomposition")
    m.para(
        "Section 5.1 removes one effect but does not remove the phenomenon "
        "that motivated the study. A protocol effect survives the matched "
        "construction, and what the matching now permits is an attribution of "
        "that effect to a cause.")
    m.figure(figdir / "Fig07_protocol_arms.png",
             "Protocol arms with per-participant partition sizes matched by "
             "construction. Error bars are the standard deviation over the five "
             "random-protocol seeds. The day-eligible session-blocked arm is "
             "identical to the day-blocked arm by the result of Section 5.1 and "
             "is labelled accordingly. Source: T_B1_protocol_results.csv.",
             lead="The four arms are plotted in {ref}.",
        key="f_arms")

    m.csv_table(
        "T_B3_paired_protocol_penalty.csv",
        "Paired protocol penalties with the participant as the sampling unit. "
        "Each row is a paired per-participant difference, bootstrapped over "
        "participants, with the Wilcoxon signed-rank test and Cohen's dz on the "
        "same pairs. The zero rows are the arithmetic consequence of Section "
        "5.1 and are retained to make that consequence explicit. Source: "
        "T_B3_paired_protocol_penalty.csv.",
        cols=["comparison", "n_users", "mean_diff_pp", "ci_lo", "ci_hi",
              "users_better", "users_worse", "users_tied", "wilcoxon_p",
              "cohens_dz"],
        headers=["Comparison", "n", "Mean diff (pp)", "CI lo", "CI hi",
                 "Better", "Worse", "Tied", "Wilcoxon p", "dz"],
        lead="{ref} gives the paired penalties with the participant as the sampling unit.",
        key="t_penalty", widths=[4.0, 0.8, 1.8, 1.3, 1.3, 1.2, 1.1, 1.0, 2.0, 1.1],
        size=7.6, align_right={1, 2, 3, 4, 5, 6, 7, 8, 9},
        fmt={"mean_diff_pp": lambda v, r: f"{v:+.2f}",
             "ci_lo": lambda v, r: f"{v:+.2f}",
             "ci_hi": lambda v, r: f"{v:+.2f}",
             "n_users": lambda v, r: f"{int(v)}",
             "users_better": lambda v, r: f"{int(v)}",
             "users_worse": lambda v, r: f"{int(v)}",
             "users_tied": lambda v, r: f"{int(v)}",
             "wilcoxon_p": lambda v, r: pstr(float(v)),
             "cohens_dz": lambda v, r: "" if pd.isna(v) else f"{v:.3f}"})

    sw_p = float(F.v("T_B3_paired_protocol_penalty",
                     "comparison=='swipe|B1|random-minus-session'", "wilcoxon_p"))
    sw_tied = int(F.v("T_B3_paired_protocol_penalty",
                      "comparison=='swipe|B1|random-minus-session'", "users_tied"))
    m.rich([
        ("The four arms do not carry equal evidential weight, and reporting "
         "them as though they did would overstate the weakest. ", ""),
        ("For swipe on the full cohort the participant bootstrap excludes zero, "
         "but the paired Wilcoxon test over the same 72 participants gives "
         f"p = {pstr(sw_p)}, with {sw_tied} participants exactly tied", "b"),
        (". The two procedures disagree in the manner anticipated in Section "
         "4.4: the effect in this arm is carried by a minority of participants "
         "with large differences rather than by a shift across the cohort, "
         "which the bootstrap registers and the signed-rank test does not. The "
         "remaining three arms show no such divergence. The defensible "
         "statement is therefore conditional rather than general \u2014 the "
         "protocol effect is clearly established for tap and for the "
         "day-eligible swipe cohort, and is suggestive but not conclusive for "
         "swipe on the full cohort \u2014 and we prefer that formulation to "
         "either statistic quoted alone.", "")])

    m.figure(figdir / "Fig08_penalty_decomposition.png",
             "Decomposition of the penalty previously attributed to calendar-day "
             "blocking into three components measured separately: the cohort "
             "shrink caused by day-eligibility, the change in per-participant "
             "partition sizes, and the day ordering itself. Error bars are "
             "participant-clustered bootstrap intervals. The ordering term is "
             "exactly zero, which is the arithmetic consequence of Section 5.1. "
             "Source: T_B6_penalty_decomposition.csv.",
             lead="The decomposition is plotted in {ref}.",
        key="f_decomp")
    m.csv_table(
        "T_B6_penalty_decomposition.csv",
        "The decomposition in numbers. Each component is a paired "
        "per-participant difference with its own interval. The total is the "
        "quantity the previous version reported as a day-blocking penalty. "
        "Source: T_B6_penalty_decomposition.csv.",
        cols=["modality", "component", "n_users", "mean_diff_pp", "ci_lo",
              "ci_hi", "wilcoxon_p"],
        headers=["Modality", "Component", "n", "Mean diff (pp)", "CI lo",
                 "CI hi", "Wilcoxon p"],
        lead="{ref} gives the same decomposition numerically.",
        key="t_decomp", widths=[1.8, 5.4, 1.0, 2.2, 1.6, 1.6, 2.0], size=7.8,
        align_right={2, 3, 4, 5, 6},
        fmt={"mean_diff_pp": lambda v, r: f"{v:+.2f}",
             "ci_lo": lambda v, r: f"{v:+.2f}",
             "ci_hi": lambda v, r: f"{v:+.2f}",
             "n_users": lambda v, r: f"{int(v)}",
             "wilcoxon_p": lambda v, r: pstr(float(v))})

    m.h3("5.2.1. What day-blocking is actually for")
    m.para(
        "Reporting Section 5.1 without what follows would mislead in the "
        "opposite direction, by implying that calendar-day blocking serves no "
        "purpose. The identity established there concerns the ordering rule, "
        "not the partition geometry. Day-blocking does not order sessions "
        "differently from size-matched session-blocking, but the day structure "
        "dictates how large each partition may be, and it is that geometry "
        "which determines whether the test partition is genuinely separated in "
        "time from the training partition. The split diagnostics settle the "
        "question directly.")
    m.csv_table(
        "T_B2_split_diagnostics.csv",
        "Split diagnostics with the elapsed gaps the partitions actually "
        "produce. Reviewer 2 asked whether a calendar-day boundary ensures a "
        "meaningful interval; the comparison with the conventional "
        "fraction-based split is the informative part. A conventional "
        "session-blocked split leaves a quarter of swipe participants with "
        "their last training session and first test session inside the same "
        "hour, and a median validation-to-test gap of zero. Source: "
        "T_B2_split_diagnostics.csv.",
        cols=["tag", "protocol", "users", "n_train", "n_val", "n_test",
              "session_overlap", "train_test_gap_days_median",
              "val_test_gap_days_median", "pct_users_gap_lt_1h"],
        headers=["Arm", "Protocol", "Users", "Train", "Val", "Test",
                 "Session overlap", "Train→test gap (d)",
                 "Val→test gap (d)", "Users < 1 h"],
        lead="The elapsed gaps each partition actually produces are given in {ref}.",
        key="t_diag", widths=[2.2, 1.7, 1.0, 1.3, 1.1, 1.1, 1.8, 2.3, 2.1, 1.6],
        size=7.4, align_right={2, 3, 4, 5, 6, 7, 8, 9}, query="seed==42",
        fmt={"users": lambda v, r: f"{int(v)}",
             "n_train": lambda v, r: f"{int(v):,}",
             "n_val": lambda v, r: f"{int(v):,}",
             "n_test": lambda v, r: f"{int(v):,}",
             "session_overlap": lambda v, r: f"{int(v)}",
             "train_test_gap_days_median": lambda v, r: f"{v:.2f}",
             "val_test_gap_days_median": lambda v, r: f"{v:.2f}",
             "pct_users_gap_lt_1h": lambda v, r: f"{v:.2f} %"},
        note="Both halves of this finding belong in any report of it. "
             "Day-blocking does buy genuine temporal separation, which "
             "fraction-based session-blocking does not reliably provide; and "
             "its accuracy penalty is caused by the smaller training partition, "
             "not by the elapsed time it creates.")

    # ── 5.3 device ───────────────────────────────────────────────────
    m.h2("5.3. Device dependence, and the ablation that did not work")
    m.para(
        "For the reason established in Section 3.3, no causal hardware share "
        "is computed anywhere in this paper. What can be measured is the "
        "behaviour of device-correlated proxies, and the ambiguity in that "
        "measurement must travel with it: a participant-constant value is "
        "equally consistent with a handset constant, a fixed application-layout "
        "constant and an invariant personal habit, and these are not separable "
        "without device metadata or controlled device reassignment. The "
        "ablation below should accordingly be read as describing what the "
        "model loses when a class of inputs is withdrawn, not as apportioning "
        "the result between the person and the handset.")
    m.figure(figdir / "Fig09_device.png",
             "(a) Staged ablation of device-correlated proxies under the "
             "session-blocked protocol. (b) The same-device takeover of Section "
             "5.4. Source: T_C2_ablations.csv, T_C4_same_device_takeover.csv.",
             lead="{ref} shows the staged ablation and the takeover result of Section 5.4 side by side.",
        key="f_device")
    m.csv_table(
        "T_C2_ablations.csv",
        "Staged ablation of device-correlated proxies, session-blocked. These "
        "are the arms as the provenance grades were assigned. Section 5.3.1 "
        "shows that the A4 row for swipe is wrong for a reason unrelated to the "
        "grading scheme, and gives the corrected figure. Source: "
        "T_C2_ablations.csv.",
        cols=["modality", "arm", "n_features", "train_accuracy",
              "rank1_accuracy", "far_at_frozen_tau_pct", "frr_at_frozen_tau_pct",
              "eer_user_mean_swept_pct"],
        headers=["Modality", "Arm", "Inputs", "Train acc (%)",
                 "Rank-1 (%)", "FARᶜ (%)", "FRRᶜ (%)",
                 "EERʳ per user (%)"],
        lead="{ref} gives the ablation arms as the provenance grades were assigned.",
        key="t_ablation", widths=[1.7, 4.0, 1.3, 2.0, 1.9, 1.7, 1.7, 2.3],
        size=7.6, query="protocol=='session'", align_right={2, 3, 4, 5, 6, 7},
        fmt={"n_features": lambda v, r: f"{int(v)}"},
        note="FARᶜ and FRRᶜ are measured at a threshold frozen on "
             "validation; EERʳ is swept retrospectively over the test "
             "scores and is not an operating result.")

    m.h3("5.3.1. The ablation removed a name, not a signal")
    dup = F.t("T_C8_duplicate_aware_ablation")
    sw4 = dup[(dup.modality == "swipe") & (dup.arm == "A4-behaviour-only")].iloc[0]
    m.rich([
        ("The arms above rest on the assumption identified in Section 3.6: "
         "that the columns assigned to a grade are the only columns carrying "
         "the signal that grade represents. For swipe the assumption fails. "
         "Seven aggregated duplicate groups straddle provenance grades, the "
         "most consequential being Finger Movement Variability, graded pixel "
         "scale, and Finger Orientation, graded behaviour, which are the same "
         "numbers under two names. Dropping the pixel-scale member therefore "
         "left an exact copy of it behind under a behaviour grade, so the "
         "behaviour-only arm never removed the pixel-scale signal at all and "
         "the figure it produced measured nothing. Re-running the same arms "
         "with duplicate groups collapsed to single inputs moves swipe "
         "behaviour-only from ", ""),
        (f"{sw4['acc_as_graded_pct']:.2f} % to {sw4['acc_duplicate_aware_pct']:.2f} %", "b"),
        (f", a paired difference of {sw4['paired_diff_pp']:+.2f} pp "
         f"[{sw4['paired_ci_lo']:+.2f}, {sw4['paired_ci_hi']:+.2f}] with "
         f"Wilcoxon p = {pstr(float(sw4['wilcoxon_p']))}. ", ""),
        ("This is a correction to our own earlier result and it runs against "
         "our own earlier claim.", "b"),
        (" Its evidential status also differs from the marginal arms of "
         "Section 5.2: here the participant bootstrap and the signed-rank test "
         "agree, and they agree decisively, so the correction is not itself "
         "conditional. Tap is unaffected on every arm, which is consistent "
         "with the duplication being an artefact of one file's export rather "
         "than a property of the feature design.", "")])
    m.figure(figdir / "Fig10_duplicate_aware_ablation.png",
             "The same ablation arms run twice: once with the provenance grades "
             "as assigned, and once with exactly-duplicated columns treated as "
             "single inputs. Bars are hatched for the as-graded arm so the "
             "comparison survives greyscale printing. Only the swipe "
             "behaviour-only arm moves, and it moves by 27 points. Source: "
             "T_C8_duplicate_aware_ablation.csv.",
             lead="The two sets of arms are compared in {ref}.",
        key="f_dup")
    m.csv_table(
        "T_C8_duplicate_aware_ablation.csv",
        "Duplicate-aware re-ablation. Both numbers are reported for every arm; "
        "neither is hidden, and the as-graded column is retained because the "
        "previously submitted results were computed with that grading. Source: "
        "T_C8_duplicate_aware_ablation.csv.",
        cols=["modality", "arm", "n_features_as_graded", "acc_as_graded_pct",
              "n_features_duplicate_aware", "acc_duplicate_aware_pct",
              "paired_diff_pp", "paired_ci_lo", "paired_ci_hi", "wilcoxon_p"],
        headers=["Modality", "Arm", "Cols", "As graded (%)", "Cols",
                 "Dup-aware (%)", "Paired diff (pp)", "CI lo", "CI hi",
                 "Wilcoxon p"],
        lead="{ref} gives both numbers for every arm.",
        key="t_dup", widths=[1.4, 3.0, 1.2, 1.7, 1.2, 1.6, 1.8, 1.1, 1.1, 2.5],
        size=7.4, align_right={2, 3, 4, 5, 6, 7, 8, 9},
        fmt={"n_features_as_graded": lambda v, r: f"{int(v)}",
             "n_features_duplicate_aware": lambda v, r: f"{int(v)}",
             "paired_diff_pp": lambda v, r: f"{v:+.2f}",
             "paired_ci_lo": lambda v, r: f"{v:+.2f}",
             "paired_ci_hi": lambda v, r: f"{v:+.2f}",
             "wilcoxon_p": lambda v, r: pstr(float(v))})

    m.h3("5.3.2. Dead columns, participant-constant codes, and a negative result")
    c5 = F.t("T_C5_column_leakage_audit")
    c6 = F.t("T_C6_leaky_group_cost")
    tapr = c6[c6.modality == "tap"].iloc[0] if len(c6[c6.modality == "tap"]) else None
    swr = c6[c6.modality == "swipe"].iloc[0] if len(c6[c6.modality == "swipe"]) else None
    m.para(
        "Duplication is not the only way a feature set can mislead an "
        "ablation, and the per-column audit finds two further problems. "
        f"{int(((c5.modality=='swipe') & c5.dead_column).sum())} swipe and "
        f"{int(((c5.modality=='tap') & c5.dead_column).sum())} tap inputs take a "
        "single value across the whole corpus and carry no information at all; "
        "all seven statistics of SN Swipe Time of Day Impact are dead because "
        "the underlying released column is identically 1.0 for all 51,895 swipe "
        "events, a placeholder rather than a measurement. Separately, the tap "
        "_targetSizeAre_ median, minimum and maximum columns take only ten "
        "distinct values across the corpus, never vary within 97.78 % of "
        "participants, and three of those ten values are held by exactly one "
        "participant each, so for six of ninety participants those columns are "
        "a literal name tag.")
    m.rich([
        ("These columns behave as identifiers, so the natural hypothesis is "
         "that they explain the tap device dependence reported above. The "
         "hypothesis is refuted. ", "b"),
        ("Fitted on their own, the flagged columns reach only "
         f"{swr['acc_leaky_only_pct']:.2f} % on swipe and "
         f"{tapr['acc_leaky_only_pct']:.2f} % on tap, against "
         f"{swr['acc_full_pct']:.2f} % and {tapr['acc_full_pct']:.2f} % for the "
         f"full sets; removing them moves accuracy to "
         f"{swr['acc_without_leaky_pct']:.2f} % and "
         f"{tapr['acc_without_leaky_pct']:.2f} % respectively. A per-participant "
         "code that identifies six of ninety people is a real defect in the "
         "feature set and should be removed, but it is not carrying the result, "
         "and the device dependence reported in this section and the next "
         "survives its removal. We report the audit in full because the "
         "question is a reasonable one for a reader to ask, and because the "
         "answer is instructive in both directions: the columns do leak, and "
         "removing them changes very little.", "")])
    m.csv_table(
        "T_C6_leaky_group_cost.csv",
        "Cost of the flagged participant-constant group, fitted alone and "
        "removed. The negative result is the informative one. Source: "
        "T_C6_leaky_group_cost.csv.",
        cols=["modality", "n_leaky_columns", "n_full_columns", "acc_full_pct",
              "acc_leaky_only_pct", "train_acc_leaky_only_pct",
              "acc_without_leaky_pct", "paired_delta_pp", "delta_ci_lo",
              "delta_ci_hi", "wilcoxon_p"],
        headers=["Modality", "Flagged", "Total", "Full (%)", "Flagged only (%)",
                 "Train acc (%)", "Without them (%)", "Paired Δ (pp)",
                 "CI lo", "CI hi", "Wilcoxon p"],
        lead="{ref} reports the cost of the flagged group, fitted alone and removed.",
        key="t_leaky", widths=[1.5, 1.5, 1.0, 1.3, 1.9, 1.6, 2.0, 1.7, 1.1, 1.1, 1.9],
        size=7.3, align_right={1, 2, 3, 4, 5, 6, 7, 8, 9, 10},
        fmt={"n_leaky_columns": lambda v, r: f"{int(v)}",
             "n_full_columns": lambda v, r: f"{int(v)}",
             "paired_delta_pp": lambda v, r: f"{v:+.2f}",
             "delta_ci_lo": lambda v, r: f"{v:+.2f}",
             "delta_ci_hi": lambda v, r: f"{v:+.2f}",
             "wilcoxon_p": lambda v, r: pstr(float(v))})

    # ── 5.4 takeover ─────────────────────────────────────────────────
    m.h2("5.4. Same-device takeover")
    m.para(
        "Section 3.3 establishes that the causal question about hardware "
        "cannot be answered with this corpus. An operational question can be, "
        "and both Reviewer 2 and Reviewer 3 identified the relevant one: what "
        "happens when an impostor operates the genuine user's own handset, and "
        "so inherits the victim's screen geometry while contributing their own "
        "behaviour? This is the scenario in which device-correlated features "
        "stop being a methodological nuisance and become a security "
        "liability, because the cue that normally distinguishes an impostor is "
        "exactly the cue they have acquired.")
    m.para(
        "We simulate it by substituting the victim's device-correlated columns "
        "into impostor sessions and re-scoring at the validation-frozen "
        "threshold. The substitution is artificial, and we treat the result as "
        "a bound rather than a measurement for reasons set out below the "
        "table.")
    m.csv_table(
        "T_C4_same_device_takeover.csv",
        "Same-device takeover. The increase is a paired per-participant "
        "difference with a participant-clustered interval. Source: "
        "T_C4_same_device_takeover.csv.",
        cols=["modality", "protocol", "n_users", "n_device_cols",
              "n_behaviour_cols", "far_zero_effort_pct",
              "far_same_device_takeover_pct", "delta_pp", "delta_ci_lo",
              "delta_ci_hi", "delta_p"],
        headers=["Modality", "Protocol", "Users", "Device cols", "Behav. cols",
                 "FAR own device (%)", "FAR victim device (%)",
                 "Δ (pp)", "CI lo", "CI hi", "p"],
        lead="{ref} reports the result for both sub-modalities and both protocols.",
        key="t_takeover", widths=[1.4, 1.4, 1.0, 1.3, 1.3, 2.2, 2.4, 1.3, 1.2, 1.2, 1.9],
        size=7.3, align_right={2, 3, 4, 5, 6, 7, 8, 9, 10},
        fmt={"n_users": lambda v, r: f"{int(v)}",
             "n_device_cols": lambda v, r: f"{int(v)}",
             "n_behaviour_cols": lambda v, r: f"{int(v)}",
             "delta_pp": lambda v, r: f"{v:+.2f}",
             "delta_ci_lo": lambda v, r: f"{v:+.2f}",
             "delta_ci_hi": lambda v, r: f"{v:+.2f}",
             "delta_p": lambda v, r: pstr(float(v))},
        note="Two limitations are stated rather than buried. The simulation "
             "assumes the two column groups recombine independently, whereas a "
             "real person holding an unfamiliar handset also changes their "
             "behaviour; this therefore bounds the risk created by "
             "device-correlated cues and is not a field measurement. And only "
             "screen-geometry and app-layout columns are transferred, so for "
             "swipe — where Section 5.3.1 shows pixel-scale cues are "
             "substantial — the figure is a lower bound.")

    # ── 5.5 which system ─────────────────────────────────────────────
    m.h2("5.5. Which system was actually evaluated")
    m.para(
        "The systems defined in Section 4.6 differ in architecture, in "
        "feature set and in calibration, and the question is how much those "
        "differences matter. If they matter little, presenting one system's "
        "number alongside another's diagram is a labelling error. If they "
        "matter substantially, it is a reporting error, and the measurement "
        "below indicates that it is the latter.")
    m.figure(figdir / "Fig11_system_comparison.png",
             "The four systems under the session-blocked protocol. The bracket "
             "marks the gap between the system that produced the previously "
             "headline number (S1) and the deployment pipeline that "
             + m.fref("f_arch") + " describes (S4). Source: "
             "T_D1_system_comparison.csv.",
             lead="The four systems are compared in {ref}.",
        key="f_systems")
    m.csv_table(
        "T_D1_system_comparison.csv",
        "The four systems, session-blocked. Presenting the S1 number as the "
        "performance of the S4 pipeline is not supportable, and every headline "
        "figure in this paper is now linked to its configuration. Source: "
        "T_D1_system_comparison.csv.",
        cols=["modality", "system", "architecture", "calibrated",
              "device_cues_removed", "n_features", "rank1_accuracy",
              "far_at_frozen_tau_pct", "frr_at_frozen_tau_pct",
              "eer_user_mean_swept_pct"],
        headers=["Modality", "System", "Architecture", "Calib.", "Device-free",
                 "Inputs", "Rank-1 (%)", "FARᶜ (%)", "FRRᶜ (%)",
                 "EERʳ (%)"],
        lead="{ref} gives the identification and verification results for each.",
        key="t_systems", widths=[1.5, 3.2, 1.9, 1.1, 1.5, 1.1, 1.7, 1.5, 1.5, 1.6],
        size=7.3, query="protocol=='session'", align_right={5, 6, 7, 8, 9},
        fmt={"n_features": lambda v, r: f"{int(v)}",
             "calibrated": lambda v, r: "yes" if v else "no",
             "device_cues_removed": lambda v, r: "yes" if v else "no"})
    m.csv_table(
        "T_D2_config_registry.csv",
        "Configuration registry. Every reported number is linked to the feature "
        "set, learner, calibration and threshold policy that produced it, so a "
        "reader never has to infer why one model name appears with two numbers. "
        "Source: T_D2_config_registry.csv.",
        cols=["config_id", "modality", "protocol", "architecture",
              "feature_set", "n_features", "calibration", "threshold_policy",
              "rank1_accuracy"],
        headers=["Config id", "Mod.", "Protocol", "Arch.", "Feature set",
                 "Inputs", "Calib.", "Threshold", "Rank-1 (%)"],
        lead="{ref} is the configuration registry that links every number in this paper to the system that produced it.",
        key="t_config", widths=[3.3, 1.0, 1.4, 1.5, 2.2, 1.0, 1.4, 2.3, 1.5],
        size=7.0, align_right={5, 8},
        fmt={"n_features": lambda v, r: f"{int(v)}",
             "architecture": lambda v, r: str(v).replace("_", " "),
             "threshold_policy": lambda v, r: str(v).replace("_", " "),
             "feature_set": lambda v, r: str(v).replace("_", " "),
             "config_id": lambda v, r: str(v).replace("|", " | ")},
        note="The base learner is the fixed extremely-randomised-trees "
             "configuration of Section 4.3 in every row, and the number of "
             "models is one for the multiclass architectures and one per "
             "enrolled identity for the per-user ones; both columns are in the "
             "released CSV.")

    m.h3("5.5.1. Composing two separately-tested changes")
    d3 = F.t("T_D3_combined_effect")
    m.para(
        "Reviewer 3 observed that the previous version advanced a claim about "
        "two changes applied together while reporting only their separate "
        "effects. Composition of that kind is sound only when the changes do "
        "not interact, which is an empirical matter rather than an assumption. "
        "We therefore run the combination as its own arm on the day-eligible "
        "cohort, with per-participant partition sizes held fixed across all "
        "four cells, and report the interaction term alongside the main "
        "effects.")
    m.csv_table(
        "T_D3_combined_effect.csv",
        "Device-cue removal and day-blocking, measured jointly, with the "
        "interaction term. Two accuracy conventions are carried because they "
        "differ materially for tap: rank-1 accuracy pools over test sessions, "
        "while the participant mean averages participants without weighting. "
        "The paired effects use the participant convention, which is the unit "
        "of analysis. Source: T_D3_combined_effect.csv.",
        cols=["modality", "arm", "protocol", "n_features", "n_users",
              "rank1_accuracy", "rank1_accuracy_user_mean", "effect_device_free",
              "effect_day", "effect_combined", "interaction"],
        headers=["Modality", "Arm", "Protocol", "Inputs", "Users",
                 "Rank-1 pooled (%)", "Rank-1 per user (%)", "Device-free (pp)",
                 "Day (pp)", "Combined (pp)", "Interact. (pp)"],
        lead="{ref} reports the four cells and the interaction term.",
        key="t_combined", widths=[1.2, 3.1, 1.2, 1.0, 1.0, 1.9, 1.9, 1.6, 1.1, 1.5, 1.5],
        size=7.0, align_right={3, 4, 5, 6, 7, 8, 9, 10},
        fmt={"arm": lambda v, r: (str(v).replace("+", " + ")
                                  .replace("INTERACTION", "interaction")
                                  .replace("device-free", "device‑free")),
             "n_features": lambda v, r: f"{int(v)}" if v >= 0 else "—",
             "n_users": lambda v, r: f"{int(v)}",
             "effect_device_free": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "effect_day": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "effect_combined": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "interaction": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}"},
        note="Composition is additive here, so the previous version's "
             "arithmetic happens to land in the right place — but only "
             "because the day-blocking term is exactly zero once sizes are "
             "matched (Section 5.1), not because composing untested "
             "combinations is sound.")

    # ── 5.6 verification metrics ─────────────────────────────────────
    m.h2("5.6. Verification metrics and the withdrawal of the resolution floor")
    m.para(
        "Three changes to the reporting of verification results follow from "
        "Reviewer 2's observations. The frozen-threshold operating point and "
        "the swept equal error rate now occupy distinct columns in every "
        "table, since conflating them attributes to a deployed system an error "
        "rate that only a retrospective analysis could obtain. The threshold "
        "policy is documented in full, including tie handling and the fallback "
        "applied to participants with too few validation observations, because "
        "an operating result is uninterpretable without the rule that fixed "
        "its operating point.")
    m.para(
        "The third change is a withdrawal. The previous version declared "
        "estimates below three times the quantity 100 / min(n_genuine, "
        "n_impostor) to be unresolvable, and that rule has no statistical "
        "basis. The quantity describes the empirical rate increment arising "
        "from the discreteness of the comparison design — with n "
        "comparisons an observed rate can take only multiples of 1/n — and "
        "it says nothing about how precisely the underlying rate is estimated, "
        "nor does it bound an interpolated EER, as the measurements below "
        "confirm. It is replaced by Clopper–Pearson intervals for rates at "
        "a fixed threshold and a participant-clustered bootstrap for "
        "user-averaged quantities, both of which describe the sampling "
        "structure that actually generated the data.")
    m.figure(figdir / "Fig12_eer_estimators.png",
             "(a) Four estimators of the same quantity, applied to identical "
             "score sets. (b) Per-participant EER with participant-clustered "
             "intervals. The estimator choice moves the number by at most 0.19 "
             "pp, while the between-participant interval is an order of "
             "magnitude wider. Source: T_E7_eer_estimator_sensitivity.csv.",
             lead="{ref} shows the estimator comparison and the per-participant intervals.",
        key="f_eer")
    m.csv_table(
        "T_E7_eer_estimator_sensitivity.csv",
        "Sensitivity of the EER to the estimation method, which Reviewer 2 "
        "asked for. Source: T_E7_eer_estimator_sensitivity.csv.",
        cols=["modality", "protocol", "n_genuine", "n_impostor",
              "empirical_increment_genuine_pct", "eer_nearest-ROC-vertex",
              "eer_linear-interpolation", "eer_dense-threshold-sweep",
              "eer_ROC-convex-hull", "spread_across_estimators_pp"],
        headers=["Modality", "Protocol", "Genuine", "Impostor",
                 "Rate increment (pp)", "Nearest vertex (%)",
                 "Linear interp. (%)", "Dense sweep (%)", "Convex hull (%)",
                 "Spread (pp)"],
        lead="{ref} gives the four estimates and their spread.",
        key="t_eer", widths=[1.4, 1.3, 1.1, 1.2, 1.9, 1.8, 1.8, 1.7, 1.8, 1.6],
        size=7.2, align_right={2, 3, 4, 5, 6, 7, 8, 9},
        fmt={"n_genuine": lambda v, r: f"{int(v):,}",
             "n_impostor": lambda v, r: f"{int(v):,}",
             "empirical_increment_genuine_pct": lambda v, r: f"{v:.4f}",
             "eer_nearest-ROC-vertex": lambda v, r: f"{v:.3f}",
             "eer_linear-interpolation": lambda v, r: f"{v:.3f}",
             "eer_dense-threshold-sweep": lambda v, r: f"{v:.3f}",
             "eer_ROC-convex-hull": lambda v, r: f"{v:.3f}",
             "spread_across_estimators_pp": lambda v, r: f"{v:.3f}"},
        note="The interpolated estimates fall below the empirical rate "
             "increment, as they must; the increment is a property of the "
             "comparison design and not a lower bound.")
    return m
