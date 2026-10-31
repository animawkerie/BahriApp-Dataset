# Experimental Re-execution Report
## COSE-D-26-05892 — *Auditing Temporal Validity, Device Dependence, and Spoofing in Touch-Dynamics-Based Continuous Authentication*

Prepared in response to Reviewers 1, 2 and 3. Every number below was produced
by executed code in this package; nothing is carried over from the submitted
manuscript. Where a concern could not be addressed with the available data, it
is recorded as such rather than worked around.

---

## 0. Summary of what the re-execution changed

Six of the manuscript's claims do not survive re-execution. Four new findings
replace them, and all four are consequences of taking the reviewers' objections
seriously rather than concessions to them.

| Claim in the submitted manuscript | Status after re-execution |
|---|---|
| Both defects are defects in the released files | **Partly wrong.** Defect 1 is in the release; Defect 2 is an error in the analysis code only. |
| Day-blocking isolates an effect of elapsed time | **Withdrawn.** Under matched partition sizes, day-blocking *is* session-blocking (Jaccard = 1.0000). |
| Roughly a third of the swipe result is attributable to handset geometry | **Withdrawn.** No handset metadata exists in the corpus; causal attribution is not identifiable. |
| Swipe behaviour alone still reaches 73.39 % | **Corrected downward to 46.34 %.** The ablation left exact duplicates of the removed inputs in the feature set (§3.3). |
| Gaussian feature forgery gives a conservative bound on spoofing (FAR ≈ 97%) | **Withdrawn.** A *more feasible* generator achieves far **lower** FAR. |
| Replay is accepted ~100% of the time | **Restated.** That arm replayed rows the model was fitted on. |

New findings:

1. **The "day-blocked penalty" was a partition-size effect, not a temporal one.**
2. **The released swipe data contains six pairs of byte-identical columns under
   different names**, which made the device ablation leaky: behaviour-only drops
   27 points once the duplicates are removed.
3. **Same-device takeover is the dominant practical risk**, and it is large for tap.
4. **The headline spoofing number was an artefact of infeasible synthetic vectors.**

Three audits returned **negative** results and are reported as such: the
per-participant leaky codes in the tap feature set do not explain the tap device
dependence (§3.4); the protocol effect does not reproduce on keystroke dynamics
from the same participants (§8.1); and the EER is insensitive to the choice of
estimator (§5.1).

---

## 1. Data provenance and the two defects  [R1-1, R3-8]

Reviewer 1 objected that the two defects have different origins and that
describing both as defects in the released files is misleading. This was tested
at byte level by comparing the **published GitHub release** against the copy
that was fed to the submitted pipeline.

| | Swipe | Tap |
|---|---|---|
| Release vs analysed copy, identical bytes | **yes** | no (line endings only) |
| After newline normalisation | identical | **identical** |
| `sessionId` as stored in the **release** | `1735725463675` | `1.73573E+12` |
| Rows in scientific notation, in the release | 0 % | **100 %** |
| Distinct `sessionId` values in the release | 3,488 | **537** |
| True sessions recoverable via `(id, startTime)` | 3,488 | **4,150** |

**Defect 1 is in the published release.** `Tap Data.csv` stores the session
identifier in `%.6g` scientific notation for every row, collapsing 4,150 true
sessions onto 537 labels. This is not an import artefact: the released file
itself carries the degraded values, and the analysed copy differs from it only
by CRLF line endings.

**Defect 2 is not in any file.** Both copies store `startTime` as a full-precision
ISO-8601 string. A CSV has no dtype, so there is no "unit" in the file to be
wrong. The error was `pd.to_datetime(s).astype('int64') / 1e9`, which is correct
only when the parsed dtype is `datetime64[ns]`; under a microsecond parse it
yields epochs 10³ too small. **This is an implementation error in the analysis
code.** The reviewer is correct and the manuscript wording must change.

A further observation sharpens the first point: `Keystroke Data English.csv` in
the same release stores `sessionId` at full precision (`1735751952183`). The
defect is specific to one file, which is consistent with a per-file export step
rather than a platform-wide fault.

