# BahriApp-Dataset
# BahriApp Behavioral Biometrics Dataset

**Eleven multimodal behavioral biometric datasets · 454 participants · Bilingual (English & Amharic) · 165.46 MB**

---

## Overview

This repository contains the complete dataset produced by the **BahriApp** data acquisition platform — an Android application purpose-built to capture behavioral biometric signals during naturalistic, gamified interaction sessions. Data were collected across three higher education institutions in Ethiopia (HiLCoE School of Computer Science, Kombolcha Institute of Technology, and Kotebe University of Education) over an eight-month window spanning January 2025 to August 2025, with an active four-month collection phase.

The repository is the data artifact accompanying two publications:

1. **Platform paper** — *BahriApp: An Android-Based Multimodal Behavioral Biometric Dataset Acquisition Platform* (Computers & Security, under review)
2. **Dataset paper** — *Behavioral Biometric Signatures across Languages and Modalities: A Comprehensive Analysis of Eleven Mobile Datasets from the BahriApp Platform* (Data in Brief, under review)

---

## What makes this dataset unique

| Property | BahriApp | Next best (literature) |
|---|---|---|
| Concurrent modalities | **11** | 7 (BehavePassDB) |
| Participants | **454** | 117 (BB-MAS) |
| Amharic (Ge'ez script) keystrokes | **Yes** | None in any published dataset |
| Bilingual keystroke contexts | **3 × 2 languages** | Single language only |
| Gamified data collection | **13 game configurations** | 5 (BrainRun) |
| Offline sync / developing-region deployment | **Yes** | No |

To the best of the authors' knowledge, this is the **first publicly available behavioral biometric corpus to include native Amharic keystroke dynamics**, enabling cross-linguistic authentication research for a writing system — the Ge'ez syllabic script — spoken by more than 60 million people but absent from all prior biometric benchmarks.

---

## Dataset structure

The repository contains **12 data files** across **11 behavioral modalities** (the English handwriting dataset is provided in both raw SVG and converted feature-matrix form).

```
bahriapp-dataset/
│
├── accelerometer.csv
├── gyroscope.csv
│
├── keystroke_amharic.csv
├── keystroke_english.csv
├── keystroke_freetext_amharic.csv
├── keystroke_freetext_english.csv
├── keystroke_password.csv
│
├── swipe.csv
├── tap.csv
│
├── handwriting_amharic.csv
├── handwriting_english.csv
└── handwriting_english_converted.csv
```

---

## Dataset summaries

### Inertial sensors

| Dataset | Records | Users | Columns | Missing | Size |
|---|---|---|---|---|---|
| Accelerometer | 5,948 | 75 | 17 | 0 | 1.95 MB |
| Gyroscope | 49,623 | 116 | 15 | 0 | 13.06 MB |

**Accelerometer** captures tri-axial linear acceleration during walking, jogging, and stair-climbing. Each record contains session-level aggregates: average, minimum, peak, and standard deviation of acceleration, plus orientation features (pitch, roll, yaw), step duration, step frequency, and jerk.

**Gyroscope** captures tri-axial angular velocity during a gamified ball-balance game across three difficulty levels. Each record contains raw angular velocity (gyroX, gyroY, gyroZ), derived kinematic features (roll, pitch, tilt speed, tilt acceleration, jerk), rotation duration, cumulative rotation, and rotation direction consistency. A significance-based threshold normalization algorithm (movement magnitude > 20 rad/s) filters ambient noise before storage.

---

### Keystroke dynamics

| Dataset | Records | Users | Columns | Missing | Size |
|---|---|---|---|---|---|
| Keystroke — Amharic (fixed-text) | 18,684 | 95 | 25 | 2,755 | 11.36 MB |
| Keystroke — English (fixed-text) | 51,813 | 183 | 25 | 5,554 | 28.67 MB |
| Keystroke FreeText — Amharic | 4,751 | 34 | 25 | 5,469 | 2.60 MB |
| Keystroke FreeText — English | 20,417 | 75 | 25 | 22,279 | 10.93 MB |
| Keystroke Password | 19,290 | 121 | 25 | 22,786 | 9.40 MB |

Each keystroke file records **one row per key event** and contains 25 columns spanning:

- **Temporal primitives**: key press timestamp, key release timestamp, hold time (H), flight time (F), inter-key time (IKT)
- **Derived ratios**: hold-to-flight ratio (HFR), flight-to-hold ratio (FHR)
- **Session aggregates**: typing speed (CPM), average key press duration (AKPD), average key release duration (AKRD), key press variability, key release variability
- **Metadata**: user ID, session ID, language, task type, timestamp

> **Missing values note**: The `flightTime` and `interKeyTime` columns are structurally absent for the first keypress of each session (no preceding key exists). The `Sentence` column is intentionally null in free-text and password datasets to preserve input privacy. These are expected structural nulls, not data quality issues.

**Key finding**: Amharic fixed-text typing is significantly slower than English (43.7 vs. 68.0 CPM; Cohen's *d* = −0.644). The Average Interkey Time reaches 2,883 ms in Amharic versus 1,696 ms in English — a direct consequence of the multi-stage phoneme composition required by the Ge'ez syllabic keyboard (Fidel input method). Cross-context ANOVA confirms that free-text, fixed-text, and password entry occupy statistically non-overlapping behavioral distributions (Typing Speed F = 9,662.73, *p* < 0.001).

---

### Touch gestures

| Dataset | Records | Users | Columns | Missing | Size |
|---|---|---|---|---|---|
| Swipe | 51,895 | 231 | 36 | 0 | 18.64 MB |
| Tap | 111,973 | 252 | 28 | 2 | 47.70 MB |

**Swipe** captures horizontal and vertical swipe interactions from two independent gamified environments (flag classification and botanical image sorting). Each record contains:
- *Basic*: start/end coordinates (x, y), duration, speed, distance
- *Engineered*: path length, path straightness, swipe angle, acceleration, jerk
- *Screen-normalized*: path length, speed, and area coverage normalized to device screen dimensions for cross-device consistency

**Tap** captures rapid target-tapping interactions from an adaptive tapping game. Each record contains:
- *Basic*: tap duration, tap latency, tap speed, initial and final coordinates
- *Engineered*: tap drift (deviation from target center), tap distance
- *Screen-normalized*: coordinates, duration, and speed normalized to device dimensions

---

### Handwriting trajectories

| Dataset | Records | Users | Columns | Missing | Size |
|---|---|---|---|---|---|
| Handwriting — English (raw SVG) | 6,350 | 191 | 9 | 0 | 25.22 MB |
| Handwriting — Amharic (raw SVG) | 862 | 61 | 9 | 0 | 4.57 MB |
| Handwriting — English (converted) | 6,380 | — | 9 | 0 | included |

Handwriting was collected via a finger-tracing game for both English (Latin) and Amharic (Ge'ez) characters.

**Raw SVG files** preserve the complete fingertip trajectory as Scalable Vector Graphics path markup — a lossless vector representation that retains spatial coordinates, stroke ordering, and relative timing without rasterization.

**Converted feature matrices** are derived from the SVG paths via a standardized geometry pipeline (noise filtering → smoothing → uniform resampling → segmentation → normalization) and contain six engineered features per sample:

| Feature | Description |
|---|---|
| `strokeCount` | Number of distinct path components in the SVG |
| `avgCurvature` | Mean turning angle along the stroke path |
| `loopCount` | Number of closed-path primitives |
| `widthToHeightRatio` | Aspect ratio of the character's bounding box |
| `avgSlant` | Dominant orientation estimated via principal axis analysis |
| `symmetryScore` | Bilateral structural balance score |

**Key finding**: Amharic characters are 10.2% more curvilinear (mean curvature 11.04 vs. 10.02) and 9.1% spatially wider (W:H ratio 0.723 vs. 0.663) than English characters. Both scripts achieve symmetry scores above 0.97, and average slant is nearly identical (97.4° vs. 99.6°), indicating that macro-level hand tilt is language-invariant.

---

## Participant demographics

- **Total enrolled**: 454 participants
- **Institutions**: HiLCoE School of Computer Science; Kombolcha Institute of Technology; Kotebe University of Education
- **Protocol**: Bring-your-own-device (personal Android smartphones)
- **Collection window**: January 2025 – August 2025 (active collection: January – May 2025)
- **Interaction sessions**: Unconstrained, real-world environments; no laboratory setting
- **Consent**: Mandatory informed consent obtained from all participants before any sensor stream was activated

Participant modality coverage is heterogeneous by design. The table below shows the number of users who contributed to every possible combination of dataset sizes:

| Datasets required for full overlap | Participants retained |
|---|---|
| 7 | 65 |
| 8 | 45 |
| 9 | 38 |
| 10 | 20 |
| 11 | 14 |
| 12 (full set) | 12 |

The pairwise intersection is largest between Swipe and Tap (224 common participants), providing the richest substrate for touch-modality fusion studies.

---

## Feature engineering

A **578-feature Master Feature Registry** is included, covering all engineered and raw features with full lineage tracking (source modality → raw signal → transformation → final feature name).

| Modality family | Total features | Engineered | Raw |
|---|---|---|---|
| Keystroke dynamics | 495 | 495 | 0 |
| Touch gesture | 58 | 4 | 54 |
| Hardware sensor | 25 | 4 | 21 |
| **Total** | **578** | **503** | **75** |

Session-level aggregation of the 17 raw keystroke temporal features across 6 statistical dimensions (mean, median, std, variance, min/max, regression slope) produces **101 features per session** across **4,721 aggregated keystroke sessions**:

| Subset | Sessions |
|---|---|
| Keystroke — Amharic | 918 |
| Keystroke — English | 1,787 |
| Free-Text — Amharic | 239 |
| Free-Text — English | 612 |
| Password | 1,165 |
| **Total** | **4,721** |

All numeric features are scaled using **RobustScaler** (median + IQR normalization) to resist the effect of transient outliers common in naturalistic mobile sensor streams (device drops, sharp gestures, touchscreen registration errors). Missing values were resolved via a two-stage imputation pipeline: per-user median first, global population median as fallback. All 48 missing values across the 9 scaled datasets were resolved.

---

## Cross-sensor independence

Cross-correlation analysis of accelerometer and gyroscope features confirms **near-complete statistical independence**: absolute Pearson correlation coefficients are bounded within [0.001, 0.056] across all feature pairs. The strongest coupling observed (accelerometer jerk × gyroscope Y-axis angular velocity) reaches only r = 0.048. This empirically justifies treating the two sensor streams as genuinely complementary modalities for fusion rather than assuming independence without evidence.

---

## Temporal coverage

All datasets include Unix epoch timestamps. Diurnal analysis confirms that afternoon hours (12:00–18:00) attracted the largest share of interactions across all modalities (35.8–41.9%), with near-negligible activity overnight (1.3–6.6%), consistent with naturalistic usage patterns in an academic deployment.

---

## Citation

If you use this dataset in your research, please cite both of the following:

**Dataset paper:**
```
Aseres, A. K., Beyene, A. M., Tegegne, L. K., & Daniel, W. D. (2026).
Behavioral Biometric Signatures across Languages and Modalities: A Comprehensive
Analysis of Eleven Mobile Datasets from the BahriApp Platform.
Data in Brief. [under review]
```

**Platform paper:**
```
Aseres, A. K., Beyene, A. M., Tegegne, L. K., & Daniel, W. D. (2026).
BahriApp: An Android-Based Multimodal Behavioral Biometric Dataset Acquisition Platform.
Computers & Security. [under review]
```

---

## License

This dataset is released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. You are free to share and adapt the material for any purpose, including commercial use, provided appropriate credit is given.

---

## Contact

**Animaw Kerie Aseres** (Corresponding author)  
Ph.D. Candidate in Cybersecurity  
Department of Software Engineering  
Addis Ababa Science and Technology University  
Addis Ababa, Ethiopia  
Email: animaw.kerie@kue.edu.et 
