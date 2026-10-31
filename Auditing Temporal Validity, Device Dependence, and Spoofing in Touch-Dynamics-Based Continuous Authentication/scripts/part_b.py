#!/usr/bin/env python3
"""Related work, dataset and integrity audit, feature registry, methodology."""
from pathlib import Path
import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL


def build(m, F, figdir):
    figdir = Path(figdir)

    # ══ 2. Related work ═══════════════════════════════════════════════
    m.h1("2. Related work")

    m.h2("2.1. Terminology")
    m.para(
        "Two tasks are routinely conflated in this literature, and because "
        "several of our results turn on the distinction we fix the terms here. "
        "Closed-set identification asks which of K enrolled identities produced "
        "a given session and is scored by rank-1 accuracy; the question "
        "presupposes that the session belongs to someone enrolled. "
        "Claimed-identity verification asks whether a session belongs to the "
        "identity it claims, admits the possibility that it does not, and is "
        "therefore scored by false acceptance (FAR) and false rejection (FRR) "
        "at a stated operating threshold. The two are not interchangeable: a "
        "system may rank the correct identity first while still accepting "
        "impostors at a rate no deployment would tolerate.")
    m.para(
        "A related distinction concerns the equal error rate. An EER obtained "
        "by sweeping the threshold across the test scores summarises a score "
        "distribution after the fact; it is not the error rate any deployed "
        "system would exhibit, because a deployed system must fix its threshold "
        "in advance. We therefore report FAR and FRR at a threshold frozen on "
        "validation data as the operating result, report the swept EER "
        "separately, and label it a retrospective statistic wherever it "
        "appears.")

    m.h2("2.2. Two strands in the touch-dynamics literature")
    m.para(
        "Work on touch dynamics divides into two strands that have developed "
        "largely in parallel. The larger strand is concerned with "
        "discriminative power. Frank et al. (2013) established the descriptor "
        "family on which most later work builds and reported equal error rates "
        "in the low single digits; subsequent studies enriched the feature "
        "set, substituted stronger learners and relaxed the deployment "
        "assumption, and reported accuracies rose accordingly. Antal and "
        "Szab\u00f3 (2016) and Shen et al. (2018) are representative of where "
        "that strand arrives, with reported accuracies above 98 %.")
    m.para(
        "The smaller strand asks whether such figures survive evaluation "
        "designed to resemble deployment. Serwadda et al. (2013) showed early "
        "that verifier choice and evaluation conditions move reported "
        "performance substantially; Sugrim et al. (2019) argued that the "
        "metrics themselves are often chosen in ways that flatter the system; "
        "and Georgiev et al. (2022), the contribution closest to ours, "
        "identified phone-model mixing and non-contiguous training data as "
        "concrete sources of optimism. These studies agree that evaluation "
        "design inflates reported performance. What none of them settles is "
        "which component of a design is responsible, because the protocols "
        "they contrast differ in more than one respect at a time.")
    m.para(
        "Our work belongs to the second strand and is narrower in ambition but "
        "more tightly controlled. Rather than comparing protocols as they are "
        "conventionally defined, we construct them so that per-participant "
        "partition sizes are identical by assertion and the blocking rule is "
        "the only quantity that varies. That construction is what permits a "
        "penalty to be attributed to a cause rather than to a label, and, as "
        "Section 5.1 shows, it occasionally reveals that two differently named "
        "protocols are not different at all.")

    # Table 1 — positioning, explicitly non-comparable
    rows = [
        ["Study", "Corpus", "Participants", "Protocol as reported",
         "Reported accuracy"],
        ["Frank et al. (2013)", "Touchalytics", "41", "random stroke split",
         "EER 0–4 %"],
        ["Antal & Szabó (2016)", "own", "71", "random split", "98.3 %"],
        ["Shen et al. (2018)", "own", "102", "random split", "> 99.85 %"],
        ["Georgiev et al. (2022)", "multiple", "—",
         "phone-model-aware; contiguous", "lower than random-split baselines"],
        ["**This work (S1, random)**", "**BahriApp**", "**72 swipe / 90 tap**",
         "**random, sizes matched**",
         "**" + F.f("T_B1_protocol_results",
                    "modality=='swipe' and cohort=='full' and protocol=='random' and seed==42",
                    "rank1_accuracy") + " % swipe**"],
        ["**This work (S1, session-blocked)**", "**BahriApp**",
         "**72 swipe / 90 tap**", "**session-blocked, sizes matched**",
         "**" + F.f("T_B1_protocol_results",
                    "modality=='swipe' and cohort=='full' and protocol=='session'",
                    "rank1_accuracy") + " % swipe**"],
        ["**This work (S4, session-blocked)**", "**BahriApp**",
         "**72 swipe / 90 tap**", "**deployment pipeline of " + m.fref("f_arch") + "**",
         "**" + F.f("T_D1_system_comparison",
                    "modality=='swipe' and protocol=='session' and "
                    "system=='S4-peruser-devicefree-calibrated'",
                    "rank1_accuracy") + " % swipe**"],
    ]
    m.table(rows,
            "Reported results from prior studies alongside ours. These entries "
            "are NOT a controlled comparison and must not be read as a "
            "performance ranking. The corpora, participant populations, sensing "
            "modalities, feature definitions, session lengths and evaluation "
            "protocols all differ, and the BahriApp sessions are short gamified "
            "rounds (≈11 s swipe, ≈10 s tap) played repeatedly within "
            "a sitting. The only like-for-like comparison in this paper is the "
            "prior-method baseline re-implemented on our own corpus in Section "
            "5.9.",
            lead="{ref} positions our results alongside values reported in earlier studies.",
             key="t_prior", widths=[3.4, 2.1, 2.4, 4.3, 4.4], size=8.0,
            note="Our strongest random-split swipe result remains below two of "
                 "the entries above. We do not interpret that as evidence of "
                 "relative inferiority, and we do not interpret the gap as a "
                 "protocol effect; the settings differ in too many respects for "
                 "either reading to be supported.")

    m.h2("2.3. Device confounding under bring-your-own-device collection")
    m.para(
        "Where each participant contributes data from their own handset, any "
        "quantity that is constant within a participant is confounded with "
        "participant identity. This is a property of the collection design "
        "rather than of any particular corpus, and it is the design that "
        "field-realistic studies generally adopt, so the confound is "
        "widespread. What differs between corpora is whether the metadata "
        "needed to break the confound was recorded. Where handset model and "
        "screen characteristics are logged, an ablation can be interpreted "
        "against them; where they are not, the loss caused by removing a "
        "participant-constant quantity is equally consistent with a hardware "
        "effect, a fixed application-layout effect and an invariant personal "
        "habit.")
    m.para(
        "Our corpus falls into the second category, and we report that "
        "negative finding in Section 3.3 before presenting any device result, "
        "because it determines what may legitimately be concluded from "
        "everything that follows it. The consequence is not that device "
        "dependence cannot be studied here, but that it must be studied "
        "through its operational effects rather than through a causal "
        "decomposition, which is the approach Section 5.4 takes.")

    # ══ 3. Dataset, integrity audit and features ══════════════════════
    m.h1("3. Dataset, integrity audit and feature registry")

    m.h2("3.1. Collection")
    m.para(
        "BahriApp was collected from university participants in Addis Ababa "
        "under a bring-your-own-device protocol, in which each participant used "
        "their own handset. Participants completed short gamified rounds "
        "eliciting swipe gestures, tap sequences and typed text, and each round "
        "constitutes one session. Two properties of this design shape what the "
        "corpus can support. Because the handset is the participant's own, "
        "device characteristics are confounded with identity in the manner "
        "described in Section 2.3. Because the rounds are short and are played "
        "repeatedly within a sitting, temporally adjacent sessions are more "
        "similar than sessions separated by days, which is precisely the "
        "structure that makes the choice of partitioning rule consequential. "
        "The released corpus comprises twelve CSV files spanning three "
        "modalities; this paper analyses the swipe and tap files throughout and "
        "draws on the English keystroke file once, in Section 5.10, for a "
        "within-corpus replication.")

    m.h2("3.2. The two defects have different origins")
    m.para(
        "The previous version of this manuscript described two defects in the "
        "corpus and attributed both to the released files. For one of them that "
        "attribution was wrong, and the distinction is not cosmetic: a defect "
        "in released data compromises every analysis built on that release, "
        "whereas a defect in analysis code compromises only the analyses that "
        "ran it. We therefore re-tested the question at byte level, comparing "
        "the published release against the copy that had been fed to the "
        "submitted pipeline, rather than relying on how the symptoms "
        "presented.")

    f1 = F.t("T_F1_defect_origin_forensics")
    rows = [["Property", "Swipe", "Tap"]]
    for lab, col, fmt in [
        ("Rows in the released file", "repo_rows", lambda v: f"{int(v):,}"),
        ("Distinct sessionId values as released", "repo_distinct", lambda v: f"{int(v):,}"),
        ("Rows storing sessionId in scientific notation", "repo_sci_pct", lambda v: f"{v:.1f} %"),
        ("Released and analysed copies byte-identical", "bytes_identical", lambda v: "yes" if v else "no"),
    ]:
        sw = f1[f1.modality == "swipe"].iloc[0][col]
        tp = f1[f1.modality == "tap"].iloc[0][col]
        rows.append([lab, fmt(sw), fmt(tp)])
    rows.append(["Example of the stored value",
                 str(f1[f1.modality == "swipe"].iloc[0]["repo_sample"]).split(" | ")[0],
                 str(f1[f1.modality == "tap"].iloc[0]["repo_sample"]).split(" | ")[0]])
    m.table(rows, "Byte-level forensics on the published release. The tap file "
                  "stores the session identifier in %.6g scientific notation for "
                  "every row, collapsing 4,150 true sessions onto 537 labels. "
                  "The swipe file does not. The analysed copy of the tap file "
                  "differs from the release only by line endings and is "
                  "identical after newline normalisation. Source: "
                  "T_F1_defect_origin_forensics.csv.",
            lead="The byte-level comparison is given in {ref}.",
             key="t_forensics", widths=[7.4, 4.6, 4.6], size=8.4,
            align_right={1, 2})

    m.csv_table(
        "T_F2_defect_origin_verdict.csv",
        "Verdict on each defect. Defect 1 is a defect in the published data. "
        "Defect 2 is not in any file: both copies store startTime as a "
        "full-precision ISO-8601 string, so there is no unit in the file to be "
        "wrong, and the error lies in analysis code that cast a parsed datetime "
        "to int64 and divided by 10⁹. Source: "
        "T_F2_defect_origin_verdict.csv.",
        cols=["defect", "present_in_published_release",
              "present_in_analysed_copy", "origin"],
        headers=["Defect", "In the release?", "In the analysed copy?", "Origin"],
        lead="{ref} records the verdict on each defect separately.",
             key="t_verdict", widths=[4.4, 2.6, 2.8, 6.8], size=8.2)

    m.para(
        "A further observation localises the first defect. The English "
        "keystroke file in the same release stores its session identifier at "
        "full precision, which indicates a fault in the export of one file "
        "rather than a platform-wide failure, and correspondingly narrows the "
        "set of analyses that need re-examination.")
    m.para(
        "Both repairs are now validated procedures rather than assumptions, "
        "which is the methodologically relevant point. For the session key, "
        "each candidate is tested for one-to-one agreement with the session's "
        "own start and end timestamps, and the first candidate that passes is "
        "adopted; for tap this selects the pair formed by participant "
        "identifier and start time. For the timestamps, conversion proceeds by "
        "explicit epoch difference under a plausible-range assertion that halts "
        "the run if the unit error recurs. Neither repair depends on our having "
        "diagnosed the original fault correctly, which is what distinguishes a "
        "validated repair from a corrected guess.")

    m.h2("3.3. No handset metadata exists in the release")
    m.csv_table(
        "T_F3_release_file_survey.csv",
        "Survey of all twelve files in the published release, searched for "
        "handset metadata: manufacturer, model, operating system, screen "
        "resolution, pixel density or sampling rate. No file records any of "
        "them. The final column lists columns whose NAME matched a device "
        "keyword; inspected individually, each is a per-session measurement "
        "derived from the touch trace, not a recorded property of the handset. "
        "A causal hardware share is therefore not identifiable from this "
        "corpus, and none is computed anywhere in this paper. Source: "
        "T_F3_release_file_survey.csv.",
        cols=["file", "size_mb", "n_rows", "n_cols", "has_participant_id",
              "device_like_columns"],
        headers=["File", "MB", "Rows", "Cols", "Participant id?",
                 "Columns matching a device keyword"],
        lead="{ref} reports the survey of every released file.",
             key="t_survey", widths=[5.6, 1.5, 2.2, 1.5, 2.4, 3.4], size=7.8,
        fmt={"n_rows": lambda v, r: f"{int(v):,}",
             "size_mb": lambda v, r: f"{v:.1f}",
             "n_cols": lambda v, r: f"{int(v)}",
             "has_participant_id": lambda v, r: "yes" if v else "no",
             "device_like_columns": lambda v, r: "none" if (pd.isna(v) or str(v) in ("", "nan", "0")) else str(v)},
        note="The handwriting files embed newlines inside quoted SVG fields, "
             "so a strict reader cannot count their rows; the header is still "
             "readable and is what this survey is about, so those files are "
             "reported with the row count marked unavailable rather than "
             "dropped. Dropping them would leave the claim that no file "
             "records handset metadata unsupported for the files omitted.",
        align_right={1, 2, 3})

    m.h2("3.4. Participant flow and inclusion")
    m.para(
        "Successive quality filters reduce the released corpus to the analysis "
        "cohort. We report the flow in full because the final filter, an "
        "enrolment criterion of at least ten sessions per participant, removes "
        "the majority of participants and therefore determines who the "
        "subsequent results describe.")
    m.figure(figdir / "Fig03_participant_flow.png",
             "Participant flow for both sub-modalities. Each bar is the state "
             "after the named filter, with the retained participant count and "
             "event count printed. The enrolment criterion (at least ten "
             "sessions) is an inclusion rule chosen to make per-participant "
             "partitioning feasible; it is not evidence that ten sessions "
             "suffice for enrolment in deployment. Source: "
             "T_A1_participant_flow.csv.",
             lead="The participant flow is shown in {ref} and enumerated in the table that follows it.",
             key="f_flow")
    m.csv_table(
        "T_A1_participant_flow.csv",
        "Participant flow with every exclusion and its reason. Source: "
        "T_A1_participant_flow.csv.",
        cols=["modality", "step", "reason", "events", "sessions",
              "participants", "removed_participants"],
        headers=["Modality", "Step", "Reason", "Events", "Sessions",
                 "Participants", "Removed"],
        lead="Every exclusion and its reason is listed in {ref}.",
             key="t_flow", widths=[1.8, 1.8, 5.0, 2.2, 1.9, 2.1, 1.8], size=7.8,
        fmt={"events": lambda v, r: f"{int(v):,}",
             "sessions": lambda v, r: f"{int(v):,}",
             "participants": lambda v, r: f"{int(v)}",
             "removed_participants": lambda v, r: f"{int(v)}"},
        align_right={3, 4, 5, 6})

    m.figure(figdir / "Fig04_temporal_coverage.png",
             "Temporal coverage of the analysis cohort: (a) sessions per "
             "participant, (b) calendar span from first to last session, and "
             "(c) number of distinct active days. The span distribution is the "
             "reason a calendar-day blocking rule is feasible for only part of "
             "the cohort, which Section 5.1 treats as a cohort change rather "
             "than as a protocol change. Source: "
             "T_A5_participant_profile.csv.",
             lead="{ref} summarises the temporal coverage of the resulting cohort.",
             key="f_coverage")

    m.h2("3.5. Features and the provenance registry")
    a4 = F.t("T_A4_clock_feature_reconciliation")
    a6 = F.t("T_A6_event_count_verification")
    m.para(
        "Reviewer 2 asked which quantities are demonstrably determined by the "
        "handset and which are only potentially device-dependent. Answering "
        "that question requires a registry rather than a feature list, so every "
        "model input now carries its formula, its units, its base signal, the "
        "statistic applied to that signal, and a provenance grade recording "
        "what the quantity is confounded with. The grades are screen geometry, "
        "application layout, pixel scale, behaviour and clock.")
    m.para(
        "The interpretation of a grade needs care, and stating it precisely "
        "here prevents a misreading of Section 5.3. A grade marks what an input "
        "is confounded with; it does not assert what the input measures. A "
        "quantity graded as screen geometry is a measurement of behaviour "
        "expressed in device coordinates and therefore depends jointly on the "
        "handset and on how the person moves. Removing it removes more than "
        "hardware information, which is why the ablations in Section 5.3 are "
        "reported as proxy effects and never as a hardware share.")
    m.figure(figdir / "Fig05_feature_registry.png",
             "The feature registry and the hygiene audit. (a) Model inputs by "
             "provenance grade. (b) The three defects the hygiene stage finds: "
             "columns that are constant across the whole corpus, "
             "near-categorical participant-constant codes, and columns that "
             "belong to an exactly-duplicated group. The last row is the one "
             "that invalidates a naive ablation, because those duplicate groups "
             "straddle provenance grades. Sources: T_A3_feature_registry.csv, "
             "T_C5_column_leakage_audit.csv, T_C7_duplicate_signal_audit.csv.",
             lead="{ref} summarises the registry and the hygiene audit described below.",
             key="f_registry")

    reg = F.t("T_A3_feature_registry")
    rows = [["Grade", "What it is confounded with", "Swipe", "Tap",
             "Example input and formula"]]
    examples = {
        "screen_geometry": "Screen Proportional Swipe Area Coverage_mean",
        "app_layout": "_targetSizeAre_mean",
        "pixel_scale": "SN Swipe Acceleration_mean",
        "behaviour": "SN Swipe Angle_mean",
        "clock": "tod_sin",
    }
    meaning = {
        "screen_geometry": "handset screen size and aspect ratio",
        "app_layout": "fixed application layout constants",
        "pixel_scale": "device-coordinate scale of a motion quantity",
        "behaviour": "how the person moves (least confounded)",
        "clock": "time of day at which the session occurred",
    }
    for g in ["screen_geometry", "app_layout", "pixel_scale", "behaviour", "clock"]:
        sw = int(((reg.modality == "swipe") & (reg.device_grade == g)).sum())
        tp = int(((reg.modality == "tap") & (reg.device_grade == g)).sum())
        ex = reg[reg.column == examples[g]]
        if not len(ex):
            ex = reg[reg.device_grade == g]
        f_ = str(ex.iloc[0]["formula"]) if len(ex) else ""
        c_ = str(ex.iloc[0]["column"]) if len(ex) else ""
        rows.append([g.replace("_", " "), meaning[g], str(sw), str(tp),
                     f"{c_}: {f_}"[:96]])
    m.table(rows,
            "Model inputs by provenance grade, with the formula of one "
            "representative input per grade. The complete registry, with a "
            "formula and units for all 410 entries, is released as "
            "T_A3_feature_registry.csv; Reviewer 2 asked for the formulas "
            "explicitly and they are machine-readable there rather than "
            "paraphrased here.",
            lead="A representative input and formula for each grade is given in {ref}.",
             key="t_registry", widths=[2.4, 4.0, 1.2, 1.2, 7.8], size=7.8,
            align_right={2, 3})

    m.para(
        "Two counts in the previous version did not reconcile and are corrected "
        "here. First, the clock ablation removes "
        f"{int(a4[a4.modality=='swipe'].iloc[0]['total_if_both_removed'])} swipe "
        f"inputs although Section 3.5 of the previous version described only "
        f"{int(a4[a4.modality=='swipe'].iloc[0]['explicit_clock_features'])} "
        "explicit clock features. The reconciliation is that the explicit "
        "tod_* columns are joined by "
        f"{int(a4[a4.modality=='swipe'].iloc[0]['platform_tod_covariate_columns'])} "
        "further columns derived from the platform's own time-of-day covariate; "
        "the previous text described only the first group. Second, the average "
        "number of touches per tap session is "
        f"{a6[a6.modality=='tap'].iloc[0]['mean_per_session']:.2f} "
        f"({int(a6[a6.modality=='tap'].iloc[0]['events']):,} events divided by "
        f"{int(a6[a6.modality=='tap'].iloc[0]['sessions']):,} sessions, median "
        f"{a6[a6.modality=='tap'].iloc[0]['median_per_session']:.0f}), not the "
        "22.8 previously reported, which averaged a per-participant mean "
        "instead of dividing totals.")

    m.h2("3.6. Feature-set hygiene")
    m.para(
        "A feature-group ablation rests on an assumption that is rarely "
        "stated: that the columns assigned to a group are the only columns "
        "carrying the signal that group represents. If the assumption fails, "
        "the ablation removes a label while the model retains the information, "
        "and the resulting number is an artefact. We therefore audit the "
        "feature set itself before any ablation is run. This stage did not "
        "exist in the previous version of this work, and introducing it changed "
        "one of our reported results by 27 accuracy points. It performs three "
        "checks.")
    c5 = F.t("T_C5_column_leakage_audit")
    c7 = F.t("T_C7_duplicate_signal_audit")
    raw_dup = int((c7.level == "raw released event column").sum() // 2) if len(c7) else 0
    rows = [["Check", "What it looks for", "Swipe", "Tap"],
            ["Dead columns",
             "a single distinct value across the whole corpus, so the column "
             "carries no information at all",
             str(int(((c5.modality == "swipe") & c5.dead_column).sum())),
             str(int(((c5.modality == "tap") & c5.dead_column).sum()))],
            ["Near-categorical codes",
             "at most 16 distinct values corpus-wide and constant within at "
             "least 90 % of participants, i.e. behaving as an identifier",
             str(int(((c5.modality == "swipe") & c5.near_categorical_code).sum())),
             str(int(((c5.modality == "tap") & c5.near_categorical_code).sum()))],
            ["Duplicate groups (raw)",
             "columns in the released event file that are exactly equal to one "
             "another under different names",
             str(int(((c7.modality == "swipe") & (c7.level == "raw released event column")).sum())),
             str(int(((c7.modality == "tap") & (c7.level == "raw released event column")).sum()))],
            ["Duplicate groups (features)",
             "aggregated inputs that are exactly equal to one another",
             str(int(((c7.modality == "swipe") & (c7.level == "aggregated feature")).sum())),
             str(int(((c7.modality == "tap") & (c7.level == "aggregated feature")).sum()))],
            ["**… of those, straddling grades**",
             "**a duplicate group whose members carry different provenance "
             "grades, so a grade-based ablation cannot remove the signal**",
             "**" + str(int(((c7.modality == "swipe") & (c7.level == "aggregated feature") & (c7.grades_disagree == True)).sum())) + "**",
             "**" + str(int(((c7.modality == "tap") & (c7.level == "aggregated feature") & (c7.grades_disagree == True)).sum())) + "**"]]
    m.table(rows,
            "The three hygiene checks and what they find. The final row is the "
            "one that matters for interpretation: where a duplicate group "
            "straddles provenance grades, dropping the device-graded member "
            "leaves an exact copy of the same numbers behind under a behaviour "
            "grade. Sources: T_C5_column_leakage_audit.csv, "
            "T_C7_duplicate_signal_audit.csv.",
            lead="{ref} reports what the three checks find.",
             key="t_hygiene", widths=[3.2, 8.4, 1.5, 1.5], size=8.0,
            align_right={2, 3})

    m.para(
        "The six duplicated pairs in the released swipe event file are "
        "Acceleration and Deceleration, Finger Movement Variability and Finger "
        "Orientation, Length and Path Length, Path Curvature and Straightness, "
        "and the lower-case pairs acceleration and deceleration, angle and "
        "fingerOrientation. Each pair is identical value for value across all "
        "51,895 events, not merely correlated. The tap file contains no such "
        "pairs, which is why the corrections in Section 5.3 affect swipe alone.")
    m.para(
        "Two consequences follow immediately and are carried through the "
        "remainder of the paper. The swipe feature count of 245 overstates the "
        "number of distinct inputs, so comparisons that treat feature count as "
        "a measure of model complexity are misleading on this set. More "
        "seriously, any per-feature importance analysis on the swipe data is "
        "unreliable, because a duplicated signal has its importance divided "
        "between its copies and will appear less influential than it is. The "
        "third consequence, that a grade-based ablation cannot remove a signal "
        "whose duplicate group straddles grades, is the subject of Section "
        "5.3.1.")
    return m