**Repair.** The session key is now *validated, not assumed*: each candidate is
tested for 1:1 agreement with the session's own `startTime` and `endTime`, and
the first candidate that passes is used. For tap this selects `(id, startTime)`.
Timestamps are converted by explicit epoch difference with a plausible-range
assertion that fails loudly if the unit error ever returns.

---

## 2. Controlled temporal evaluation  [R3-1, R2-2]

Reviewer 3: *"one swipe test uses 72 individuals, while the test across
different days uses 66. This makes it difficult to say that time alone caused
the drop in accuracy."* Reviewer 2 asked the same question more precisely.

### 2.1 Day-blocking is not a distinct protocol

The day-blocked arm is the constrained one: its per-participant partition sizes
are dictated by the participant's calendar-day structure. It was therefore built
first, each participant's `(n_train, n_val, n_test)` was read off, and the other
protocols were forced to reproduce exactly those counts on exactly those
participants.

Under that matching, the session-blocked and day-blocked partitions are **the
same partition**:

| Modality | Partition | Jaccard overlap | Identical |
|---|---|---|---|
| Swipe | train / val / test | 1.0000 / 1.0000 / 1.0000 | yes |
| Tap | train / val / test | 1.0000 / 1.0000 / 1.0000 | yes |

This is an identity, not a coincidence: sorting a participant's sessions by time
and taking the last *n* of them yields exactly the last day's sessions when *n*
was derived from that day's count. **Day-blocking is session-blocking with sizes
dictated by the day structure.**

### 2.2 Decomposing the penalty

The manuscript's day-blocked penalty was therefore caused by what changed
*alongside* the blocking rule. Decomposed, with every comparison paired on the
same participants and bootstrapped over participants:

| Component | Swipe | Tap |
|---|---|---|
| Cohort shrink (identities dropped) | +0.45 pp [−2.71, +3.65] | −4.40 pp [−8.94, −0.46] |
| **Partition-size change** | **+13.06 pp [+4.94, +21.82]** | **+9.57 pp [+1.91, +17.32]** |
| Day ordering | **+0.00 pp** (exact) | **+0.00 pp** (exact) |
| Total | +13.51 pp [+4.89, +22.51] | +5.17 pp [−2.91, +13.70] |

The ordering contributes exactly nothing. The penalty is a training-set-size
effect: the day-derived split trains on 1,688 swipe sessions against 2,109 for
the fraction-based split.

**The claim that day-blocking isolates an effect of elapsed time is withdrawn.**

### 2.3 The protocol effect that does survive

Random versus session-blocked, same participants, per-participant sizes matched
by construction, random arm averaged over five seeds:

| Arm | Swipe | Tap |
|---|---|---|
| Full cohort, random − session | **+9.96 pp [+4.06, +16.82]**, n = 72 | **+14.48 pp [+8.33, +20.15]**, n = 90 |
| Day-eligible cohort, random − session | +18.63 pp [+10.50, +27.30], n = 66 | +14.42 pp [+5.69, +23.30], n = 78 |

A real protocol effect exists and is substantial. It is also *not a constant*:
it roughly doubles for swipe when the training partition shrinks, so it should
never be quoted as a correction factor for other studies.

**One arm is weaker than the interval alone suggests, and must be reported that
way.** For swipe on the full cohort the participant bootstrap excludes zero, but
the paired Wilcoxon signed-rank test over the same 72 participants gives
*p* = 0.075, with 26 participants better under the random protocol, 18 worse and
**28 exactly tied**. The two procedures disagree because they weight the evidence
differently: the bootstrap works on the mean paired difference, which a minority
of participants with large positive differences can carry, while the signed-rank
test discards ties and ranks the rest. The other three arms do not have this
problem (swipe day-eligible *p* = 0.001, *d*<sub>z</sub> = 0.53; tap full cohort
*p* = 1.3 × 10⁻⁵, *d*<sub>z</sub> = 0.50; tap day-eligible *p* = 0.005).

