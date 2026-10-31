# COSE-D-26-05892 — revision submission package

To rebuild:

```bash
python scripts/m01_architecture.py figures          # Figs. 1 and 5 (diagrams)
python scripts/m02_figures.py <tables> figures      # Figs. 2-4, 6
python scripts/m03_figures.py <tables> figures      # Figs. 7-11
python scripts/m04_figures.py <tables> figures      # Figs. 12-16
python scripts/build.py    <tables> figures COSE_D_26_05892_revised_manuscript.docx
python scripts/response.py <tables>         COSE_D_26_05892_response_to_reviewers.docx
```

`<tables>` is the `results/tables/` directory of the experimental package.

## Checks run on the delivered documents

- All 16 figures and 33 tables are **cited in running text**, not merely
  present as captions (verified programmatically).
- Every percentage and percentage-point figure in both documents **traces to a
  cell in a result table**; the only exclusions are values quoted from the
  previously submitted version, which by construction do not appear in the
  recomputed tables.
- **No dangling section cross-references**: every `Section n.m` referred to in
  the text exists as a heading.
- All figures are 600 dpi, with a colour-vision-validated palette, direct
  numeric labels on every bar so identity is never carried by colour alone, and
  a hatch on the one ordered comparison so it survives greyscale printing.

## Figure numbering

The two diagram files are named in creation order; the manuscript numbers
figures in order of appearance.

| File | Manuscript | Subject |
|---|---|---|
| `Fig01_deployment_architecture.png` | Fig. 1 | Deployment architecture; evaluated vs proposed-only |
| `Fig03_participant_flow.png` | Fig. 2 | Participant flow |
| `Fig04_temporal_coverage.png` | Fig. 3 | Temporal coverage of the cohort |
| `Fig05_feature_registry.png` | Fig. 4 | Feature provenance registry and hygiene audit |
| `Fig02_audit_framework.png` | Fig. 5 | The audited evaluation framework (Algorithm 1) |
| `Fig06_protocols.png` | Fig. 6 | The three protocols and the split-identity result |
| `Fig07_protocol_arms.png` | Fig. 7 | Size-matched protocol arms |
| `Fig08_penalty_decomposition.png` | Fig. 8 | Decomposition of the day-blocked penalty |
| `Fig09_device.png` | Fig. 9 | Device-proxy ablation and same-device takeover |
| `Fig10_duplicate_aware_ablation.png` | Fig. 10 | Duplicate-aware re-ablation |
| `Fig11_system_comparison.png` | Fig. 11 | Systems S1–S4 |
| `Fig12_eer_estimators.png` | Fig. 12 | EER estimator sensitivity |
| `Fig13_statistics.png` | Fig. 13 | Friedman ranks and critical differences |
| `Fig14_attacks.png` | Fig. 14 | Attacks by capability and generator feasibility |
| `Fig15_fusion_gain.png` | Fig. 15 | Fusion gain with participant-level intervals |
| `Fig16_baseline_crossmodal.png` | Fig. 16 | Prior-method baseline and cross-modality replication |
