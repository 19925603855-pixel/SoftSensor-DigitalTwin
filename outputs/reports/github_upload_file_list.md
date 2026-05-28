# GitHub Upload File List

## Purpose

This report summarizes the cleaned repository state for GitHub upload. Deprecated/debug artifacts were excluded from upload for repository clarity. No COMSOL rerun, model training, or result generation was performed during this cleanup.

## Files Kept For GitHub

Top-level project files:

- `README.md`
- `requirements.txt`
- `.gitignore`
- `run_step1_generate_design_space.py`
- `run_step2g_unitfixed_sweep48.py`
- `run_step3g_process_verified_sweep48.py`
- `run_step4h_polish_verified_sweep48_figures.py`
- `run_step5g_surrogate_inverse_design.py`
- `run_step5h_surrogate_quality_guardrails.py`

Documentation:

- `docs/project_summary.md`
- `docs/cv_bullets.md`
- `comsol/README.md`
- `comsol/model_notes.md`
- `comsol/automation_plan.md`
- `comsol/base_model_placeholder.txt`

Source and automation code:

- `src/01_generate_design_space.py`
- `src/03g_process_verified_sweep48_results.py`
- `src/04h_polish_verified_sweep48_figures.py`
- `src/05g_train_surrogate_and_inverse_design.py`
- `src/05h_surrogate_quality_guardrails.py`
- `scripts/comsol_api/`

Design-space and active data products:

- `data/design_space/design_parameters.csv`
- `data/design_space/design_space_summary.csv`
- `data/design_space/verified_sweep_48_designs.csv`
- `data/simulation_raw/verified_base_sweep48_results_unitfixed.csv`
- `data/simulation_processed/verified_base_sweep48_processed.csv`
- `data/simulation_processed/verified_base_sweep48_surrogate_ready.csv`

Polished figures:

- `outputs/figures/polished/polished_compression_vs_pressure.png`
- `outputs/figures/polished/polished_capacitance_change_vs_pressure.png`
- `outputs/figures/polished/polished_design_space_summary.png`
- `outputs/figures/polished/polished_sensitivity_heatmap.png`
- `outputs/figures/polished/polished_validity_map.png`
- `outputs/figures/polished/step5g_model_performance_parity.png`
- `outputs/figures/polished/step5g_inverse_design_top_candidates.png`

Final reports and ML outputs:

- `outputs/reports/final_project_status_report.md`
- `outputs/reports/final_github_polish_report.md`
- `outputs/reports/github_upload_file_list.md`
- `outputs/reports/step5g_surrogate_model_metrics.csv`
- `outputs/reports/step5g_surrogate_predictions_preview.csv`
- `outputs/reports/step5g_inverse_design_candidates.csv`
- `outputs/reports/step5g_top_inverse_design_recommendations.csv`
- `outputs/reports/step5g_surrogate_inverse_design_report.md`
- `outputs/reports/step5h_model_quality_assessment.csv`
- `outputs/reports/step5h_conservative_inverse_design_candidates.csv`
- `outputs/reports/step5h_top_conservative_recommendations.csv`
- `outputs/reports/step5h_quality_guardrails_report.md`

Model artifacts kept because they are reasonably small:

- `outputs/models/compression_ratio_surrogate.joblib`
- `outputs/models/capacitance_change_surrogate.joblib`
- `outputs/models/sensitivity_surrogate.joblib`

## Files And Folders Ignored

The following are ignored by `.gitignore` and should not be uploaded:

- `archive/`
- `outputs/comsol_runtime/`
- `*.mph`
- `*.mph.lock`
- `*.class`
- `*.status`
- `*.recovery`
- `__pycache__/`
- `.pytest_cache/`
- `.DS_Store`

Important local note:

- `comsol/base_model_verified.mph` may remain on the local machine for rerunning COMSOL, but it is ignored by GitHub because COMSOL model files can be large and environment-specific.

## Removed Or Excluded Intermediate Artifacts

The cleanup removed active-folder copies of:

- COMSOL runtime/cache folders.
- Java `.class` files.
- Python `__pycache__` folders.
- COMSOL `.status` and `.recovery` files.
- Debug/generated representative `.mph` files, except the local ignored `comsol/base_model_verified.mph`.
- Intermediate Step 2/3/4 reports not needed for final GitHub presentation.
- Non-polished Step 4G figures.
- Legacy small-sweep/debug launchers and source files not used by the final workflow.
- Deprecated raw files such as `data/simulation_raw/verified_base_sweep48_results.csv`.

## Active Final Workflow Files

The GitHub-facing active workflow is:

1. Generate design space with `run_step1_generate_design_space.py`.
2. Use `run_step2g_unitfixed_sweep48.py` with the local verified COMSOL base model for the unit-safe verified sweep.
3. Process active unit-fixed raw data from `data/simulation_raw/verified_base_sweep48_results_unitfixed.csv`.
4. Use `data/simulation_processed/verified_base_sweep48_processed.csv` and `data/simulation_processed/verified_base_sweep48_surrogate_ready.csv` as active data products.
5. Present polished figures from `outputs/figures/polished/`.
6. Present Step 5G/5H surrogate modeling, guardrails, and conservative candidate screening reports from `outputs/reports/`.

## Repository Clarity Note

Deprecated/debug artifacts were excluded from upload for repository clarity. The repository should present the final portfolio-ready engineering workflow without implying validated optimization or experimentally verified sensor performance.