The defensible statement is therefore: the protocol effect is **clearly
established for tap and for the day-eligible swipe cohort**, and **suggestive but
not conclusive for swipe on the full cohort**, where the effect is driven by a
subset of participants rather than a shift across the cohort. Both the interval
and the signed-rank result belong in the manuscript; quoting only the interval
would overstate the swipe full-cohort arm.

### 2.4 Elapsed gaps, and what day-blocking is actually for  [R2-2c]

Reviewer 2 asked whether a calendar-day boundary ensures a meaningful interval.
It does, and the comparison with the conventional split is the informative part:

| Swipe arm | per-user sizes | median train→test gap | median val→test gap | users with gap < 1 h |
|---|---|---|---|---|
| B1 session-blocked | fraction-based (2109/451/451) | 5.12 d | **0.00 d** | **25.0 %** |
| B2 session-blocked | day-derived (1688/716/424) | 13.62 d | 4.65 d | **0.0 %** |
| B3 day-blocked | day-derived (identical to B2) | 13.62 d | 4.65 d | 0.0 % |

This resolves the apparent paradox in §2.1. Day-blocking is not a different
*ordering* rule — under matched sizes it is literally the same partition as
session-blocking. Its value is that the day structure dictates a different
**partition geometry**, one that guarantees separation: a conventional
fraction-based split leaves a quarter of participants with their last training
session and first test session inside the same hour, and a median
validation-to-test gap of zero.

So the correct statement is narrower than the submitted manuscript's and more
useful than simply withdrawing the claim:

- **day-blocking does buy genuine temporal separation**, which fraction-based
  session-blocking does not reliably provide;
- **its accuracy penalty is caused by the smaller training partition**, not by
  the elapsed time it creates (§2.2: ordering contributes exactly +0.00 pp).

Both halves must appear in the revision. Reporting only the first overstates the
protocol's effect; reporting only the second understates its methodological
value.

---

## 3. Device dependence  [R2-3, R3-4]

### 3.1 Causal attribution is not identifiable

Every CSV in the published release was surveyed for handset metadata
(manufacturer, model, OS, resolution, density, sampling rate). **None exists in
any of the twelve files.** The two columns whose names superficially matched are
features, not metadata.

Consequently, no causal hardware share is computed anywhere in this package, and
the manuscript's "roughly a third attributable to handset geometry" is
withdrawn. What is reported instead is the behaviour of **device-correlated
proxies**, with the ambiguity stated: a participant-constant value is equally
consistent with a handset constant, a fixed application-layout constant, and an
invariant personal habit, and these are not separable without device metadata.

### 3.2 Proxy ablations (session-blocked protocol, participant-level CIs)

These are the arms **as the grades were assigned**. §3.3 shows that for swipe
the A4 row is wrong for a reason that has nothing to do with the grading scheme
and everything to do with duplicated columns; the corrected figure is 46.34 %.
Both are given, in that order, because the submitted results were computed with
the grading below.

| Arm | Inputs | Swipe acc. | Tap acc. |
|---|---|---|---|
| A0 full | 245 / 165 | 86.47 % | 63.43 % |
| A2 no screen geometry | 197 / 85 | 76.72 % | 51.81 % |
| A3 no geometry, no layout | 197 / 77 | 76.72 % | 38.86 % |
| A4 behaviour only | 88 / 24 | **73.39 %** | **30.29 %** |
| P1 **geometry only** | 48 / 88 | **85.81 %** | 53.71 % |

On swipe, a classifier that sees only screen geometry reaches 85.81 % against
86.47 % for the full set. That is a device-correlated proxy carrying nearly all
of the discriminability — but it is *not* a measurement of hardware
contribution, for the reason in §3.1.

### 3.3 The ablation did not remove what it claimed to remove

Before any of §3.2 can be read, one thing has to be checked: an ablation only
removes a signal if it removes **every column carrying it**. `T_C7` tests that
by looking for columns that are exactly equal to one another.

**Six pairs of columns in the released swipe event file are byte-identical
under different names:**

