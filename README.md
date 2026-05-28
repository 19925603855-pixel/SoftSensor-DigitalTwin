# SoftSensor-DigitalTwin

**COMSOL-to-ML workflow for flexible capacitive pressure sensor design.**

Tags: `COMSOL` `Python` `Finite Element Analysis` `Flexible Sensors` `Surrogate Modeling` `Inverse Design` `Engineering Data Pipeline`

SoftSensor-DigitalTwin demonstrates a complete simulation-to-ML workflow for flexible capacitive pressure sensor design. The project uses a manually verified COMSOL base model for parameter sweeps, processes deformation outputs into capacitance-based response metrics, filters physically invalid high-compression cases, trains initial surrogate models, and applies model-quality guardrails for conservative inverse-design candidate screening.

## Why This Project Matters

This project demonstrates how simulation data can be converted into an engineering ML workflow:

- Verified physical model
- Automated parameter sweep
- Unit-safe parameter handling
- Validity filtering
- Interpretable sensor metrics
- Surrogate modeling
- Conservative inverse-design screening

## Workflow Overview

```text
Verified COMSOL base model
    -> Unit-safe parameter sweep
    -> Python postprocessing
    -> Physical validity filtering
    -> Capacitance/sensitivity estimation
    -> Visualization
    -> Initial surrogate modeling
    -> Model-quality guardrails
    -> Conservative inverse-design screening
```

## Key Results

- Ran a 48-case verified COMSOL-based parameter sweep.
- Retained 43 physically valid cases after excluding high-compression or invalid-geometry cases.
- Converted deformation outputs into estimated capacitance change and sensitivity metrics.
- Generated polished physical sanity-check figures.
- Trained initial surrogate models on valid COMSOL-derived cases.
- Applied model-quality guardrails before inverse-design interpretation.
- Used sensitivity surrogate only for conservative screening because compression/capacitance surrogate quality was insufficient for reliable inverse-design use.

## Figures

![Compression ratio vs pressure](outputs/figures/polished/polished_compression_vs_pressure.png)

Compression ratio increases with applied pressure and is stronger for softer dielectric layers.

![Capacitance change vs pressure](outputs/figures/polished/polished_capacitance_change_vs_pressure.png)

Estimated capacitance change calculated from the simplified relation `C = epsilon A / d` using COMSOL-derived deformation outputs.

![Design space summary](outputs/figures/polished/polished_design_space_summary.png)

Summary of the verified 48-case sweep and physically valid surrogate-ready subset.

![Mean sensitivity heatmap](outputs/figures/polished/polished_sensitivity_heatmap.png)

Mean sensitivity across Young's modulus and pressure levels. Blank cells indicate cases excluded due to high compression or invalid geometry.

![Validity map](outputs/figures/polished/polished_validity_map.png)

Validity map showing which cases were retained for surrogate modeling and which were excluded.

## Surrogate Modeling and Guardrails

The surrogate models are initial workflow demonstrations, not final validated predictors.

- Training data: 43 physically valid COMSOL-derived samples.
- Features: `E_kPa`, `thickness_um`, `pressure_kPa`.
- Targets: `compression_ratio`, `capacitance_change_percent`, `sensitivity_percent_per_kPa`.
- The sensitivity surrogate performed best in held-out testing.
- Compression and capacitance models were not used as trusted inverse-design objectives due to weak held-out performance.
- Every inverse-design candidate requires COMSOL verification before physical interpretation.

## Important Limitations

- This is a portfolio demonstration project.
- The COMSOL model is simplified.
- The capacitance calculation uses a simplified parallel-plate estimate.
- The surrogate dataset is small.
- Poisson ratio and dielectric constant were fixed in the first surrogate-ready dataset.
- Surrogate-generated candidates are not physical validation.
- Inverse-design candidates require follow-up COMSOL simulation.

## Repository Structure

```text
SoftSensor-DigitalTwin/
|-- README.md
|-- requirements.txt
|-- comsol/
|   |-- base_model_verified.mph
|   |-- README.md
|   |-- model_notes.md
|   `-- automation_plan.md
|-- data/
|   |-- design_space/
|   |-- simulation_raw/
|   `-- simulation_processed/
|-- src/
|   |-- 01_generate_design_space.py
|   |-- 03g_process_verified_sweep48_results.py
|   |-- 04h_polish_verified_sweep48_figures.py
|   |-- 05g_train_surrogate_and_inverse_design.py
|   `-- 05h_surrogate_quality_guardrails.py
|-- scripts/
|   `-- comsol_api/
|-- outputs/
|   |-- figures/
|   |-- models/
|   `-- reports/
|-- docs/
`-- archive/
```

## How To Run

```bash
python run_step1_generate_design_space.py
python run_step2g_unitfixed_sweep48.py
python run_step3g_process_verified_sweep48.py
python run_step4h_polish_verified_sweep48_figures.py
python run_step5g_surrogate_inverse_design.py
python run_step5h_surrogate_quality_guardrails.py
```

COMSOL is required for Step 2G. Rerunning that step also requires a local manually verified COMSOL model file at `comsol/base_model_verified.mph`. COMSOL `.mph` files are intentionally ignored for GitHub upload because they can be large and environment-specific. Later processing, visualization, and ML steps use saved outputs.

## Outputs

Important active output files:

- `data/simulation_raw/verified_base_sweep48_results_unitfixed.csv`
- `data/simulation_processed/verified_base_sweep48_processed.csv`
- `data/simulation_processed/verified_base_sweep48_surrogate_ready.csv`
- `outputs/reports/step5g_surrogate_model_metrics.csv`
- `outputs/reports/step5h_model_quality_assessment.csv`
- `outputs/reports/step5h_top_conservative_recommendations.csv`

Earlier diagnostic raw outputs from before unit-preserving Java parameter updates were removed from the GitHub upload surface. The unit-fixed Step 2G result is the active raw sweep output.

## Relationship To Project 1

SmartMat-Analyzer focuses on sensor testing data pipelines. SoftSensor-DigitalTwin focuses on simulation-driven design data, COMSOL automation, surrogate modeling, and conservative candidate screening.

## Disclaimer

This repository is a portfolio demonstration of an engineering workflow. It does not claim experimentally validated sensor performance or final optimized sensor designs. COMSOL-derived results come from a simplified model, and surrogate-generated candidates require follow-up COMSOL verification before physical interpretation.
