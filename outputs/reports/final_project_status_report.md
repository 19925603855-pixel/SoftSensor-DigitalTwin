# Final Project Status Report

## Date/time

- Generated at: `2026-05-29 01:42:42 +08:00`

## Completed steps

- Step 1: Design-space generation.
- Step 2A/2B: COMSOL environment check and batch smoke test.
- Step 2F/2G: Verified-base-model sweep with COMSOL runtime-directory fix and unit-safe parameter updates.
- Step 3G: Processing of unit-fixed verified sweep results.
- Step 4G/4H: Visualization sanity checks and polished GitHub-ready figures.
- Step 5G: Initial surrogate modeling and inverse-design workflow demonstration.
- Step 5H: Surrogate model-quality guardrails and conservative candidate screening.
- Final GitHub Release Polish: README, docs, archive notes, status reports, and repository hygiene review.

## Active data products

- `data/simulation_raw/verified_base_sweep48_results_unitfixed.csv`
- `data/simulation_processed/verified_base_sweep48_processed.csv`
- `data/simulation_processed/verified_base_sweep48_surrogate_ready.csv`

Current dataset summary:

- Processed rows: `48`
- Surrogate-ready rows: `43`
- High-compression excluded rows: `4`
- Invalid-geometry rows: `1`

## Active figures

- `outputs/figures/polished/polished_compression_vs_pressure.png`
- `outputs/figures/polished/polished_capacitance_change_vs_pressure.png`
- `outputs/figures/polished/polished_design_space_summary.png`
- `outputs/figures/polished/polished_sensitivity_heatmap.png`
- `outputs/figures/polished/polished_validity_map.png`
- `outputs/figures/polished/step5g_model_performance_parity.png`
- `outputs/figures/polished/step5g_inverse_design_top_candidates.png`

## Active ML reports

- `outputs/reports/step5g_surrogate_model_metrics.csv`
- `outputs/reports/step5g_surrogate_predictions_preview.csv`
- `outputs/reports/step5g_inverse_design_candidates.csv`
- `outputs/reports/step5g_top_inverse_design_recommendations.csv`
- `outputs/reports/step5g_surrogate_inverse_design_report.md`
- `outputs/reports/step5h_model_quality_assessment.csv`
- `outputs/reports/step5h_conservative_inverse_design_candidates.csv`
- `outputs/reports/step5h_top_conservative_recommendations.csv`
- `outputs/reports/step5h_quality_guardrails_report.md`

## Archived/deprecated items

- `archive/deprecated_generated_model_workflow/` contains the earlier Java-generated COMSOL model workflow. It is retained for traceability only.
- `data/simulation_raw/verified_base_sweep48_results.csv` is an earlier non-unit-fixed diagnostic output and is not an active data product.

## Final GitHub readiness checklist

- [x] README polished.
- [x] Figures embedded.
- [x] Disclaimers included.
- [x] Invalid cases excluded from surrogate training.
- [x] Model-quality guardrails implemented.
- [x] No fake data.
- [x] No overclaiming beyond conservative candidate screening.
- [x] Deprecated workflows archived.