| | |
|---|---|
| `SN Swipe Acceleration` | `SN Swipe Deceleration` |
| `SN Swipe Finger Movement Variability` | `SN Swipe Finger Orientation` |
| `SN Swipe Length` | `SN Swipe Path Length` |
| `SN Swipe Path Curvature` | `SN Swipe Straightness` |
| `acceleration` | `deceleration` |
| `angle` | `fingerOrientation` |

The tap file contains no such pairs. After aggregation these become 49 duplicate
groups among the 245 swipe features, and **7 of those groups contain members
carrying different device grades** — most importantly
`SN Swipe Finger Movement Variability_*` (graded *pixel scale*) and
`SN Swipe Finger Orientation_*` (graded *behaviour*), which are the same numbers.

The consequence is direct. Dropping the pixel-scale member left an exact copy
behind under a behaviour grade, so the "behaviour only" arm never removed the
pixel-scale signal at all. Re-running the same arms with duplicate groups
treated as single inputs (`T_C8`):

| Arm | As graded | Duplicate-aware | Paired difference |
|---|---|---|---|
| A0 full | 86.47 % (245) | 86.47 % (245) | +0.00 pp |
| A2 no geometry | 76.72 % (197) | 77.83 % (191) | +2.71 pp [−0.33, +6.15], *p* = 0.23 |
| A3 no geometry, no layout | 76.72 % (197) | 77.83 % (191) | +2.71 pp [−0.33, +6.15], *p* = 0.23 |
| **A4 behaviour only** | **73.39 % (88)** | **46.34 % (76)** | **−27.08 pp [−34.23, −20.47]**, *p* = 8.1 × 10⁻⁹ |

Pooled differences are +1.11 pp and −27.05 pp; the paired column above is the
participant-level quantity, which is the one that carries an interval.

Tap is unaffected on every arm, because it has no cross-grade duplicates.

**This is a correction to the manuscript's own ablation, and it cuts against
us.** Swipe behaviour stripped of device-correlated inputs reaches 46.34 %, not
73.39 %. Twelve columns were doing the work, and they were identical copies of
inputs the ablation had already declared removed. Unlike the marginal results
elsewhere in this package, both the interval and the signed-rank test agree
here, and they agree decisively.

Two further consequences:

- Any per-feature importance analysis on the swipe set is unreliable, because a
  duplicated signal has its importance split across its copies.
- The submitted feature count of 245 overstates the number of distinct inputs.

### 3.4 Dead columns and near-categorical codes

`T_C5` audits each column individually. Two things turn up.

**Dead columns.** Eleven swipe features and three tap features take a single
value across the entire corpus and carry no information at all. All seven
statistics of `SN Swipe Time of Day Impact` are dead because the underlying
released column is **identically 1.0 for all 51,895 swipe events** — a
placeholder, not a measurement. The three dead tap features are
`_targetSizeAre_std`, `_targetSizeAre_iqr` and `_targetSizeAre_skew`, all
identically zero. This matters for the clock reconciliation in §9: part of what
the manuscript removed as "clock features" was informationless to begin with.

**Near-categorical codes.** `_targetSizeAre_median`, `_min` and `_max` take only
**ten distinct values** across the whole tap corpus, never change within a
participant for 97.78 % of participants, and three of those ten values are held
by exactly one participant each — so for six participants these columns are a
literal name tag. `TapSpeed_median`, `_min` and `_iqr` behave similarly with 2–5
levels.

**But they are not the mechanism, and this is a negative result worth keeping.**
The obvious hypothesis — that these leaky codes explain the tap device
dependence — is refuted by fitting on them alone:

| | Full set | The leaky columns alone | Full set without them |
|---|---|---|---|
| Swipe (17 columns) | 86.47 % | **3.33 %** | 88.25 % |
| Tap (9 columns) | 63.43 % | **17.33 %** | 60.57 % |

A per-participant code that identifies six of ninety people is a real defect in
the feature set and should be removed, but it is not carrying the result. The
device dependence reported in §3.2 and §3.5 survives their removal. We report
the audit because a reviewer will ask, and the honest answer is "these columns
leak, and removing them changes little".

### 3.5 Same-device takeover  [R2-3c, R3-4]

