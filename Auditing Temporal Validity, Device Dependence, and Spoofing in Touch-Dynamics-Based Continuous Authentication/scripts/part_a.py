#!/usr/bin/env python3
"""Front matter, abstract, introduction."""
from pathlib import Path
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from facts import pstr


def build(m, F, figdir):
    figdir = Path(figdir)

    # ── front matter ─────────────────────────────────────────────────
    m.title("Auditing Temporal Validity, Device Dependence, and Spoofing in "
            "Touch-Dynamics-Based Continuous Authentication")
    m.authors(
        "Animaw Kerie Aseres a,c,*, Lemlem Kassa Tegegne a,c, "
        "Wongel Dawit Daniel d, and Asrat Mulatu Beyene b,c",
        ["a Department of Software Engineering, Addis Ababa Science and "
         "Technology University, Addis Ababa, Ethiopia",
         "b Department of Electrical and Computer Engineering, Addis Ababa "
         "Science and Technology University, Addis Ababa, Ethiopia",
         "c High-Performance Computing and Big Data Analytics Center of "
         "Excellence, AASTU, Addis Ababa, Ethiopia",
         "d Languages and Spatial Technologies Lab, Carnegie Mellon University "
         "Africa, Kigali, Rwanda"],
        "* Corresponding author. E-mail: animaw.kerie@kue.edu.et")

    # ── values quoted in the abstract ────────────────────────────────
    sw_pen = F.ci("T_B3_paired_protocol_penalty",
                  "comparison=='swipe|B1|random-minus-session'",
                  "mean_diff_pp", "ci_lo", "ci_hi")
    sw_p = pstr(float(F.v("T_B3_paired_protocol_penalty",
                          "comparison=='swipe|B1|random-minus-session'",
                          "wilcoxon_p")))
    tp_pen = F.ci("T_B3_paired_protocol_penalty",
                  "comparison=='tap|B1|random-minus-session'",
                  "mean_diff_pp", "ci_lo", "ci_hi")
    size_sw = F.ci("T_B6_penalty_decomposition",
                   "modality=='swipe' and component=='partition-size change'",
                   "mean_diff_pp", "ci_lo", "ci_hi")
    dup_a4 = F.ci("T_C8_duplicate_aware_ablation",
                  "modality=='swipe' and arm=='A4-behaviour-only'",
                  "paired_diff_pp", "paired_ci_lo", "paired_ci_hi")
    tko = F.ci("T_C4_same_device_takeover",
               "modality=='tap' and protocol=='session'",
               "delta_pp", "delta_ci_lo", "delta_ci_hi")
    tko_from = F.f("T_C4_same_device_takeover",
                   "modality=='tap' and protocol=='session'",
                   "far_zero_effort_pct")
    tko_to = F.f("T_C4_same_device_takeover",
                 "modality=='tap' and protocol=='session'",
                 "far_same_device_takeover_pct")
    c1 = F.f("T_G2_attack_results",
             "modality=='swipe' and protocol=='session' and "
             "attack=='C1-gaussian-injection'", "far_per_user_mean_pct")
    c2 = F.f("T_G2_attack_results",
             "modality=='swipe' and protocol=='session' and "
             "attack=='C2-constraint-respecting'", "far_per_user_mean_pct")
    d2 = F.f("T_G2_attack_results",
             "modality=='swipe' and protocol=='session' and "
             "attack=='D2-replay-HELD-OUT-genuine'", "far_per_user_mean_pct")
    fus = F.ci("T_H2_fusion_paired_gain",
               "protocol=='session' and fusion=='fusion-product-prior-corrected' "
               "and baseline=='swipe-only'", "mean_diff_pp", "ci_lo", "ci_hi")
    ks = F.ci("T_I4_cross_modality",
              "comparison=='keystroke|random-minus-session'",
              "mean_diff_pp", "ci_lo", "ci_hi")
    neq = F.n("T_E5_equivalence_all_pairs", "equivalent==True")
    nall = F.n("T_E5_equivalence_all_pairs")
    dup_as = F.f("T_C8_duplicate_aware_ablation",
                 "modality=='swipe' and arm=='A4-behaviour-only'",
                 "acc_as_graded_pct")
    dup_aw = F.f("T_C8_duplicate_aware_ablation",
                 "modality=='swipe' and arm=='A4-behaviour-only'",
                 "acc_duplicate_aware_pct")

    # ── abstract ─────────────────────────────────────────────────────
    m.h1("Abstract")
    m.rich([
        ("An accuracy reported for a touch-dynamics continuous-authentication "
         "system is the joint product of a corpus, a feature set, a learner and "
         "an evaluation design, and the last of these is the one most often "
         "left implicit. We therefore re-execute our own corpus and our own "
         "pipeline with each design choice varied deliberately and measured "
         "separately, rather than varied together and reported as a single "
         "effect. BahriApp is a touch-dynamics corpus we collected from "
         "Ethiopian university participants under a bring-your-own-device "
         "protocol; the pipeline audited here is likewise ours, so what follows "
         "is a self-audit rather than an audit of an external benchmark. "
         "Holding per-participant partition sizes fixed by construction shows "
         "that a protocol effect is real but conditional: random splitting "
         "overstates rank-1 accuracy by ", ""),
        (f"{sw_pen} on swipe", "b"),
        (f" (n = 72), although the signed-rank test on the same pairs gives "
         f"p = {sw_p}, so that arm is suggestive rather than conclusive, and by ", ""),
        (f"{tp_pen} on tap", "b"),
        (" (n = 90). The much larger penalty we had attributed to calendar-day "
         "blocking does not survive the same control. Under matched sizes the "
         "day-blocked and session-blocked partitions are the ", ""),
        ("same partition", "i"),
        (" (Jaccard = 1.0000 on every partition of both sub-modalities), day "
         "ordering contributes exactly +0.00 pp, and the penalty resolves "
         "almost entirely into a change of training-partition size ", ""),
        (f"({size_sw} on swipe)", "b"),
        (". Because the release records no handset metadata of any kind, a "
         "causal hardware share is not identifiable; we report device-", ""),
        ("correlated", "i"),
        (" proxies instead and convert the unidentifiable causal question into "
         "an operational one, measuring a same-device takeover in which an "
         "impostor using the victim's own handset raises tap false acceptance "
         "from ", ""),
        (f"{tko_from} % to {tko_to} %", "b"),
        (f" ({tko}). Auditing the feature set before ablating it exposed an "
         f"error in our own earlier analysis: the released swipe file contains "
         f"six pairs of byte-identical columns under different names, so "
         f"dropping a device-graded column left an exact copy behind under a "
         f"behaviour grade. With duplicate groups treated as single inputs, "
         f"swipe accuracy from behaviour alone falls from {dup_as} % to ", ""),
        (f"{dup_aw} %", "b"),
        (f" ({dup_a4}); we report this correction in full because it runs "
         f"against our own earlier claim. The headline spoofing result proves "
         f"to be an artefact of infeasible synthetic inputs: a Gaussian "
         f"feature-space generator reaches ", ""),
        (f"{c1} % false acceptance where a constraint-respecting generator with "
         f"identical attacker access reaches {c2} %", "b"),
        (f", and every Gaussian sample violates at least one feasibility "
         f"constraint, so simplicity of the generator does not make its result a "
         f"conservative bound. Replay of genuine sessions excluded from fitting "
         f"is accepted {d2} % of the time, which preserves the replay finding "
         f"but for a different reason than we gave. Three further audits return "
         f"negative results that we report rather than omit: the fusion gain "
         f"over the better single modality has a participant-level interval "
         f"containing zero ({fus}); the protocol effect does not replicate on "
         f"keystroke dynamics from the same participants ({ks}); and the equal "
         f"error rate is insensitive to the choice of estimator. Equivalence "
         f"within ±1 accuracy point is established for {neq} of {nall} "
         f"model pairs, which is uninformative rather than evidence of "
         f"difference. The durable contribution is the auditing procedure "
         f"rather than the corrections it produced, and we release the splits, "
         f"the feature registry with formulas, the per-configuration outcomes "
         f"and the analysis code so that it can be repeated.", "")],
        size=9.6, space_after=8)

    m.rich([("Keywords: ", "bi"),
            ("Behavioural biometrics; continuous authentication; touch dynamics; "
             "evaluation protocol; device confounding; feature-set hygiene; "
             "equal error rate; reproducibility", "i")],
           size=9.6, align=AL.LEFT, space_after=4)

    # ── 1. Introduction ──────────────────────────────────────────────
    m.h1("1. Introduction")
    m.para(
        "For a large and growing share of the world's population the smartphone "
        "is the primary terminal for financial, medical and governmental "
        "transactions. Entry-point authentication secures the moment of unlock "
        "and nothing thereafter, which is why continuous authentication from "
        "behavioural signals has attracted sustained attention. Among those "
        "signals, touch dynamics has been studied most heavily, for practical "
        "reasons: it requires no additional sensor, it is available whenever "
        "the user is interacting with the device, and its features are cheap "
        "enough to compute on the handset itself.")
    m.para(
        "The accuracies reported for such systems are consistently high, and "
        "that consistency is itself worth examining. Any reported accuracy is "
        "produced jointly by a corpus, a feature set, a learner and an "
        "evaluation design. The first three are normally described in enough "
        "detail to be scrutinised; the fourth is often reduced to a protocol "
        "name. This matters because a protocol name can conceal several "
        "simultaneous changes. Partitioning a participant's sessions by "
        "calendar day rather than at random alters the ordering of the data, "
        "but it also alters how much training data each participant "
        "contributes and which participants remain eligible at all. When a "
        "penalty is then attributed to the ordering, the attribution rests on "
        "an assumption that the other changes were inconsequential, and that "
        "assumption is rarely tested.")

    m.h2("1.1. What prior work has established, and what it leaves open")
    m.para(
        "A substantial literature has demonstrated that touch interaction "
        "carries discriminative information about the person producing it. "
        "Frank et al. (2013) established the descriptor family on which much "
        "subsequent work builds, and later studies have broadened the feature "
        "set, the learner and the deployment assumption, with correspondingly "
        "higher reported accuracies. Running alongside this is a smaller and "
        "more sceptical line of work asking whether those accuracies survive "
        "realistic evaluation. Georgiev et al. (2022) is the most directly "
        "relevant contribution, identifying phone-model mixing and "
        "non-contiguous training data as sources of optimism in this "
        "literature.")
    m.para(
        "That work establishes that evaluation design matters. It does not, "
        "however, isolate which component of a design is responsible, because "
        "the protocols it compares differ in several respects simultaneously. "
        "The distinction is not pedantic. If a temporal penalty arises from the "
        "ordering of sessions, it is evidence of behavioural drift and it "
        "should be expected to grow with the interval between enrolment and "
        "use. If the same penalty arises instead from the smaller training "
        "partition that a temporal rule happens to produce, it is evidence "
        "about sample size, it will not grow with elapsed time, and a "
        "practitioner who responds by collecting more enrolment data will see "
        "it shrink. The two diagnoses imply opposite remedies, and "
        "distinguishing them requires holding partition size fixed while the "
        "blocking rule varies.")
    m.para(
        "A parallel difficulty affects the interpretation of device effects. "
        "Under bring-your-own-device collection, every quantity that is "
        "constant within a participant is confounded with participant "
        "identity, and an ablation that removes such quantities will reduce "
        "accuracy whether the underlying cause is the handset, a fixed "
        "application layout or an invariant personal habit. Attributing the "
        "resulting loss to hardware requires metadata that most corpora, "
        "including ours, do not record. A third difficulty concerns adversarial "
        "evaluation, where a false-acceptance rate obtained by submitting "
        "synthetic feature vectors is frequently reported without stating what "
        "the adversary would have to know, reach and control in order to submit "
        "them, and without establishing that the vectors could have arisen from "
        "any physically realisable interaction.")

    m.h2("1.2. Provenance of the corpus and the scope of this audit")
    m.para(
        "We state the provenance of the material plainly, because the first "
        "version of this manuscript did not. BahriApp is our own corpus, "
        "collected by the authors under our own institution's ethics approval "
        "and released from the corresponding author's repository, and the "
        "analysis pipeline examined here is likewise ours. This is therefore a "
        "self-audit of an authored corpus and an authored pipeline rather than "
        "an audit of an independently established benchmark, and we no longer "
        "describe it as the latter.")
    m.para(
        "One consequence of that scope deserves to be stated before any result "
        "is reported. Correcting defects in one's own data preparation is "
        "necessary but is not in itself a research contribution. What "
        "generalises beyond this corpus is the procedure that located the "
        "defects and the measurements the procedure makes possible: a "
        "decomposition that separates the blocking rule from partition size "
        "and cohort, a feature-set hygiene stage that must precede any "
        "ablation, an operational bound on same-device takeover, and an attack "
        "taxonomy indexed by capability rather than by narrative. The "
        "corrections themselves are specific to BahriApp; the procedure is not.")

    m.h2("1.3. Research questions and contributions")
    m.para(
        "Four questions remain open after the prior work described above, and "
        "each is answered here by a specific experiment rather than by "
        "argument. We state them as questions because, for two of them, the "
        "answer we obtained contradicts what we reported previously.")
    m.numbered([
        [("Does a temporal blocking rule change anything once partition sizes "
          "are held fixed? ", "b"),
         ("Section 5.1 constructs the comparison so that the blocking rule is "
          "the only thing that varies, and finds that day-blocking and "
          "session-blocking then coincide exactly, which withdraws the "
          "interpretation we had placed on the day-blocked arm.", "")],
        [("How much of a feature-group ablation survives the feature set it is "
          "run on? ", "b"),
         ("Section 5.3 shows that an ablation which does not first merge "
          "exactly-duplicated columns can remove the name of a signal while "
          "leaving the signal itself in the model, and corrects one of our own "
          "figures downward by 27 accuracy points as a result.", "")],
        [("What is the operational cost of device-correlated features when the "
          "causal question cannot be answered? ", "b"),
         ("Section 5.4 replaces the unidentifiable question with a measurable "
          "one by simulating an impostor who operates the victim's own handset, "
          "and reports the resulting rise in false acceptance as a bound.", "")],
        [("What does a high false-acceptance rate under feature injection "
          "actually demonstrate? ", "b"),
         ("Section 5.8 separates the adversary's capability from the attack's "
          "outcome and audits whether each generated vector could correspond to "
          "a physically realisable touch session, which reverses the "
          "interpretation we had given.", "")]])
    m.para(
        "Taken together, these yield the following contributions. We give an "
        "auditing procedure, stated as Algorithm 1 and drawn as a block "
        "diagram, whose six stages each prevent a specific class of silent "
        "failure, by which we mean a failure that produces a plausible number "
        "rather than an error. We give a size-matched protocol comparison that "
        "separates the blocking rule from the partition size and the cohort, "
        "together with a split-identity test that determines when two "
        "differently named protocols are in fact the same partition. We "
        "introduce a feature-set hygiene stage — duplicate detection, "
        "dead-column detection and participant-constant code detection — and "
        "demonstrate that it must precede any feature-group ablation. We "
        "measure a same-device takeover, which converts an unidentifiable "
        "causal question about hardware into an answerable operational one. We "
        "specify an attacker taxonomy indexed by the triple of knowledge, "
        "access and injection point, with a feasibility audit of every "
        "generated feature vector. Finally, we reconcile the present results "
        "against those previously submitted, including five claims that do not "
        "survive re-execution and are withdrawn or corrected here.")
    m.para(
        "We have removed the unqualified priority claims that appeared in the "
        "earlier version. We do not claim precedence over Georgiev et al. "
        "(2022) in identifying that evaluation design distorts reported "
        "performance; our contribution is the controlled decomposition of which "
        "design component is responsible, and the auditing procedure that makes "
        "such a decomposition routine.")

    m.figure(figdir / "Fig01_deployment_architecture.png",
             "The deployment architecture. Blocks with a solid border were "
             "implemented and evaluated here; the four systems S1–S4 are "
             "reported separately throughout because they do not produce "
             "interchangeable numbers, and Section 5.5 quantifies the gap "
             "between them. Blocks with a dashed grey border are architectural "
             "recommendations that were neither implemented nor evaluated. The "
             "replay result quoted at the foot of the figure is the reason "
             "those two controls are load-bearing for any real deployment.",
             lead="{ref} sets out the architecture under discussion and "
                  "distinguishes, at the outset, the components we implemented "
                  "and evaluated from those we only recommend.",
             key="f_arch")

    m.para(
        "The remainder of the paper is organised as follows. Section 2 "
        "positions the work against the literature. Section 3 describes the "
        "corpus, the two defects it contains and the provenance registry for "
        "the feature set. Section 4 states the audited evaluation framework "
        "and Algorithm 1. Section 5 reports the results, Sections 6 and 7 "
        "interpret them and set out the limitations, and Section 8 concludes.")
    return m
