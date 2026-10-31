#!/usr/bin/env python3
"""Discussion, threats to validity, conclusion, back matter."""
from pathlib import Path
import pandas as pd
from facts import pstr


def build(m, F, figdir):
    figdir = Path(figdir)

    # ── 6. Discussion ────────────────────────────────────────────────
    m.h1("6. Discussion")

    m.h2("6.1. What survives, and what does not")
    m.para(
        "Before interpreting the results it is necessary to state which of our "
        "earlier claims they displace. We give that accounting in the paper "
        "rather than in a supplement, because a reader comparing the two "
        "versions is entitled to find the differences enumerated rather than "
        "to discover them.")
    m.csv_table(
        "manuscript_result_reconciliation.csv",
        "Reconciliation of every headline claim in the previously submitted "
        "version against the re-execution. Five claims do not survive in the "
        "form they were stated. We give this table in the paper rather than in "
        "a supplement, because a reader comparing the two versions is entitled "
        "to see the differences enumerated rather than to discover them. "
        "Source: manuscript_result_reconciliation.csv.",
        cols=["manuscript_claim", "submitted_value", "recomputed_value",
              "status"],
        headers=["Claim as submitted", "Submitted value", "Recomputed value",
                 "Status"],
        lead="{ref} enumerates every headline claim in the submitted version and what became of it.",
        key="t_reconcile", widths=[4.4, 2.8, 6.2, 2.2], size=7.0,
        fmt={"status": lambda v, r: f"**{str(v).upper()}**"},
        note="Status vocabulary: unchanged — the finding survives "
             "re-execution; revised — it survives but the number or framing "
             "changes; withdrawn — it does not survive and is removed; "
             "reframed — the underlying observation stands but means "
             "something else; new — an experiment added in response to "
             "review.")

    m.h2("6.2. The protocol effect and what a protocol name conceals")
    m.para(
        "A protocol effect exists on this corpus and is substantial, but three "
        "qualifications follow from Section 5.2 and must accompany any use of "
        "the figure. It is not a constant: it roughly doubles for swipe when "
        "the training partition shrinks, so it cannot serve as a correction "
        "factor applied to results reported elsewhere. It is not uniform "
        "across arms: once the signed-rank test is read alongside the "
        "interval, the swipe full-cohort arm proves to be carried by a "
        "minority of participants and is better described as suggestive. And "
        "it is not a property of behavioural biometrics in general, since it "
        "fails to replicate on keystroke dynamics collected from the same "
        "participants in the same release \u2014 which is the strongest single "
        "piece of evidence in this paper against generalising our own result.")
    m.para(
        "The more durable lesson concerns what a protocol name conceals. "
        "\u201cDay-blocked\u201d and \u201csession-blocked\u201d denote a "
        "blocking rule, yet the quantity that moved the accuracy was the "
        "partition size the rule happened to imply, and the ordering it "
        "denotes contributed exactly nothing. A reader given only the protocol "
        "name cannot distinguish the two, and neither could we until the sizes "
        "were matched by construction. The diagnosis matters practically as "
        "well as methodologically: a drift effect would be addressed by "
        "re-enrolment, whereas a sample-size effect is addressed by collecting "
        "more enrolment data, and the two interventions differ in cost. We "
        "therefore recommend that the per-participant partition sizes and the "
        "elapsed gaps a protocol produces be reported alongside its name as a "
        "matter of course.")

    m.h2("6.3. Device confounding, and what can honestly be said about it")
    m.para(
        "Device confounding is a problem for the field rather than for this "
        "corpus alone, since bring-your-own-device collection is the design "
        "that field-realistic studies adopt. What is not available without "
        "handset metadata is the inference usually drawn from an ablation. Our "
        "previous claim that roughly a third of the swipe result was "
        "attributable to handset geometry is therefore withdrawn, not because "
        "the measurement was wrong but because the quantity it purported to "
        "estimate is not identifiable from data that records no handset. No "
        "amount of further analysis on this corpus would recover it.")
    m.para(
        "Two statements can be made in its place. The first is operational: an "
        "impostor holding the victim's handset is accepted far more often, and "
        "for tap roughly eight times more often. That is a measurable "
        "consequence of device-correlated cues which requires no attribution "
        "to hardware at all, and for a practitioner deciding whether to deploy "
        "such a system it is the more relevant quantity. The second is "
        "methodological and arose from our own error: an ablation is only as "
        "good as the duplicate check preceding it, and six pairs of "
        "identically-valued columns under different names were sufficient to "
        "make a feature-group ablation report 73.39 % where the defensible "
        "figure is 46.34 %. We draw attention to this because the paper argues "
        "that evaluation design distorts reported performance, and an instance "
        "of exactly that in our own pipeline is evidence for the argument "
        "rather than an embarrassment to be minimised.")

    m.h2("6.4. Two silent failures, and a guard for each")
    m.para(
        "The two failures encountered during this re-execution share a "
        "structure that we believe generalises beyond this corpus, and which "
        "is the reason Algorithm 1 takes the form it does. In each case the "
        "failure produced a plausible number rather than an error, and in each "
        "case only an auxiliary measurement \u2014 one that nothing in the "
        "conventional reporting pipeline would have prompted us to take \u2014 "
        "distinguished the failure from a finding.")
    m.para(
        "The first is a capacity failure. A gradient-boosted multiclass learner "
        "at 200 rounds reached only 29 % training accuracy on 66 identities and "
        "would have been reported as a 44-point protocol effect. The diagnosis "
        "matters: the same learner at 600 rounds reaches 100 % training "
        "accuracy and 93.35 % test accuracy, statistically indistinguishable "
        "from the randomised tree ensembles. This is not a claim that boosting "
        "is unsuited to the problem; it is a claim about capacity, because a "
        "one-vs-all boosted model must grow roughly K × n_estimators trees "
        "and a round count that is ample for a binary task can be far short of "
        "convergence at 66–90 classes. In a many-identity setting with few "
        "sessions per identity, an underfit model and a genuine distribution "
        "shift present identically, and only the training accuracy separates "
        "them.")
    m.para(
        "The second is the duplicate-column failure of Section 5.3.1, which is "
        "silent in precisely the same way. The arm runs to completion, "
        "produces a number consistent with a modest device dependence, and "
        "nothing in the output indicates that the signal never left the model. "
        "What makes both failures instructive is their asymmetry of cost: each "
        "check is cheap \u2014 one training-set prediction, one pass over the "
        "columns \u2014 while the consequence of omitting it is a reported "
        "result wrong by tens of accuracy points that no reviewer could detect "
        "from the output alone. We therefore recommend that a reported "
        "training accuracy for every arm, and a duplicate check before every "
        "ablation, be treated as standard practice in this literature, and "
        "Algorithm 1 places both where the pipeline can enforce them.")

    m.h2("6.5. Spoofing: what the forgery result does and does not show")
    m.para(
        "The forgery result is a statement about feature-space injection by an "
        "adversary already inside the pipeline, and it says nothing about "
        "spoofing at the touchscreen. Within that boundary, the previous "
        "version's interpretation was not merely unsupported but inverted. A "
        "generator constrained to produce internally consistent vectors, "
        "operating with identical attacker access, achieves markedly lower "
        "false acceptance than an unconstrained Gaussian one. The explanation "
        "is that the unconstrained generator's apparent advantage derives from "
        "producing vectors that could not arise from any real touch session at "
        "all, so what it demonstrates is the classifier's behaviour far "
        "outside the data manifold rather than its vulnerability to forgery.")
    m.para(
        "The general point is that simplicity of a generator does not make its "
        "result a conservative bound. A bound requires an argument that no "
        "admissible stronger attack does better, and \u201cadmissible\u201d "
        "must be defined by feasibility rather than by sophistication. Where "
        "the comparison has been run, as here, the evidence points the other "
        "way.")
    m.para(
        "Of the adversarial results, replay carries the clearest deployment "
        "consequence. Genuine sessions excluded from model fitting are "
        "accepted almost always, which is exactly what a system possessing no "
        "notion of freshness should be expected to do. The appropriate "
        "response is architectural rather than statistical, and " +
        m.fref("f_arch") + " accordingly marks the freshness and liveness "
        "controls as unimplemented rather than drawing them as components of "
        "a system we evaluated.")

    m.h2("6.6. Implications for practice")
    m.bullets([
        [("Report the partition sizes and elapsed gaps a protocol produces, "
          "not only its name.", "")],
        [("Check for exactly-duplicated columns before running any feature-group "
          "ablation, and merge duplicate groups into single inputs.", "")],
        [("Record the training accuracy of every arm, and never read an "
          "underfit arm as evidence about the data.", "")],
        [("Separate the operating point from the retrospective summary: an EER "
          "swept over test scores is not a FAR and FRR at a frozen threshold.", "")],
        [("Resample participants, not configurations or sessions, and report "
          "the signed-rank test alongside the interval when the two could "
          "disagree.", "")],
        [("State attacker capability as a triple, and audit whether generated "
          "inputs are physically realisable before quoting a false-acceptance "
          "rate.", "")]])

    # ── 7. Threats to validity ───────────────────────────────────────
    m.h1("7. Threats to validity and limitations")
    m.para(
        "We separate the limitations by the kind of inference each one "
        "threatens, and we state for each what would be required to remove it "
        "rather than merely noting its presence.")

    m.h2("7.1. Construct validity")
    m.para(
        "Rank-1 accuracy on a closed set of enrolled identities is not the "
        "quantity a deployed continuous-authentication system optimises, and we "
        "report verification metrics alongside it everywhere. Sessions are "
        "short gamified rounds of approximately 11 seconds for swipe and 10 "
        "seconds for tap; this does not establish performance under continuous "
        "operation, and we draw no conclusion about it.")

    m.h2("7.2. Internal validity")
    m.para(
        "The same-device takeover is a simulation under a stated independence "
        "assumption, and only screen-geometry and app-layout columns are "
        "transferred, so the reported increase is a bound rather than a field "
        "measurement. The feature set as released contains dead and duplicated "
        "columns; we document them rather than silently dropping them, because "
        "the previously submitted results were computed with them present, and "
        "we report every number on the feature set as released with the "
        "duplicate-aware correction given alongside rather than substituted in.")

    m.h2("7.3. External validity")
    m.para(
        "This is the weakest dimension of the work and we do not present it "
        "otherwise. No cross-dataset evaluation was performed, so whether any "
        "of these effects transfers to another corpus is untested; removing "
        "this limitation requires applying the procedure of Algorithm 1 to a "
        "public corpus, which we were unable to do here. The within-corpus "
        "cross-modality replication of Section 5.10 is a weaker substitute, "
        "and it returns a negative result that we take seriously rather than "
        "setting aside: the protocol effect we measure is a property of these "
        "touch sub-modalities on this corpus, and nothing in our data licenses "
        "extending it to behavioural biometrics generally. The cohort is "
        "further drawn from a single university population in one city, and "
        "the enrolment criterion of ten sessions is an inclusion rule adopted "
        "to make per-participant partitioning feasible, not evidence that ten "
        "sessions suffice for enrolment in deployment.")

    m.h2("7.4. Statistical conclusion validity")
    m.para(
        "Where the participant-level interval and the signed-rank test "
        "disagree, we report both and describe the arm as suggestive; we do "
        "not resolve the disagreement in favour of whichever is more "
        "convenient. Failure to establish equivalence within ±1 percentage "
        "point is not evidence of a meaningful difference, and at these "
        "per-participant test sizes the equivalence test has little power, so "
        "the all-pairs result is uninformative about equivalence rather than "
        "evidence against it.")

    m.h2("7.5. Data provenance")
    m.para(
        "The corpus, the pipeline and the audit are all the authors' own work. "
        "One defect is in the released data and one was in the analysis code, "
        "and the distinction is drawn in Section 3.2 rather than elided.")

    # ── 8. Conclusion ────────────────────────────────────────────────
    m.h1("8. Conclusion")
    m.para(
        "We set out to measure what evaluation design does to reported "
        "performance in touch-dynamics continuous authentication, using a "
        "corpus and a pipeline that are both our own, and varying each design "
        "choice deliberately rather than in combination. Holding "
        "per-participant partition sizes fixed by construction establishes "
        "three things about the temporal dimension: a protocol effect is real "
        "but conditional on the cohort and the partition size; the much larger "
        "effect we had attributed to calendar-day blocking was a "
        "partition-size effect whose ordering term is exactly zero; and the "
        "effect does not replicate on a second modality collected from the "
        "same participants.")
    m.para(
        "Auditing the feature set before ablating it reveals that six pairs of "
        "byte-identical columns in the released data rendered our own device "
        "ablation incapable of removing the signal it named, and corrects one "
        "of our figures downward by 27 accuracy points. Auditing attacker "
        "capability rather than attack narrative shows that a high "
        "false-acceptance rate under Gaussian feature injection was an "
        "artefact of infeasible vectors, and that a more feasible generator "
        "with identical access performs considerably worse, which inverts the "
        "conservative-bound reading we had offered. Where the causal question "
        "about hardware proved unidentifiable, measuring the same-device "
        "takeover replaced it with an answerable operational one, and for tap "
        "the answer is an eightfold rise in false acceptance.")
    m.para(
        "Three further results are negative and we report them as such: the "
        "fusion gain over the better single modality has a participant-level "
        "interval containing zero, the participant-constant codes we "
        "identified do not explain the device dependence, and the equal error "
        "rate is insensitive to the choice of estimator. Reporting them "
        "matters for the same reason the corrections do. A paper arguing that "
        "evaluation design distorts reported performance cannot suppress the "
        "instances of that distortion it finds in its own work without "
        "undermining the argument it makes.")
    m.para(
        "The durable contribution is accordingly not the corrections but the "
        "procedure that produced them. Stated as Algorithm 1 and released with "
        "the artefacts needed to execute it, that procedure is applicable to "
        "any corpus of this kind, and the two guards it introduces \u2014 a "
        "training accuracy recorded for every arm and a duplicate check "
        "preceding every ablation \u2014 cost little and would have prevented "
        "both of the silent failures described here. Whether the effects we "
        "measure transfer to other corpora remains open, and settling it is "
        "the most direct extension of this work.")

    # ── back matter ──────────────────────────────────────────────────
    m.h1("CRediT authorship contribution statement")
    m.para(
        "Animaw Kerie Aseres: Conceptualization, Methodology, Software, "
        "Formal analysis, Investigation, Data curation, Writing – original "
        "draft, Visualization. Lemlem Kassa Tegegne: Methodology, Validation, "
        "Writing – review and editing. Wongel Dawit Daniel: Investigation, "
        "Data curation, Writing – review and editing. Asrat Mulatu Beyene: "
        "Supervision, Methodology, Writing – review and editing.")

    m.h1("Declaration of competing interests")
    m.para(
        "The authors declare that they have no known competing financial "
        "interests or personal relationships that could have appeared to "
        "influence the work reported in this paper.")

    m.h1("Data and code availability")
    m.para(
        "The BahriApp corpus is available at "
        "https://github.com/animawkerie/BahriApp-Dataset. The analysis package "
        "accompanying this paper contains the feature registry with formulas "
        "and units, the split manifests, the configuration registry, the "
        "per-arm result tables named throughout this paper, the figures, the "
        "environment capture, and a notebook that re-executes the whole "
        "analysis from the published release. At the time of submission the "
        "package is not yet a tagged release and we claim no commit identifier; "
        "the commands to create one accompany the package, and a tag and SHA "
        "will be cited here on acceptance.")

    m.h1("Acknowledgements")
    m.para(
        "We thank the study participants, and we thank the three anonymous "
        "reviewers, whose objections prompted the feature-set hygiene stage, "
        "the capacity guard, the same-device takeover experiment and the "
        "capability-indexed attack taxonomy. Several of the corrections in "
        "Table " + str(m.tab_ids["t_reconcile"]) + " run against our own "
        "earlier claims and would not have been found without that review.")

    m.h1("References")
    refs = [
        "Antal, M., Szabó, L.Z., 2016. Biometric authentication based on "
        "touchscreen swipe patterns. Procedia Technology 22, 862–869.",
        "Bland, J.M., Altman, D.G., 1995. Multiple significance tests: the "
        "Bonferroni method. BMJ 310, 170.",
        "Clopper, C.J., Pearson, E.S., 1934. The use of confidence or fiducial "
        "limits illustrated in the case of the binomial. Biometrika 26, "
        "404–413.",
        "Demšar, J., 2006. Statistical comparisons of classifiers over "
        "multiple data sets. Journal of Machine Learning Research 7, 1–30.",
        "Efron, B., Tibshirani, R.J., 1993. An Introduction to the Bootstrap. "
        "Chapman and Hall, New York.",
        "Frank, M., Biedert, R., Ma, E., Martinovic, I., Song, D., 2013. "
        "Touchalytics: on the applicability of touchscreen input as a "
        "behavioral biometric for continuous authentication. IEEE Transactions "
        "on Information Forensics and Security 8, 136–148.",
        "Friedman, M., 1937. The use of ranks to avoid the assumption of "
        "normality implicit in the analysis of variance. Journal of the "
        "American Statistical Association 32, 675–701.",
        "Geurts, P., Ernst, D., Wehenkel, L., 2006. Extremely randomized "
        "trees. Machine Learning 63, 3–42.",
        "Georgiev, M., Eberz, S., Turner, H., Lovisotto, G., Martinovic, I., "
        "2022. Common evaluation pitfalls in touch-based authentication "
        "systems, in: Proceedings of the ACM Asia Conference on Computer and "
        "Communications Security (ASIA CCS '22), pp. 1049–1063.",
        "Holm, S., 1979. A simple sequentially rejective multiple test "
        "procedure. Scandinavian Journal of Statistics 6, 65–70.",
        "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., "
        "Liu, T.-Y., 2017. LightGBM: a highly efficient gradient boosting "
        "decision tree, in: Advances in Neural Information Processing Systems "
        "30, pp. 3146–3154.",
        "Kendall, M.G., Babington Smith, B., 1939. The problem of m rankings. "
        "Annals of Mathematical Statistics 10, 275–287.",
        "Lakens, D., 2017. Equivalence tests: a practical primer for t tests, "
        "correlations, and meta-analyses. Social Psychological and Personality "
        "Science 8, 355–362.",
        "Nemenyi, P., 1963. Distribution-free Multiple Comparisons. Ph.D. "
        "thesis, Princeton University.",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., "
        "Grisel, O., et al., 2011. Scikit-learn: machine learning in Python. "
        "Journal of Machine Learning Research 12, 2825–2830.",
        "Schuirmann, D.J., 1987. A comparison of the two one-sided tests "
        "procedure and the power approach for assessing the equivalence of "
        "average bioavailability. Journal of Pharmacokinetics and "
        "Biopharmaceutics 15, 657–680.",
        "Serwadda, A., Phoha, V.V., Wang, Z., 2013. Which verifiers work? A "
        "benchmark evaluation of touch-based authentication algorithms, in: "
        "IEEE Sixth International Conference on Biometrics: Theory, "
        "Applications and Systems (BTAS), pp. 1–8.",
        "Shen, C., Zhang, Y., Guan, X., Maxion, R.A., 2018. Performance "
        "analysis of touch-interaction behavior for active smartphone "
        "authentication. IEEE Transactions on Information Forensics and "
        "Security 11, 498–513.",
        "Sugrim, S., Liu, C., McLean, M., Lindqvist, J., 2019. Robust "
        "performance metrics for authentication systems, in: Network and "
        "Distributed System Security Symposium (NDSS).",
        "Wilcoxon, F., 1945. Individual comparisons by ranking methods. "
        "Biometrics Bulletin 1, 80–83.",
    ]
    for r in refs:
        p = m._p(r, size=9, space_after=4)
        p.paragraph_format.left_indent = __import__("docx").shared.Cm(0.75)
        p.paragraph_format.first_line_indent = __import__("docx").shared.Cm(-0.75)
    return m