Both reviewers named the scenario the manuscript had not tested: an impostor
operating the genuine user's own handset, who therefore inherits the victim's
screen geometry. Simulated by substituting the victim's device-correlated
columns into impostor sessions and re-scoring at the validation-frozen
threshold:

| Modality | Protocol | FAR, impostor on own device | FAR, impostor on **victim's** device | Increase |
|---|---|---|---|---|
| Swipe | session | 0.44 % | 2.73 % | **+2.30 pp [+1.20, +3.63]** |
| Swipe | random | 0.47 % | 3.49 % | +3.02 pp [+1.05, +5.90] |
| Tap | session | 2.54 % | **19.72 %** | **+17.18 pp [+12.84, +22.16]** |
| Tap | random | 1.97 % | 23.81 % | +21.85 pp [+17.34, +26.59] |

For tap, where 88 of 165 inputs are geometry or layout, an impostor holding the
victim's phone is accepted roughly **eight times more often**. This is the
operationally important consequence of device-correlated features, and it had
not been measured.

**Stated limitation.** The simulation assumes the two column groups recombine
independently. A real person holding an unfamiliar handset also changes their
behaviour, so this bounds the risk created by device-correlated cues; it is not
a field measurement.

**Scope of the substitution.** Only the screen-geometry and app-layout columns
are transferred from victim to impostor. Pixel-scale columns stay with the
impostor, so for swipe — where §3.3 shows pixel-scale cues are substantial and
were duplicated into the behaviour set — the +2.30 pp figure is a **lower**
bound on the takeover risk, not a central estimate. The duplicated columns
themselves do not bias it: the one duplicate group that touches a transferred
grade consists entirely of the dead constant columns identified in §3.4, so
substituting them is a no-op.

---

## 4. Which system was evaluated  [R2-4, R3-9]

Both architectures were built. The submitted performance tables correspond to
the **multiclass identification** system (S1), not to the per-user verification
pipeline the architecture figure describes (S4):

| System | Architecture | Features | Calibrated | Swipe (session) | Tap (session) |
|---|---|---|---|---|---|
| S1 | one multiclass model | full | no | **86.47 %** | **63.43 %** |
| S2 | one multiclass model | full | yes | 86.25 % | 64.57 % |
| S3 | one verifier per user | full | no | 86.92 % | 62.29 % |
| **S4** | **one verifier per user** | **device-cue removed** | **yes** | **81.60 %** | **39.62 %** |

The gap matters: the pipeline drawn in the architecture figure scores **4.9
points lower on swipe and 23.8 points lower on tap** than the figure the
manuscript headlines. Presenting S1's number as the performance of the S4
pipeline is not supportable, and every headline figure is now linked to its
configuration in `T_D2_config_registry.csv`.

Freshness and liveness controls are **not implemented and not evaluated**. They
are architectural recommendations and the figure must mark them as such.

### 4.1 Composing two separately-tested changes  [R3-9]

Reviewer 3 objected that a claim was made by composing two changes that had only
ever been tested separately. The combination is now run as its own arm, on the
day-eligible cohort with per-participant partition sizes held fixed across all
four cells:

| Arm | Swipe (pooled / participant mean) | Tap (pooled / participant mean) |
|---|---|---|
| session-blocked, full features | 52.12 % / 64.71 % | 42.40 % / 46.76 % |
| session-blocked, device-cue removed | 46.23 % / 56.73 % | 20.10 % / 34.38 % |
| day-blocked, full features | 52.12 % / 64.71 % | 42.40 % / 46.76 % |
| day-blocked, device-cue removed | 46.23 % / 56.73 % | 20.10 % / 34.38 % |

Paired on participants, which is the unit of analysis throughout:

| Effect | Swipe | Tap |
|---|---|---|
| Device-cue removal alone | −7.98 pp | −12.38 pp |
| Day-blocking alone | **+0.00 pp (exact)** | **+0.00 pp (exact)** |
| Sum of the parts | −7.98 pp | −12.38 pp |
| **Measured jointly** | **−7.98 pp [−13.03, −3.38]** | **−12.38 pp [−20.36, −4.53]** |
| Interaction | +0.00 pp | +0.00 pp |

