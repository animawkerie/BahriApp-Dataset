#!/usr/bin/env python3
"""Results, continued: fusion, statistics, attacks, baseline; then discussion."""
from pathlib import Path
import pandas as pd
from facts import pstr


def build(m, F, figdir):
    figdir = Path(figdir)

    # ── 5.7 statistics ───────────────────────────────────────────────
    m.h2("5.7. Model choice, with the participant as the blocking unit")
    m.para(
        "The previous version concluded that model choice was immaterial. That "
        "conclusion rested on comparisons blocked on configuration rather than "
        "on participant, and on equivalence tests run only against the "
        "top-ranked model. Repeating the analysis on the correct unit reverses "
        "the first finding and renders the second uninformative, for reasons "
        "that differ and are worth separating.")
    m.csv_table(
        "T_E1_model_sweep.csv",
        "Model sweep with the capacity guard. The training-accuracy column is "
        "the guard: an arm flagged as underfit is a statement about model "
        "capacity, not about the data, and is never read as evidence. Source: "
        "T_E1_model_sweep.csv.",
        cols=["modality", "protocol", "model", "train_accuracy",
              "rank1_accuracy", "macro_f1", "far_at_frozen_tau_pct",
              "frr_at_frozen_tau_pct", "eer_pooled_swept_pct", "underfit"],
        headers=["Modality", "Protocol", "Model", "Train acc (%)",
                 "Rank-1 (%)", "Macro-F1", "FARᶜ (%)", "FRRᶜ (%)",
                 "EERʳ pooled (%)", "Underfit?"],
        lead="The sweep over seven learner families is given in {ref}.",
        key="t_sweep", widths=[1.5, 1.4, 2.5, 1.8, 1.5, 1.3, 1.4, 1.4, 2.1, 1.7],
        size=7.2, align_right={3, 4, 5, 6, 7, 8},
        fmt={"underfit": lambda v, r: "**FLAGGED**" if bool(v) else "no",
             "macro_f1": lambda v, r: f"{v:.2f}"})

    m.figure(figdir / "Fig13_statistics.png",
             "Friedman tests blocked on participant, with mean ranks and the "
             "Nemenyi critical difference. Models whose mean rank falls inside "
             "the shaded band are not separated at the stated level. Sources: "
             "T_E2_friedman.csv, T_E3_ranks.csv.",
             lead="The mean ranks and critical differences are plotted in {ref}.",
        key="f_stats")
    m.csv_table(
        "T_E2_friedman.csv",
        "Friedman tests with the participant as the blocking unit, Kendall's W "
        "as the effect size, and the Nemenyi critical difference. Source: "
        "T_E2_friedman.csv.",
        cols=["modality", "protocol", "blocking_unit", "n_blocks", "k_models",
              "df", "chi2", "p_value", "kendalls_W", "effect", "nemenyi_CD"],
        headers=["Modality", "Protocol", "Blocking unit", "Blocks", "Models",
                 "df", "χ²", "p", "Kendall's W", "Effect", "CD"],
        lead="{ref} gives the test statistics.",
        key="t_friedman", widths=[1.3, 1.2, 1.9, 1.0, 1.0, 0.8, 1.4, 2.0, 1.7, 1.3, 1.0],
        size=7.4, align_right={3, 4, 5, 6, 7, 8, 10},
        fmt={"n_blocks": lambda v, r: f"{int(v)}",
             "k_models": lambda v, r: f"{int(v)}",
             "df": lambda v, r: f"{int(v)}",
             "chi2": lambda v, r: f"{v:.2f}",
             "p_value": lambda v, r: pstr(float(v)),
             "kendalls_W": lambda v, r: f"{v:.3f}",
             "nemenyi_CD": lambda v, r: f"{v:.2f}"})

    nsig = F.n("T_E4_pairwise_paired", "holm_significant==True") \
        if "holm_significant" in F.t("T_E4_pairwise_paired").columns else None
    npair = F.n("T_E4_pairwise_paired")
    neq = F.n("T_E5_equivalence_all_pairs", "equivalent==True")
    nall = F.n("T_E5_equivalence_all_pairs")
    m.rich([
        ("Equality of models is rejected in every cell, with effect sizes "
         "ranging from small to large, so model choice is not immaterial on "
         "this corpus. The equivalence claim is a separate matter, and the "
         "previous version stated it more broadly than the comparisons "
         "supported. ", ""),
        (f"Tested over all {nall} model pairs rather than only against the "
         f"top-ranked model, equivalence within ±1 accuracy point is "
         f"established for {neq} of them", "b"),
        (". The interpretation requires care the earlier wording did not "
         "exercise. Failure to establish equivalence is not evidence of a "
         "meaningful difference; it is compatible with a true difference of "
         "zero whenever the test lacks power. At these per-participant test "
         "sizes a ±1-percentage-point margin is difficult to establish "
         "even when it holds, so the all-pairs result is uninformative about "
         "equivalence rather than evidence against it, and the abstract now "
         "says so as well.", "")])
    m.csv_table(
        "T_E5_equivalence_all_pairs.csv",
        "All-pairs equivalence testing by two one-sided tests at a "
        "±1-percentage-point margin. The first twelve rows are shown; the "
        "complete set of 84 pairs is released as "
        "T_E5_equivalence_all_pairs.csv.",
        cols=["modality", "protocol", "model_a", "model_b", "n_users",
              "mean_diff_pp", "ci90_lo", "ci90_hi", "margin_pp", "p_tost",
              "verdict"],
        headers=["Mod.", "Prot.", "Model A", "Model B", "n", "Diff (pp)",
                 "90% lo", "90% hi", "\u00b1pp", "p (TOST)", "Equivalent?"],
        lead="{ref} shows the first of the all-pairs equivalence tests.",
        key="t_equiv", widths=[1.0, 1.2, 2.7, 2.7, 0.8, 1.3, 1.1, 1.1, 1.0, 1.4, 2.3],
        size=7.0, maxrows=12, align_right={4, 5, 6, 7, 8, 9},
        fmt={"n_users": lambda v, r: f"{int(v)}",
             "mean_diff_pp": lambda v, r: f"{v:+.2f}",
             "ci90_lo": lambda v, r: f"{v:+.2f}",
             "ci90_hi": lambda v, r: f"{v:+.2f}",
             "p_tost": lambda v, r: pstr(float(v)),
             "verdict": lambda v, r: ("established" if bool(r["equivalent"])
                                      else "not established")})

    m.csv_table(
        "T_E6_tuned_vs_fixed.csv",
        "Reconciliation of the numerical discrepancies Reviewers 2 and 3 "
        "identified. A tuned sweep and a fixed-configuration arm legitimately "
        "give different numbers for the same model name; the previous version "
        "left the reader to infer this. Source: T_E6_tuned_vs_fixed.csv.",
        cols=["modality", "protocol", "fixed_config", "acc_fixed",
              "tuned_config", "val_acc_tuned", "acc_tuned", "divergence_pp",
              "n_grid_points"],
        fmt={"divergence_pp": lambda v, r: f"{v:+.2f}",
             "n_grid_points": lambda v, r: f"{int(v)}",
             "fixed_config": lambda v, r: str(v).replace("'", "").strip("{}"),
             "tuned_config": lambda v, r: str(v).replace("'", "").strip("{}")},
        headers=["Modality", "Protocol", "Fixed configuration", "Fixed (%)",
                 "Tuned configuration", "Val acc (%)", "Tuned (%)",
                 "Divergence (pp)", "Grid"],
        lead="{ref} reconciles the numerical discrepancies the reviewers identified.",
        key="t_tuned", widths=[1.4, 1.3, 3.0, 1.4, 3.0, 1.5, 1.4, 1.9, 1.1],
        size=7.2, align_right={3, 5, 6, 7, 8})

    # ── 5.8 adversarial ──────────────────────────────────────────────
    m.h2("5.8. Adversarial evaluation")
    m.para(
        "Following Section 4.5, every attack states its capability triple "
        "before any number is quoted. One consequence of imposing that "
        "discipline is the withdrawal of the shoulder-surfing framing used in "
        "the previous version. Visual observation of a user yields neither the "
        "extracted feature vectors on which the attack operates nor the means "
        "to submit anything to the pipeline, and a data breach that supplies "
        "interaction data does not by itself supply an injection capability. "
        "The attacks reported below are therefore attacks against the "
        "classifier, mounted by an adversary already inside the feature "
        "pipeline, and we no longer present them as anything else.")
    m.csv_table(
        "T_G1_attack_capability_matrix.csv",
        "Attacker capability matrix. Each attack is specified by what the "
        "adversary knows, what they can reach, and where they inject. The final "
        "column records whether the attack was executed here or is listed for "
        "completeness. Source: T_G1_attack_capability_matrix.csv.",
        cols=["attack", "knowledge", "access", "injection_point", "realism",
              "executed"],
        headers=["Attack", "Knowledge", "Access", "Injection point", "Realism",
                 "Executed?"],
        lead="The capability triples are given in {ref}.",
        key="t_capability", widths=[2.6, 3.0, 2.6, 3.0, 3.4, 1.4], size=7.2,
        fmt={"executed": lambda v, r: "yes" if (v is True or str(v).lower() in ("true", "yes")) else str(v)})

    m.figure(figdir / "Fig14_attacks.png",
             "(a) False acceptance at the validation-frozen threshold for each "
             "attack, session-blocked. (b) The feasibility audit of the "
             "generated feature vectors: the share of samples violating at "
             "least one internal consistency constraint. Sources: "
             "T_G2_attack_results.csv, T_G3_generator_feasibility.csv.",
             lead="{ref} plots the false-acceptance rates and the feasibility audit together.",
        key="f_attacks")
    m.csv_table(
        "T_G2_attack_results.csv",
        "False acceptance by attack at the validation-frozen threshold, with "
        "Clopper–Pearson intervals. Source: T_G2_attack_results.csv.",
        cols=["modality", "protocol", "attack", "n_targets", "n_attempts",
              "far_per_user_mean_pct", "far_ci_lo", "far_ci_hi", "note"],
        headers=["Modality", "Protocol", "Attack", "Targets", "Attempts",
                 "FAR per user (%)", "CI lo", "CI hi", "Note"],
        lead="{ref} gives the rates with their intervals.",
        key="t_attacks", widths=[1.5, 1.4, 2.9, 1.2, 1.4, 1.8, 1.1, 1.1, 4.2],
        size=7.0, query="protocol=='session'", align_right={3, 4, 5, 6, 7},
        fmt={"n_targets": lambda v, r: f"{int(v)}",
             "n_attempts": lambda v, r: f"{int(v):,}",
             "note": lambda v, r: "" if pd.isna(v) else str(v)[:78]})

    g3 = F.t("T_G3_generator_feasibility")
    m.csv_table(
        "T_G3_generator_feasibility.csv",
        "Feasibility audit of the generated feature vectors. The constraints "
        "are the internal consistency relations any real touch session must "
        "satisfy: minimum ≤ median ≤ maximum, non-negative dispersion, "
        "non-negative durations. Source: T_G3_generator_feasibility.csv.",
        cols=["modality", "protocol", "generator", "n_samples", "n_constraints",
              "pct_samples_with_any_violation", "mean_violations_per_sample"],
        headers=["Modality", "Protocol", "Generator", "Samples", "Constraints",
                 "Samples violating ≥ 1 (%)", "Mean violations/sample"],
        lead="{ref} reports the feasibility audit of every generated vector.",
        key="t_feasibility", widths=[1.6, 1.4, 3.6, 1.5, 1.8, 3.0, 3.0],
        size=7.4, align_right={3, 4, 5, 6},
        fmt={"n_samples": lambda v, r: f"{int(v):,}",
             "n_constraints": lambda v, r: f"{int(v)}",
             "pct_samples_with_any_violation": lambda v, r: f"{v:.2f}",
             "mean_violations_per_sample": lambda v, r: f"{v:.3f}"})

    c1 = F.f("T_G2_attack_results", "modality=='swipe' and protocol=='session' "
             "and attack=='C1-gaussian-injection'", "far_per_user_mean_pct")
    c2 = F.f("T_G2_attack_results", "modality=='swipe' and protocol=='session' "
             "and attack=='C2-constraint-respecting'", "far_per_user_mean_pct")
    m.rich([
        ("The constraint-respecting generator C2 has ", ""),
        ("identical attacker access to C1", "i"),
        (" but produces internally consistent vectors, and it achieves far "
         f"lower false acceptance ({c2} % against {c1} % on swipe). The Gaussian "
         f"generator's apparent advantage comes from producing vectors that "
         f"cannot correspond to any real touch session: 100 % of its samples "
         f"violate at least one constraint, against 4.44 % and 0.61 % for C2. ", ""),
        ("The claim in the previous version that the simple generator yields a "
         "conservative bound on feasible spoofing is therefore not merely "
         "unsupported; the evidence points the other way, and it is withdrawn.", "b")])

    m.h3("5.8.1. Replay, and what it actually showed")
    m.para(
        "Reviewer 2 noticed that the replay attempt counts in the previous "
        "version equalled the training-session totals, and inferred that the "
        "arm had replayed enrolment data. That inference is correct. The arm "
        "replayed rows on which the model had been fitted, so its near-certain "
        "acceptance was true by construction and demonstrated nothing about "
        "replay. We now report a separate arm that replays genuine sessions "
        "excluded from fitting, and acceptance remains very high.")
    m.para(
        "The finding therefore survives, but for a different reason than we "
        "gave, and the distinction has a practical consequence. A system that "
        "accepts its own training data proves only that it has fitted; a "
        "system that accepts held-out genuine sessions submitted a second time "
        "has no notion of freshness, which is what makes the liveness and "
        "freshness controls marked as unimplemented in " +
        m.fref("f_arch") + " load-bearing rather than decorative.")

    m.h3("5.8.2. Not experimentally addressable")
    m.para(
        "Two questions raised in review could not be answered with the data "
        "and instrumentation available, and we record them rather than "
        "substituting a proxy that would appear to answer them.")
    m.csv_table(
        "T_I5_not_addressable.csv",
        "Questions that could not be answered with the available data and "
        "instrumentation. These are recorded rather than approximated. Source: "
        "T_I5_not_addressable.csv.",
        cols=["item", "status", "reason", "what_would_settle_it"],
        headers=["Item", "Status", "Reason", "What would settle it"],
        lead="{ref} records the questions we could not answer.",
        key="t_notaddr", widths=[3.6, 2.2, 5.4, 5.4], size=7.6)
    m.para(
        "Physical touchscreen spoofing requires raw event injection at the "
        "digitiser. The corpus contains only derived per-event features and no "
        "injection interface exists in this setting, so the question is "
        "recorded as not experimentally addressable rather than approximated by "
        "a feature-space proxy.")

    # ── 5.9 fusion ───────────────────────────────────────────────────
    m.h2("5.9. Temporally aligned tap–swipe fusion")
    m.para(
        "Combining the two sub-modalities should help to the extent that their "
        "errors are not shared. The previous version reported that it did. "
        "Reviewer 3 observed that the improvement amounted to three additional "
        "correct predictions out of 152 and questioned whether that was "
        "reliable, and Reviewer 2 asked for the uncertainty with participants "
        "treated as the sampling unit. Supplying it changes the conclusion.")
    m.csv_table(
        "T_H1_fusion_results.csv",
        "Fusion and single-modality systems on the aligned test pairs. Source: "
        "T_H1_fusion_results.csv.",
        cols=["protocol", "system", "n_users", "n_test", "n_correct",
              "rank1_accuracy", "far_at_frozen_tau_pct",
              "frr_at_frozen_tau_pct", "eer_user_mean_swept_pct"],
        headers=["Protocol", "System", "Users", "Pairs", "Correct",
                 "Rank-1 (%)", "FARᶜ (%)", "FRRᶜ (%)",
                 "EERʳ per user (%)"],
        lead="{ref} gives the fusion and single-modality systems on the aligned pairs.",
        key="t_fusion", widths=[1.5, 3.6, 1.1, 1.1, 1.3, 1.7, 1.6, 1.6, 2.1],
        size=7.4, align_right={2, 3, 4, 5, 6, 7, 8},
        fmt={"n_users": lambda v, r: f"{int(v)}",
             "n_test": lambda v, r: f"{int(v)}",
             "n_correct": lambda v, r: f"{int(v)}" if not pd.isna(v) else ""})

    m.figure(figdir / "Fig15_fusion_gain.png",
             "Paired fusion gain over each single modality, with the "
             "participant as the sampling unit. A filled marker denotes an "
             "interval that excludes zero and an open marker one that does not. "
             "Under the session-blocked protocol, every gain over swipe alone "
             "has an interval containing zero. Source: "
             "T_H2_fusion_paired_gain.csv.",
             lead="The paired gains are plotted in {ref}.",
        key="f_fusion")
    m.csv_table(
        "T_H2_fusion_paired_gain.csv",
        "Paired fusion gain with participant-level uncertainty, alongside the "
        "sample-level McNemar test for comparison. Where the two disagree, the "
        "participant-level interval is the one we report, because McNemar "
        "treats repeated sessions from one person as independent observations. "
        "Source: T_H2_fusion_paired_gain.csv.",
        cols=["protocol", "fusion", "baseline", "n_users", "extra_correct",
              "n_test_pairs", "mean_diff_pp", "ci_lo", "ci_hi",
              "ci_excludes_zero", "wilcoxon_p", "mcnemar_p"],
        headers=["Protocol", "Fusion rule", "Baseline", "n", "Extra correct",
                 "Pairs", "Gain (pp)", "CI lo", "CI hi", "Excl. 0?",
                 "Wilcoxon p", "McNemar p"],
        lead="{ref} gives the gains with participant-level uncertainty alongside the sample-level test.",
        key="t_fusiongain",
        widths=[1.2, 2.7, 1.4, 0.8, 1.3, 0.9, 1.2, 1.0, 1.0, 1.0, 1.5, 1.6],
        size=6.9, align_right={3, 4, 5, 6, 7, 8, 10, 11},
        fmt={"n_users": lambda v, r: f"{int(v)}",
             "extra_correct": lambda v, r: f"{int(v)}",
             "n_test_pairs": lambda v, r: f"{int(v)}",
             "mean_diff_pp": lambda v, r: f"{v:+.2f}",
             "ci_lo": lambda v, r: f"{v:+.2f}",
             "ci_hi": lambda v, r: f"{v:+.2f}",
             "ci_excludes_zero": lambda v, r: "yes" if v else "no",
             "wilcoxon_p": lambda v, r: pstr(float(v)),
             "mcnemar_p": lambda v, r: "" if pd.isna(v) else pstr(float(v))})

    fus = F.ci("T_H2_fusion_paired_gain",
               "protocol=='session' and fusion=='fusion-product-prior-corrected' "
               "and baseline=='swipe-only'", "mean_diff_pp", "ci_lo", "ci_hi")
    mcn = F.v("T_H2_fusion_paired_gain",
              "protocol=='session' and fusion=='fusion-product-no-prior' "
              "and baseline=='swipe-only'", "mcnemar_p")
    m.rich([
        ("The fusion benefit claimed in the previous version does not survive "
         "this analysis. ", "b"),
        (f"Under the session-blocked protocol the prior-corrected product rule "
         f"gains {fus} over swipe alone, an interval that includes zero", "b"),
        (". The sample-level McNemar test on the same comparison for the "
         f"no-prior variant gives p = {pstr(float(mcn))} and would have been "
         f"read as significant. The two disagree because McNemar treats "
         f"repeated sessions from one participant as independent, and this is "
         f"a concrete demonstration of why the unit of analysis matters rather "
         f"than a methodological aside. We also no longer treat pooled "
         f"genuine-score correlation as a test of conditional independence "
         f"given identity; the within-class correlations are reported in "
         f"T_H3_conditional_dependence.csv and are the relevant quantity.", "")])

    # ── 5.10 prior baseline and cross-modality ───────────────────────
    m.h2("5.10. A prior method, and a cross-modality replication")
    m.para(
        "Everything reported so far concerns one corpus analysed with one "
        "family of learners, which leaves two questions of external validity "
        "open. The first is whether the protocol effect is a property of the "
        "evaluation design or of our particular classifier. Reviewer 1 asked "
        "for at least one established prior method evaluated on BahriApp under "
        "all three protocols, and we re-implemented a Touchalytics-style "
        "baseline on the descriptor subset BahriApp publishes, evaluating it "
        "with k-nearest neighbours at k = 1 and 5 and with an RBF support "
        "vector machine. The protocol ordering reproduces under the prior "
        "method, which is the informative outcome: the effect follows the "
        "evaluation design rather than the choice of classifier.")
    m.figure(figdir / "Fig16_baseline_crossmodal.png",
             "(a) A Touchalytics-style baseline under all three protocols, with "
             "our own learner on the same inputs for reference. The protocol "
             "ordering reproduces under the prior method, which is the useful "
             "part: the effect is a property of the evaluation design rather "
             "than of our classifier. (b) The same protocol comparison repeated "
             "on keystroke dynamics from the same participants in the same "
             "release. The effect does not replicate. Sources: "
             "T_I1_prior_baseline.csv, T_I4_cross_modality.csv.",
             lead="{ref} shows the baseline results and the cross-modality replication.",
        key="f_baseline")
    m.csv_table(
        "T_I1_prior_baseline.csv",
        "Prior-method baseline on BahriApp swipe under all three protocols. "
        "Source: T_I1_prior_baseline.csv.",
        cols=["method", "protocol", "n_features", "n_users", "n_test",
              "rank1_accuracy", "acc_user_mean", "acc_user_ci_lo",
              "acc_user_ci_hi", "eer_pooled_swept_pct"],
        headers=["Method", "Protocol", "Inputs", "Users", "Test",
                 "Rank-1 (%)", "Per-user mean (%)", "CI lo", "CI hi",
                 "EERʳ (%)"],
        lead="{ref} gives the baseline under all three protocols.",
        key="t_baseline", widths=[3.4, 1.4, 1.1, 1.0, 1.0, 1.6, 2.2, 1.3, 1.3, 1.7],
        size=7.2, align_right={2, 3, 4, 5, 6, 7, 8, 9},
        fmt={"n_features": lambda v, r: f"{int(v)}",
             "n_users": lambda v, r: f"{int(v)}",
             "n_test": lambda v, r: f"{int(v)}"})
    m.csv_table(
        "T_I2_baseline_deviations.csv",
        "Deviations of our re-implementation from the published prior method. "
        "These are stated so the comparison is not over-read. Source: "
        "T_I2_baseline_deviations.csv.",
        cols=["deviation"], headers=["Deviation from the published method"],
        lead="Our deviations from the published method are listed in {ref}.",
        key="t_deviations", widths=[16.6], size=7.8)

    ks = F.ci("T_I4_cross_modality",
              "comparison=='keystroke|random-minus-session'",
              "mean_diff_pp", "ci_lo", "ci_hi")
    m.rich([
        ("Cross-dataset evaluation was not performed", "b"),
        (". No suitable external public corpus was available in this "
         "environment, and none was downloaded or synthesised; the gap is "
         "recorded in Table " + str(m.tab_ids["t_notaddr"]) + " rather than "
         "worked around. What we could do is repeat the protocol comparison on "
         "a different modality from the same participants in the same release: "
         "keystroke dynamics, 48 participants, 1,403 sessions, 36,402 "
         "keystrokes. ", ""),
        ("The protocol effect does not replicate", "b"),
        (f": the paired random-minus-session difference is {ks}, a point "
         f"estimate that is slightly negative with an interval that largely "
         f"excludes an effect of the size seen on swipe. The most plausible "
         f"explanation is structural — the touch tasks are short gamified "
         f"rounds played repeatedly within a sitting, so temporally adjacent "
         f"touch sessions are unusually similar, whereas keystroke sessions are "
         f"longer and more dispersed. This bounds the claim considerably: the "
         f"protocol effect is demonstrated for these touch sub-modalities on "
         f"this corpus, and we do not generalise it to behavioural biometrics "
         f"at large.", "")])
    m.csv_table(
        "T_I4_cross_modality.csv",
        "Cross-modality replication on keystroke dynamics from the same "
        "participants. Source: T_I4_cross_modality.csv.",
        cols=["protocol", "n_users", "n_test", "n_features", "rank1_accuracy",
              "train_test_gap_days_median", "comparison", "mean_diff_pp",
              "ci_lo", "ci_hi", "wilcoxon_p"],
        headers=["Protocol", "Users", "Test", "Inputs", "Rank-1 (%)",
                 "Train→test gap (d)", "Comparison", "Diff (pp)", "CI lo",
                 "CI hi", "Wilcoxon p"],
        lead="{ref} gives the keystroke replication.",
        key="t_crossmodal",
        widths=[1.2, 0.9, 0.9, 1.0, 1.5, 2.1, 2.9, 1.3, 1.1, 1.1, 2.6],
        size=7.0, align_right={1, 2, 3, 4, 5, 7, 8, 9, 10},
        fmt={"n_users": lambda v, r: f"{int(v)}" if not pd.isna(v) else "",
             "n_test": lambda v, r: f"{int(v)}" if not pd.isna(v) else "",
             "n_features": lambda v, r: f"{int(v)}" if not pd.isna(v) else "",
             "rank1_accuracy": lambda v, r: "" if pd.isna(v) else f"{v:.2f}",
             "train_test_gap_days_median": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "comparison": lambda v, r: "" if pd.isna(v) else str(v).split("|")[-1],
             "mean_diff_pp": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "ci_lo": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "ci_hi": lambda v, r: "" if pd.isna(v) else f"{v:+.2f}",
             "wilcoxon_p": lambda v, r: "" if pd.isna(v) else pstr(float(v))})
    return m
