# Manuscript revision guidance
## COSE-D-26-05892 — what must change, section by section

Derived from the executed experiments in this package. Each item names the
evidence that forces the change. Nothing here is stylistic; every entry is a
claim the current text cannot support, a number that moved, or a finding that
did not exist in the submitted version.

---

## Title and framing

The submitted framing — an *audit* that yields *corrections* — is what Reviewer 1
challenged as not constituting a contribution. The re-execution supplies a
different and defensible framing: the paper is about **what evaluation design
choices do to reported performance in touch-dynamics authentication**, with
BahriApp as the vehicle.

Four results carry that framing and none of them existed in the submitted
version:

1. A protocol labelled "day-blocked" is **not a distinct protocol**; its apparent
   penalty was a partition-size effect.
2. A feature-group ablation that does not first check for **duplicate columns**
   can report a number 27 points too high, and ours did.
3. A **same-device takeover** is the dominant practical risk, and it is large.
4. The headline spoofing number was an **artefact of infeasible synthetic
   vectors**.

---

## Abstract

| Remove | Replace with |
|---|---|
| "46.1 points when the holdout is blocked by calendar day" | Day-blocking is session-blocking under matched sizes (Jaccard 1.0000); ordering contributes +0.00 pp; the penalty decomposes to partition size (+13.06 pp swipe). |
| "roughly a third ... attributable to handset geometry" | A geometry-only classifier reaches 85.81 % against 86.47 % for the full set — a device-**correlated** proxy, not a hardware share. |
| "behaviour alone reaches 73.4 %" | **46.34 %.** The released swipe file carries six pairs of byte-identical columns under different names; the ablation removed one member and left its twin, so the device signal never left the model (−27.08 pp [−34.23, −20.47]). |
| "a statistical forgery ... is accepted 97 % of the time" | Swipe, **session-blocked**: Gaussian injection 86.88 % [79.16, 93.40] vs constraint-respecting injection 17.78 % [11.18, 25.07] under identical attacker access; the conservative-bound claim is withdrawn. (Random protocol: 84.65 % vs 12.50 %. Always name the protocol — the two arms are not interchangeable.) |
| "replay ... 100 %" | Distinguish replay of fitted rows from replay of held-out genuine sessions. |
| "no pair of models is statistically equivalent" | Quote the **all-pairs** equivalence count from `T_E5`, and acknowledge the ±1 pp margin is hard to establish at these per-user test sizes. |
| fusion "improves on the better single modality by 2.0 points" | The paired participant-level interval for the gain over swipe-only **includes zero**. |

Add the same-device takeover result: tap FAR rises from 2.54 % to 19.72 %
(+17.18 pp [+12.84, +22.16]).

---

## 1. Introduction

- Drop or scope every "first" claim (R2-1).
- State explicitly that the corpus, the pipeline and the audit are all the
  authors' own work; this is a self-audit of an authored corpus, not an audit of
  an external benchmark (R1-1a).
- Position against Georgiev et al. (2022) directly: they cover phone-model mixing
  and non-contiguous training data. The residual contribution is the
  **size-matched construction**, the **blocking-unit decomposition**, the
  **same-device takeover bound**, and the **duplicate-aware ablation**.

---

## 2. Related work

- Add a sentence before Table 1 stating the entries are **not controlled
  comparisons** and must not be read as a performance ranking: datasets,
  participants, sensing modalities, feature definitions and protocols all differ
  (R1-2a).
- Add the Touchalytics-style baseline results from `T_I1` as the only
  like-for-like comparison in the paper, with the deviations from the published
  method quoted from `T_I2`.
- Complete or remove the Ahmed et al. and Lu et al. entries (R2-9b).

---

## 3. Dataset and preprocessing

Rewrite the defect subsection around `T_F1`/`T_F2`:

- **Defect 1** is in the published release. `Tap Data.csv` stores `sessionId` in
  scientific notation for 100 % of rows: 537 distinct labels for 4,150 true
  sessions. Note that `Keystroke Data English.csv` in the same release is
  unaffected, so this is a per-file export fault.
- **Defect 2** is **not** in any file. Both copies store ISO-8601 strings; the
  unit error is in the analysis code. Describing it as a data defect is wrong.
- Show the repair as a validated procedure: candidate keys tested for 1:1
  agreement with the session's own start and end stamps.

Add the corrected counts: 29.45 touches per tap session (102,495 / 3,480), not
22.8 (R3-10).