Composition is therefore additive *here*, so the manuscript's arithmetic happens
to land in the right place — but only because the day-blocking term is exactly
zero once sizes are matched (§2.1), not because composing untested combinations
is sound. The arm is reported so the claim no longer rests on an assumption.

Two accuracy conventions are carried in `T_D3_combined_effect.csv` because they
differ materially for tap: `rank1_accuracy` pools over test sessions, while
`rank1_accuracy_user_mean` averages participants without weighting. The paired
effects above use the participant convention; quoting a pooled total against a
participant-level difference would not reconcile.

---

## 5. Verification metrics  [R2-5, R3-3]

Three changes.

1. **Frozen-threshold operating point and swept EER are now distinct columns.**
   `far_at_frozen_tau_pct` / `frr_at_frozen_tau_pct` are produced by a threshold
   chosen on validation and frozen before test scores are examined.
   `eer_pooled_swept_pct` sweeps the test scores and is labelled a retrospective
   statistic, not an operating result.
2. **Threshold policy is documented**: score direction (higher = more genuine),
   tie handling (accept on `>= tau`), and a fallback to the global threshold for
   users with fewer than two genuine or impostor validation scores, with the
   number of such users reported.
3. **The "resolution floor" heuristic is withdrawn.** The quantity
   100/min(n_gen, n_imp) describes an empirical rate increment and does not bound
   an interpolated EER. It is replaced by Clopper–Pearson intervals for rates at
   a fixed threshold and a participant-clustered bootstrap for user-averaged
   quantities.

### 5.1 Is the EER sensitive to how it is estimated?  [R2-5]

Reviewer 2 asked for sensitivity to alternative estimation methods. Four
estimators were run on identical score sets:

| Cell | Nearest ROC vertex | Linear interpolation | Dense sweep | ROC convex hull | Spread |
|---|---|---|---|---|---|
| Swipe, random | 1.096 % | 1.109 % | 1.096 % | 0.919 % | **0.190 pp** |
| Swipe, session | 1.413 % | 1.484 % | 1.413 % | 1.442 % | **0.071 pp** |
| Tap, random | 3.818 % | 3.782 % | 3.818 % | 3.675 % | **0.143 pp** |
| Tap, session | 6.886 % | 6.890 % | 6.886 % | 6.889 % | **0.004 pp** |

The estimator choice moves the number by at most 0.19 pp and is therefore not a
material source of uncertainty. Two further points follow from the same table:

- The empirical **rate increment** (0.19–0.22 pp genuine, 0.002–0.003 pp
  impostor) is a discreteness property of the comparison design, not a bound.
  Interpolated estimates fall below it, as they must.
- The uncertainty that does matter is **between participants**: per-user EERs
  carry participant-clustered intervals an order of magnitude wider than the
  estimator spread (e.g. tap session 3.87 % [2.46, 5.41]).

Full output in `T_E7_eer_estimator_sensitivity.csv`.

---

## 6. Statistical dependence  [R2-6, R3-6]

Participants are the resampling unit throughout. Specifically:

- The protocol-penalty intervals resample **participants**, not configurations.
  Each is a participant-level bootstrap of a paired per-participant difference.
- Pairwise model comparisons use paired per-participant accuracies with
  Holm correction (`T_E3_ranks.csv`, `T_E4_pairwise_paired.csv`). Sample-level McNemar is **not** used as the primary test
  because it treats repeated sessions from one person as independent
  observations.
- Friedman tests are blocked on participant, with ties taking average ranks,
  Kendall's *W* as the effect size and the Nemenyi critical difference reported.
- Equivalence is tested over **all model pairs**, not only against the
  top-ranked model, so that any claim of the form "no pair of models differs"
  quotes the all-pairs count.

---

## 7. Adversarial evaluation  [R1-3, R2-7, R3-5]

### 7.1 Capability triples

Every attack now states (knowledge, access, injection point). The
shoulder-surfing framing is withdrawn: visual observation yields neither
extracted feature vectors nor an injection capability.

