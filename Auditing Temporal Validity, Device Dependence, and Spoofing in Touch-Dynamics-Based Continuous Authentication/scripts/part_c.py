#!/usr/bin/env python3
"""Methodology, including Algorithm 1."""
from pathlib import Path
import pandas as pd


def build(m, F, figdir):
    figdir = Path(figdir)

    m.h1("4. The audited evaluation framework")

    m.para(
        "This section states the framework that produces every number in "
        "Section 5. It is organised around one principle, which we arrived at "
        "empirically rather than by design: each stage must fail loudly rather "
        "than degrade silently. The principle earned its place because every "
        "error we eventually found in our own earlier analysis had produced a "
        "plausible number rather than an exception. A collapsed session key "
        "yields a smaller corpus that still trains; an underfit model yields "
        "low test accuracy that looks like distribution shift; an ablation "
        "whose signal never left the model yields a modest drop that looks like "
        "a modest dependence. None of these announces itself, and each would "
        "have passed a reviewer who was shown only the output. The six stages "
        "below are therefore organised around the failure each one makes "
        "impossible rather than around the computation each one performs.")

    m.figure(figdir / "Fig02_audit_framework.png",
             "The audited evaluation framework, which is the block diagram of "
             "Algorithm 1. Stages run top to bottom; a stage that fails its "
             "assertion halts the run. The right-hand rail names the specific "
             "failure each stage prevents. Stages B and the capacity guard in D "
             "are new relative to the previously submitted version, and each "
             "changed a reported result.",
             lead="The framework is drawn in {ref} and stated precisely as Algorithm 1.",
             key="f_framework")

    m.algorithm(
        "The audited evaluation of a touch-dynamics continuous-authentication "
        "pipeline. The procedure is stated for one modality; it is run "
        "independently for swipe and for tap.",
        [
            (0, "Input:  released event table E; participant labels y;", "b"),
            (0, "        enrolment threshold s_min; protocol set P;", "b"),
            (0, "        bootstrap replicates B; seed set S", "b"),
            (0, "Output: per-arm identification and verification results with", "b"),
            (0, "        participant-level uncertainty, and an audit trail", "b"),
            (0, "", ""),
            (0, "A. PROVENANCE AND REPAIR", "b"),
            (1, "1  for each candidate session key k in E do", ""),
            (2, "2      if k is 1:1 with startTime and 1:1 with endTime then", ""),
            (3, "3          adopt k; break", ""),
            (1, "4  assert a key was adopted           # else halt: key collapsed", "c"),
            (1, "5  t <- epoch_seconds(startTime) by explicit difference", ""),
            (1, "6  assert plausible_range(t)          # else halt: unit error", "c"),
            (0, "", ""),
            (0, "B. FEATURE-SET HYGIENE", "b"),
            (1, "7  X <- aggregate(E) per session; attach provenance grade g(.)", ""),
            (1, "8  D <- groups of columns of X that are exactly equal", ""),
            (1, "9  for each group d in D do", ""),
            (2, "10     g(d) <- union of grades over members of d", ""),
            (2, "11     collapse d to one representative input", ""),
            (1, "12 drop columns with one distinct value corpus-wide", ""),
            (1, "13 flag columns with <= 16 levels that are constant within", ""),
            (1, "   >= 90% of participants                # candidate identifiers", "c"),
            (0, "", ""),
            (0, "C. SIZE-MATCHED PARTITIONING", "b"),
            (1, "14 U <- participants with >= s_min sessions", ""),
            (1, "15 (I_day, N) <- day_blocked_split(U)   # the constrained arm", "c"),
            (1, "16 for each protocol p in P do", ""),
            (2, "17     I_p <- split(U, p, sizes = N)    # same counts, same people", "c"),
            (2, "18     assert per-participant sizes of I_p equal N", ""),
            (2, "19     assert no session appears in two partitions of I_p", ""),
            (1, "20 report Jaccard(I_p, I_day) per partition  # are they identical?", "c"),
            (0, "", ""),
            (0, "D. FIT WITH A CAPACITY GUARD", "b"),
            (1, "21 for each arm a (protocol x cohort x feature set x learner) do", ""),
            (2, "22     M_a <- fit(X[I_a^train], y[I_a^train])", ""),
            (2, "23     acc_train(a) <- accuracy(M_a, I_a^train)", ""),
            (2, "24     if acc_train(a) < 60% then mark a UNDERFIT", ""),
            (1, "25 an arm marked UNDERFIT is never read as evidence about data", "c"),
            (0, "", ""),
            (0, "E. DECIDE, THEN MEASURE", "b"),
            (1, "26 tau_global, tau_user <- freeze_thresholds(M_a, I_a^val)", ""),
            (1, "27 FAR, FRR <- rates(M_a, I_a^test, tau)    # the operating result", "c"),
            (1, "28 EER_swept <- sweep(M_a, I_a^test)        # retrospective only", "c"),
            (1, "29 attach Clopper-Pearson intervals to every rate", ""),
            (0, "", ""),
            (0, "F. INFER ON THE RIGHT UNIT", "b"),
            (1, "30 for each comparison (a, a') do", ""),
            (2, "31     d_u <- acc_u(a) - acc_u(a') for each participant u", ""),
            (2, "32     interval <- bootstrap over PARTICIPANTS, B replicates", ""),
            (2, "33     report interval, Wilcoxon signed-rank p, and Cohen's d_z", ""),
            (1, "34 Friedman blocked on participant; Holm over all pairs", ""),
            (1, "35 TOST equivalence over ALL pairs, not only against the best", ""),
        ],
        note="Stages B and the capacity guard at lines 21-25 are additions "
             "relative to the previously submitted version. Line 20 is the test "
             "that reveals two named protocols to be the same partition. Lines "
             "30-33 are the change that moves every interval in this paper from "
             "configurations to participants.")

    m.h2("4.1. Two tasks, two metric families")
    m.para(
        "Following the distinction drawn in Section 2.1, identification and "
        "verification are reported separately throughout. "
        "For identification we report rank-1 accuracy, macro-F1, balanced "
        "accuracy and CMC rank-5. For verification we report FAR and FRR at a "
        "threshold frozen on validation, with Clopper–Pearson intervals, "
        "and we additionally report a swept EER labelled as a retrospective "
        "statistic. The threshold policy is stated explicitly: scores are "
        "oriented so that higher means more genuine; ties are accepted at the "
        "threshold (score ≥ τ); per-user thresholds are used where a "
        "participant has at least two genuine and two impostor validation "
        "scores, and the global threshold is used otherwise, with the number of "
        "participants falling back recorded in every results table.")

    m.h2("4.2. Matched evaluation protocols")
    m.para(
        "Comparing protocols requires deciding which of them is permitted to "
        "determine the partition sizes, since they cannot all do so "
        "simultaneously. The day-blocked arm is the constrained one: its "
        "per-participant partition sizes are dictated by the participant's "
        "calendar-day structure and cannot be chosen freely. We therefore "
        "construct it first, read off each participant's triple of training, "
        "validation and test counts, and force every other protocol to "
        "reproduce exactly those counts on exactly those participants, with an "
        "assertion that halts the run if any count differs.")
    m.para(
        "This ordering is what allows a difference between arms to be "
        "attributed to the blocking rule rather than to the several quantities "
        "that ordinarily change alongside it. It also makes a particular "
        "outcome detectable that a conventional comparison would hide: if two "
        "protocols produce identical index sets once sizes are matched, they "
        "are not two protocols. We test for that explicitly, and Section 5.1 "
        "reports what the test found.")
    m.figure(figdir / "Fig06_protocols.png",
             "(a) One participant's sessions under each protocol, with the "
             "per-participant partition sizes held equal across the three rows. "
             "(b) Jaccard overlap between the day-blocked partition and the "
             "size-matched session-blocked partition, for every partition of "
             "both sub-modalities. The overlap is exactly 1 in all six cases: "
             "the two named protocols produce the same partition. Source: "
             "T_B4_split_identity.csv.",
             lead="{ref} illustrates the construction and gives the test that follows from it.",
             key="f_protocols")

    m.h2("4.3. Classifiers, configurations and the capacity guard")
    m.para(
        "Where the learner is not itself the variable under study, we hold it "
        "fixed: an extremely randomised trees ensemble with 300 estimators, "
        "square-root feature sampling and no bootstrap resampling. Holding it "
        "fixed matters because a learner re-tuned per arm would confound a "
        "protocol effect with a tuning effect, and because the two "
        "configurations reported under one model name in the previous version "
        "were exactly that confound (Section 5.7). Where the learner is the "
        "variable of interest, Section 5.7 varies it deliberately across seven "
        "families.")
    m.para(
        "Every arm in every table additionally records its training accuracy. "
        "This guard is not conventional, and it exists because of a concrete "
        "failure during this re-execution. A gradient-boosted multiclass model "
        "at 200 rounds reached 29 % training accuracy on 66 identities, and the "
        "resulting test accuracy would have been reported as a 44-point "
        "protocol effect had its fit not been examined. The underlying "
        "difficulty, developed in Section 6.4, is that in a many-identity "
        "setting a capacity failure and a genuine distribution shift present "
        "identically in the test metric; only the training metric separates "
        "them.")

    m.h2("4.4. Statistical analysis")
    m.para(
        "Sessions from one participant are not independent observations, and "
        "treating them as though they were produces intervals that are too "
        "narrow and tests that are too easily passed. The participant is "
        "therefore the unit of analysis everywhere. Interval estimates "
        "for any accuracy difference are obtained by resampling participants, "
        "not configurations and not sessions, and the quantity resampled is a "
        "paired per-participant difference. Pairwise model comparisons use "
        "paired per-participant accuracies with Holm correction; sample-level "
        "McNemar is computed and reported but is not used as the primary test, "
        "because it treats repeated sessions from one person as independent "
        "observations. Friedman tests are blocked on participant with average "
        "ranks for ties, and we report Kendall's W as the effect size together "
        "with the Nemenyi critical difference. Equivalence is tested by two "
        "one-sided tests over all model pairs, not only against the top-ranked "
        "model.")
    m.para(
        "One limitation of this machinery deserves statement in advance, "
        "because two results in Section 5 make it concrete. A "
        "participant-level bootstrap interval and a signed-rank test weight "
        "the same evidence differently. The bootstrap operates on the mean "
        "paired difference, which a minority of participants with large "
        "differences can carry; the signed-rank test discards ties and ranks "
        "what remains, and is correspondingly insensitive to the magnitude of "
        "those differences. Neither is wrong, but they answer slightly "
        "different questions, and an arm in which they disagree is one where "
        "the effect is concentrated rather than general. We report both "
        "wherever they could diverge and describe such arms as suggestive "
        "rather than conclusive, which is a weaker claim than either statistic "
        "alone would license.")

    m.h2("4.5. Adversarial model")
    m.para(
        "A false-acceptance rate is interpretable only alongside the capability "
        "that produced it, so every attack is specified by the triple of "
        "knowledge, access and injection point before any result is quoted; the "
        "triples appear in Section 5.8. This specification exposes a "
        "distinction the previous version did not draw. An attack against the "
        "classifier is not an attack against the deployed system: generating a "
        "feature vector the classifier accepts is a different problem from "
        "generating touch events that a sensing and feature-extraction stage "
        "would convert into that vector, and only the latter is available to an "
        "adversary who merely handles the device.")
    m.para(
        "Because the distinction is easy to assert and harder to enforce, we "
        "test it rather than claim it. For every generated vector we check the "
        "internal consistency relations that any real touch session must "
        "satisfy \u2014 a minimum no greater than a median no greater than a "
        "maximum, non-negative dispersion, non-negative durations \u2014 and "
        "report the violation rate alongside the false-acceptance rate. A "
        "generator whose accepted vectors are mostly infeasible has "
        "demonstrated something about the classifier's extrapolation behaviour "
        "rather than about spoofing.")

    m.h2("4.6. Which system is evaluated")
    m.para(
        "Reviewer 2 observed that the architecture figure in the previous "
        "version described a per-user, device-filtered, calibrated pipeline "
        "while the performance tables appeared to report a multiclass model on "
        "the full feature set. That observation was correct. We have therefore "
        "built all four systems and attached to every reported number the one "
        "that produced it. S1 is a single multiclass identification model on "
        "the full feature set. S2 adds probability calibration. S3 trains one "
        "verifier per enrolled identity. S4 is the deployment pipeline that "
        + m.fref("f_arch") + " describes: one verifier per identity, "
        "device-correlated inputs "
        "removed, calibrated, with per-user thresholds. Presenting an S1 number "
        "alongside an S4 architecture diagram is not supportable, and Section "
        "5.5 quantifies how far apart the two are.")

    m.h2("4.7. Reproducibility")
    m.para(
        "A single seed governs splitting, fitting and resampling, and the "
        "random protocol is repeated over five seeds so that its arm is not an "
        "artefact of one draw. The released package contains the feature "
        "registry with formulas and units for every input, the split manifests "
        "mapping each participant and session to a partition, a configuration "
        "registry linking every reported number to the feature set, learner, "
        "calibration and threshold policy that produced it, an environment "
        "capture with resolved library versions, and a notebook that "
        "re-executes the entire analysis from the published release. The "
        "notebook requires one line to be edited, the path to the cloned "
        "corpus; there is no undocumented state to reconstruct.")
    m.para(
        "We are deliberately literal about one point. At the time of writing "
        "the package is not a tagged release and we claim no commit "
        "identifier, because an identifier cited before it exists is not "
        "verifiable. The commands that create one accompany the package.")
    return m