---

## 4. Methodology

### 4.0 Feature set hygiene (new subsection)

Three things must be stated before any ablation is reported, all from `T_C5`
and `T_C7`:

1. **Duplicates.** Six pairs of columns in the released swipe event file are
   byte-identical under different names (`Acceleration`/`Deceleration`,
   `Finger Movement Variability`/`Finger Orientation`, `Length`/`Path Length`,
   `Path Curvature`/`Straightness`, and the two lower-case pairs). The 245
   swipe features therefore do not represent 245 distinct inputs, and any
   per-feature importance ranking on this set is unreliable.
2. **Dead columns.** Eleven swipe and three tap features take a single value
   corpus-wide. `SN Swipe Time of Day Impact` is identically 1.0 for all
   51,895 swipe events — a placeholder, not a measurement.
3. **Near-categorical codes.** The tap `_targetSizeAre_median/min/max` columns
   take ten values corpus-wide, never vary within 97.78 % of participants, and
   uniquely identify six of ninety. Report that they leak, and report the
   negative result that removing them changes little (`T_C6`).

Any ablation must group duplicates before dropping a grade, and the paper
should say so explicitly — this is the kind of error the paper is otherwise
about.

### 4.1 Feature registry
Add a table from `T_A3` giving, for every input, its **formula**, **units**,
**source column** and **evidence grade** (screen_geometry / app_layout /
pixel_scale / behaviour / clock). Reviewer 2 asked for the formulas explicitly.

Reconcile the clock ablation: 5 explicit `tod_*` columns **plus 16** derived from
the platform's own time-of-day covariate = 21 (R2-8b).

### 4.2 Protocols
State that per-participant partition sizes are computed once and shared, and
that an assertion enforces it. Then state the consequence found here: **matching
sizes to the day structure makes session-blocking and day-blocking the same
partition.** Report the day-blocked arm as a supplementary stress test whose
differences reflect several simultaneous changes (R2-2a).

Report the real elapsed gaps from `T_B2`, including the share of participants
whose train→test gap is under one hour (R2-2c).

### 4.3 Which system is evaluated
Add a subsection distinguishing:

- **evaluated**: multiclass identification (S1), calibrated multiclass (S2),
  per-user verifiers (S3), the Figure-1 pipeline (S4);
- **proposed only**: freshness and liveness controls.

Mark the latter on Figure 1 as recommendations, not components (R2-4c, R3-9).

### 4.4 Verification
Define the two quantities separately and keep them separate everywhere:

- FAR/FRR at a threshold **frozen on validation** — the operating result;
- EER obtained by **sweeping test scores** — a retrospective statistic.

Document score direction, tie handling (`>= tau`), and the fallback for users
with too few validation observations (R2-5b).

**Delete the resolution-floor rule.** Replace with Clopper–Pearson intervals for
rates and a participant-clustered bootstrap for user-averaged quantities
(R2-5c).

Reviewer 2 also asked whether the EER is sensitive to the estimation method.
`T_E7` answers it directly: four estimators (nearest ROC vertex, linear
interpolation, dense threshold sweep, ROC convex hull) agree to within **0.004–
0.190 pp** across all four modality × protocol cells. State that the estimator
choice is not a material source of uncertainty here, and that the uncertainty
that *does* matter is between-participant — which is why the reported interval
is a participant-clustered bootstrap.

### 4.5 Statistics
State the resampling unit explicitly: **participants**, not configurations
(R2-6a). State that sample-level McNemar is not used as the primary test because
it treats repeated sessions from one person as independent (R2-6b). Report
all-pairs equivalence (R2-6c).

### 4.6 Threat model
Replace the attack descriptions with the capability triples from `T_G1`. Remove
the shoulder-surfing framing entirely — visual observation yields neither
feature vectors nor an injection capability (R1-3b).

---

## 5. Results

New or replaced tables:

| New table | Source | Replaces |
|---|---|---|
| Defect origin forensics | `T_F1`, `T_F2` | the current defect narrative |
| Split identity + penalty decomposition | `T_B4`, `T_B6` | the day-blocked penalty table |
| Proxy ablations with participant CIs | `T_C2`, `T_C3` | the device-attribution table |
| Duplicate-signal audit and duplicate-aware re-ablation | `T_C7`, `T_C8` | the behaviour-only ablation row |
| Per-column leakage audit (dead columns, categorical codes) | `T_C5`, `T_C6` | — (new) |
| Same-device takeover | `T_C4` | — (new) |
| System comparison S1–S4 | `T_D1`, `T_D2` | implicit pipeline claims |
| Combined device-cue removal × day-blocking, with interaction | `T_D3` | the composed claim R3-9 objected to |
| EER estimator sensitivity | `T_E7` | the resolution-floor heuristic |
| Attack capability + feasibility | `T_G1`, `T_G3` | the attack table |
| Fusion paired gain | `T_H2` | the fusion benefit claim |
| Prior baseline under 3 protocols | `T_I1` | — (new) |

Every performance table must carry a **configuration identifier** so a reader
never has to infer why the same model name appears with two numbers (R2-8a,
R3-2).

---

## 6. Discussion

Rewrite around what survived:

- The protocol effect is real, substantial, and **not a constant** — it roughly
  doubles for swipe when the training partition shrinks. Do not offer it as a
  correction factor for other studies.
- Report the protocol effect **arm by arm, with both the interval and the
  signed-rank test**. For swipe on the full cohort the bootstrap interval
  excludes zero but Wilcoxon gives *p* = 0.075 with 28 of 72 participants exactly
  tied, so that arm is suggestive rather than conclusive. The tap arms and the
  day-eligible swipe arm are clear. Quoting only the interval would overstate the
  weakest arm, and a reviewer who recomputes it will notice.
- Device-correlated features carry most of the discriminability, but **causal
  attribution is not identifiable** here. The practical consequence is the
  same-device takeover, which is where the discussion should land.
- The spoofing result is a statement about **feature-space injection**, requiring
  a breach of the pipeline interior. It says nothing about touchscreen spoofing.
- Model choice matters, but the equivalence claim must match the comparisons
  actually performed.

Add the two methodological points that generalise beyond this corpus.

First, **an ablation must group exactly-duplicated columns before it drops a
grade**, or it removes the name of a signal and not the signal. In this corpus
that error moved the behaviour-only figure by 27 points. State it plainly as a
correction to our own earlier result — a paper arguing that evaluation design
choices distort reported performance has no standing to bury an instance of
exactly that in its own pipeline.

Second, in a many-identity setting with few sessions per identity, **an underfit
model and a genuine distribution shift produce the same symptom**. During this re-execution a
boosted learner at 200 rounds reached 29 % training accuracy and would have been
reported as a 44-point protocol effect. Recommend reporting training accuracy
alongside test accuracy as standard practice.

---

## 7. Limitations

State plainly, each as a scope statement rather than a hedge:

- no handset metadata → device effects are proxies, never causal estimates;
- no external corpus → cross-dataset generalisability untested;
- no raw-event access → physical spoofing untested;
- same-device takeover is a simulation under a stated independence assumption;
- short gamified sessions do not establish continuous-operation performance
  (R2-9c);
- the ten-session criterion is an inclusion rule, **not** evidence that ten
  sessions suffice for enrolment (R2-9c).

---

## 8. Figures

| Figure | Action |
|---|---|
| Architecture (Fig. 1) | Mark freshness/liveness as **proposed**, not implemented. Mark which box corresponds to the system that produced each headline number. |
| Protocol diagram | Redraw: show that day-blocking and size-matched session-blocking are the **same** partition. |
| Penalty decomposition | New: cohort / partition-size / ordering components with CIs. Camera-ready file: `figures/F1_penalty_decomposition.png`. |
| Protocol arms | New: size-matched arms for both modalities. `figures/F2_protocol_arms.png`. |
| Same-device takeover | New: FAR under own-device vs victim-device conditions. Panel (b) of `figures/F3_device.png`. |
| Generator feasibility | New: Gaussian vs constraint-respecting FAR alongside constraint-violation rates. `figures/F4_attacks.png`. |
| Device ablation | Relabel axes to "device-correlated proxy", never "hardware contribution". Panel (a) of `figures/F3_device.png`. |
| Fusion gain | New: paired participant-level gains with intervals, showing which exclude zero. `figures/F5_fusion_gain.png`. |

---

## 9. Data availability

Replace with a deposited artefact carrying a persistent identifier and a commit
tag covering the data-processing code, feature registry, split manifests, model
configurations and analysis scripts (R2-9a). The exact commands are in
`README_reproduction.md`. **Do not claim a tag that has not been created.**