### 7.2 The headline spoofing number was an artefact

False acceptance at the validation-frozen threshold, session-blocked protocol:

| Attack | Swipe FAR | Tap FAR |
|---|---|---|
| A zero-effort | 0.44 % | 2.54 % |
| B nearest-centroid impostor | 4.35 % | 13.01 % |
| **C1 Gaussian feature injection** | **86.88 %** | **91.00 %** |
| **C2 constraint-respecting injection** | **17.78 %** | **43.50 %** |
| D2 replay, held-out genuine sessions | 99.72 % | 98.48 % |
| D1 replay, training sessions | 100.00 % | 100.00 % |

Full table with intervals and attempt counts in `T_G2_attack_results.csv`,
and the feasibility audit of the generated vectors:

| Generator | Constraints checked | Samples violating ≥ 1 | Mean violations per sample |
|---|---|---|---|
| C1 Gaussian (swipe) | 210 | **100.0 %** | 28.0 |
| C2 constraint-respecting (swipe) | 210 | 4.4 % | 0.12 |
| C1 Gaussian (tap) | 140 | **100.0 %** | 13.6 |
| C2 constraint-respecting (tap) | 140 | 0.6 % | 0.01 |

The constraint-respecting generator has **identical attacker access** to C1 but
produces internally consistent vectors — min ≤ median ≤ max, non-negative
dispersion. It achieves far *lower* false acceptance.

The Gaussian generator's advantage comes from producing vectors that **cannot
correspond to any real touch session**. Its violation counts are in
`T_G3_generator_feasibility.csv`. The manuscript's claim that the simple
generator yields a conservative bound is therefore not merely unsupported — the
evidence points the other way, and it is withdrawn.

### 7.3 Replay

Reviewer 2 observed that the replay attempt counts equalled the training-session
totals. Confirmed: that arm replayed rows the model had been fitted on, so its
near-certain acceptance was true by construction. A separate arm replaying
genuine sessions **excluded from fitting** is now reported as the meaningful
figure.

### 7.4 Not addressable

Physical touchscreen spoofing requires raw event injection at the digitiser. The
corpus contains only derived per-event features and no injection interface
exists here. Recorded as **not experimentally addressable**, not approximated.

---

## 8. Prior method and generalisability  [R1-2]

A Touchalytics-style baseline (Frank et al., 2013) was reimplemented on the
descriptor subset BahriApp publishes and evaluated under all three protocols
with kNN(k=1), kNN(k=5) and an RBF-SVM. Deviations from the published method —
absent percentile-pair descriptors, absent pressure/area channels, session-level
rather than stroke-level aggregation — are listed in
`T_I2_baseline_deviations.csv`, and the column-by-column mapping from the
original's descriptors onto what BahriApp publishes is in
`T_I3_baseline_feature_map.csv`.

Results (rank-1 accuracy, swipe):

| Method | Random | Session-blocked | Day-blocked |
|---|---|---|---|
| Touchalytics kNN (k=1) | 48.34 % | 41.69 % | 19.10 % |
| Touchalytics kNN (k=5) | 49.67 % | 40.58 % | 16.98 % |
| Touchalytics RBF-SVM | 23.95 % | 13.75 % | 9.91 % |
| This work's learner, same inputs | 70.95 % | 55.88 % | 30.19 % |

The protocol ordering reproduces under the prior method, which is the useful
part: the effect is a property of the evaluation design, not of our classifier.

### 8.1 A negative cross-modality result worth reporting

**Cross-dataset evaluation was not performed.** No suitable external public
corpus is available in this environment, and none was downloaded or synthesised.
Instead the protocol comparison was repeated on **keystroke dynamics from the
same participants in the same release** — 48 participants, 1,403 sessions,
36,402 keystrokes.

The protocol effect does **not** reproduce:

| Comparison | Swipe (for reference) | Keystroke |
|---|---|---|
| random − session-blocked | **+9.96 pp [+4.06, +16.82]** | **−1.46 pp [−8.92, +6.69]** |
| random − day-blocked | — | −2.72 pp [−13.98, +8.97] |

