# Step 5H: Surrogate Quality Guardrails Report

## Date/time

- Generated at: `2026-05-28 19:16:48 (UTC+0800)`

## Input files

- Training dataset: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\data\simulation_processed\verified_base_sweep48_surrogate_ready.csv`
- Step 5G metrics: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\reports\step5g_surrogate_model_metrics.csv`
- Step 5G inverse candidates: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\reports\step5g_inverse_design_candidates.csv`
- Step 5G top recommendations: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\reports\step5g_top_inverse_design_recommendations.csv`

## Training samples

- Surrogate-ready samples used by Step 5G: `43`

## Model quality assessment

| target | best_model_type | r2 | mae | rmse | quality_label | allowed_for_inverse_design | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| compression_ratio | RandomForestRegressor | -0.01673 | 0.02044 | 0.02755 | unusable_for_inverse_design | False | compression_ratio surrogate performs worse than a baseline mean predictor (R2=-0.017); not reliable for inverse-design decisions. |
| capacitance_change_percent | RandomForestRegressor | -1.773 | 3.577 | 4.991 | unusable_for_inverse_design | False | capacitance_change_percent surrogate performs worse than a baseline mean predictor (R2=-1.773); not reliable for inverse-design decisions. |
| sensitivity_percent_per_kPa | RandomForestRegressor | 0.9145 | 0.07212 | 0.1182 | high_quality | True | sensitivity_percent_per_kPa surrogate has strong held-out performance for a demo dataset (R2=0.915); usable for conservative screening only. |

## Inverse design target permissions

- Allowed for conservative inverse-design ranking: `sensitivity_percent_per_kPa`
- Not reliable enough for design-objective use: `compression_ratio, capacitance_change_percent`

## Conservative inverse design methodology

- Step 5H keeps Step 5G predictions but changes the interpretation and ranking guardrails.
- Ranking prioritizes predicted sensitivity only when the sensitivity surrogate passes quality checks.
- Compression and capacitance predictions are retained as screening context, but are not treated as validated physical values when their models have poor R2.
- Candidates in soft, high-pressure regions are penalized because those regions are close to invalid/high-compression behavior.
- Every recommendation is marked as requiring COMSOL verification.

## Top 10 conservative candidates

| rank | E_kPa | thickness_um | pressure_kPa | poisson_ratio | dielectric_constant | predicted_compression_ratio | predicted_capacitance_change_percent | predicted_sensitivity_percent_per_kPa | conservative_design_score | interpolation_check | candidate_region | uncertainty_warning | requires_comsol_verification | recommendation_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 50 | 300 | 1 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.8314 | True | matches_training_case | compression/capacitance estimates are not trusted as exact | True | surrogate-screened candidate; requires COMSOL validation |
| 2 | 50 | 500 | 1 | 0.45 | 2.5 | 0.06427 | 11.11 | 1.219 | 0.8278 | True | matches_training_case | compression/capacitance estimates are not trusted as exact | True | surrogate-screened candidate; requires COMSOL validation |
| 3 | 50 | 300 | 10 | 0.45 | 2.5 | 0.0854 | 13.52 | 1.222 | 0.8217 | True | matches_training_case | compression/capacitance estimates are not trusted as exact | True | surrogate-screened candidate; requires COMSOL validation |
| 4 | 50 | 500 | 10 | 0.45 | 2.5 | 0.08721 | 13.42 | 1.218 | 0.8179 | True | matches_training_case | compression/capacitance estimates are not trusted as exact | True | surrogate-screened candidate; requires COMSOL validation |
| 5 | 50 | 100 | 1 | 0.45 | 2.5 | 0.06064 | 10.97 | 1.194 | 0.8109 | True | matches_training_case | compression/capacitance estimates are not trusted as exact | True | surrogate-screened candidate; requires COMSOL validation |
| 6 | 50 | 100 | 10 | 0.45 | 2.5 | 0.08325 | 13.19 | 1.193 | 0.8011 | True | matches_training_case | compression/capacitance estimates are not trusted as exact | True | surrogate-screened candidate; requires COMSOL validation |
| 7 | 50 | 300 | 5 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7814 | True | interpolation_candidate | compression/capacitance estimates are not trusted as exact; interpolation candidate within training bounds | True | interpolation candidate within training bounds; verify with COMSOL |
| 8 | 75 | 300 | 1 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7814 | True | interpolation_candidate | compression/capacitance estimates are not trusted as exact; interpolation candidate within training bounds | True | interpolation candidate within training bounds; verify with COMSOL |
| 9 | 75 | 300 | 5 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7814 | True | interpolation_candidate | compression/capacitance estimates are not trusted as exact; interpolation candidate within training bounds | True | interpolation candidate within training bounds; verify with COMSOL |
| 10 | 50 | 400 | 5 | 0.45 | 2.5 | 0.06371 | 11.37 | 1.223 | 0.7812 | True | interpolation_candidate | compression/capacitance estimates are not trusted as exact; interpolation candidate within training bounds | True | interpolation candidate within training bounds; verify with COMSOL |

## Limitations

- Only 43 physically valid COMSOL-derived training samples are available.
- RandomForest predictions can be stepwise and may repeat values between nearby candidates.
- Compression and capacitance surrogate quality is limited.
- Inverse-design outputs require COMSOL verification before being treated as physical results.

## Safeguards

- No COMSOL rerun was performed.
- No fake simulation data was generated.
- Invalid/high-compression rows were excluded.

## Output files

- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\reports\step5h_model_quality_assessment.csv`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\reports\step5h_conservative_inverse_design_candidates.csv`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\reports\step5h_top_conservative_recommendations.csv`