On keystroke the point estimate is slightly *negative* and the interval largely
excludes an effect of the size seen on swipe. The most plausible explanation is
structural: the touch tasks are short gamified rounds (≈11 s swipe, 10 s tap)
played repeatedly within a sitting, so temporally adjacent touch sessions are
unusually similar, whereas keystroke sessions are longer and more dispersed.

This bounds the claim considerably. The protocol effect is **demonstrated for
these touch sub-modalities on this corpus**; it is not a general property of
behavioural biometrics, and the manuscript must not generalise it. Full output
in `T_I4_cross_modality.csv`; the cross-dataset question remains open and is
recorded in `T_I5_not_addressable.csv`.

---

## 9. Numerical reconciliation  [R2-8, R3-2, R3-10]

| Discrepancy | Resolution |
|---|---|
| LightGBM swipe 85.37 % vs 84.70 % | Tuned sweep vs fixed-configuration arm. Mechanism reproduced in `T_E6_tuned_vs_fixed.csv`. Every table now carries a configuration identifier. |
| LightGBM tap 60.00 % vs 61.14 % | Same mechanism. |
| 5 clock features described, 21 removed | 5 explicit `tod_*` columns **+ 16** derived from the platform's own time-of-day covariate (2 base signals × 8 statistics) = 21. The manuscript described only the first group. |
| Touches per tap session | Recomputed from the data: 102,495 events / 3,480 sessions = **29.45** per session (median 23). The submitted figure averaged a per-participant mean rather than dividing totals. |
| Replay counts equal training totals | Confirmed; see §7.3. |

---

## 10. A methodological finding worth reporting

During re-execution, a gradient-boosted multiclass learner at **200 rounds**
reached only **29 % training accuracy** on 66 identities and would have been
reported as a 44-point "protocol effect" had its fit not been checked.

The precise diagnosis matters. The same learner at **600 rounds** reaches 100 %
training accuracy and 93.35 % test accuracy on the swipe random arm —
statistically indistinguishable from the randomised tree ensembles, which reach
100 % training accuracy in about 1.5 seconds. So this is **not** a claim that
boosting is unsuited to the problem. It is a claim about capacity: with *K*
identities, a one-vs-all boosted model must grow roughly *K* × `n_estimators`
trees, so a round count that is ample for a binary task can be far short of
convergence at 66–90 classes. The failure is silent, because an underfit model
and a genuine distribution shift both present as low test accuracy.

A second, independent lesson came out of the same re-execution, and it is the
one we would most want other groups to adopt: **an ablation is only as good as
the duplicate check that precedes it** (§3.3). Six pairs of identically-valued
columns under different names were enough to make a feature-group ablation
report 73.39 % where the honest figure is 46.34 %. The failure is silent in
exactly the same way the underfitting one is: the arm runs, produces a
plausible number, and nothing in the output says the signal never left the
model. The check costs one pass over the columns.

Every arm in this package therefore records its **training accuracy**, and the
final validation cell fails if any reported arm falls below 60 %. In a
many-identity setting with few sessions per identity, a capacity failure and a
genuine distribution shift produce the same symptom, and only the training
accuracy distinguishes them. We recommend this guard be reported as standard in
this literature.

---

## 11. Residual limitations

- **No handset metadata** → device effects are proxies, never causal estimates.
- **No cross-dataset evaluation** → external generalisability untested.
- **No physical attack instrumentation** → raw-event spoofing untested.
- **Same-device takeover is a simulation** under a stated independence assumption.
- **Short gamified sessions** (≈11 s swipe, 10 s tap) do not establish
  continuous-operation performance.
- **The ten-session enrolment criterion is an inclusion rule**, not evidence that
  ten sessions suffice for enrolment.
- **The feature set contains dead and duplicated columns** (§3.3, §3.4). They
  are documented rather than silently dropped, because the submitted results
  were computed with them present; every number in this package is reported on
  the feature set as released, with the duplicate-aware correction given
  alongside rather than substituted in.
