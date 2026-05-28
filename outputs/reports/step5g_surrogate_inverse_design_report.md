# Step 5G: Initial Surrogate Model and Inverse Design Report

## Date/time

- Generated at: `2026-05-28 19:04:20 (UTC+0800)`

## Input dataset

- Path: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\data\simulation_processed\verified_base_sweep48_surrogate_ready.csv`
- Number of samples: `43`

## Features and targets

- Feature columns: `E_kPa, thickness_um, pressure_kPa`
- Target columns: `compression_ratio, capacitance_change_percent, sensitivity_percent_per_kPa`
- Train/test split: `test_size=0.25`, `random_state=42`
- Model types trained: `LinearRegression`, `RandomForestRegressor`

## Metrics summary

| target | model_type | r2 | mae | rmse | selected_as_best |
| --- | --- | --- | --- | --- | --- |
| compression_ratio | LinearRegression | -8.989 | 0.07912 | 0.08635 | False |
| compression_ratio | RandomForestRegressor | -0.01673 | 0.02044 | 0.02755 | True |
| capacitance_change_percent | LinearRegression | -25.23 | 14.09 | 15.35 | False |
| capacitance_change_percent | RandomForestRegressor | -1.773 | 3.577 | 4.991 | True |
| sensitivity_percent_per_kPa | LinearRegression | 0.6547 | 0.2271 | 0.2376 | False |
| sensitivity_percent_per_kPa | RandomForestRegressor | 0.9145 | 0.07212 | 0.1182 | True |

## Best model selected for each target

| target | model_type | rmse | mae | r2 |
| --- | --- | --- | --- | --- |
| compression_ratio | RandomForestRegressor | 0.02755 | 0.02044 | -0.01673 |
| capacitance_change_percent | RandomForestRegressor | 4.991 | 3.577 | -1.773 |
| sensitivity_percent_per_kPa | RandomForestRegressor | 0.1182 | 0.07212 | 0.9145 |

## Saved model files

- Model files saved with joblib: `True`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\models\compression_ratio_surrogate.joblib`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\models\capacitance_change_surrogate.joblib`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\models\sensitivity_surrogate.joblib`

## Inverse design demo

- Candidate grid size: `336`
- Valid candidates after surrogate filtering: `336`
- Warning: These are surrogate-suggested candidate designs and require COMSOL verification before being treated as physical results.

## Top 10 inverse design recommendations

| rank | E_kPa | thickness_um | pressure_kPa | poisson_ratio | dielectric_constant | predicted_compression_ratio | predicted_capacitance_change_percent | predicted_sensitivity_percent_per_kPa | design_score | recommendation_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 50 | 300 | 1 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7935 | conservative compression regime; requires COMSOL verification |
| 2 | 50 | 300 | 5 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7935 | conservative compression regime; requires COMSOL verification |
| 3 | 75 | 300 | 1 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7935 | conservative compression regime; requires COMSOL verification |
| 4 | 75 | 300 | 5 | 0.45 | 2.5 | 0.0631 | 11.31 | 1.223 | 0.7935 | conservative compression regime; requires COMSOL verification |
| 5 | 50 | 400 | 5 | 0.45 | 2.5 | 0.06371 | 11.37 | 1.223 | 0.7929 | conservative compression regime; requires COMSOL verification |
| 6 | 50 | 400 | 1 | 0.45 | 2.5 | 0.06371 | 11.37 | 1.223 | 0.7929 | conservative compression regime; requires COMSOL verification |
| 7 | 75 | 400 | 1 | 0.45 | 2.5 | 0.06371 | 11.37 | 1.223 | 0.7929 | conservative compression regime; requires COMSOL verification |
| 8 | 75 | 400 | 5 | 0.45 | 2.5 | 0.06371 | 11.37 | 1.223 | 0.7929 | conservative compression regime; requires COMSOL verification |
| 9 | 50 | 500 | 1 | 0.45 | 2.5 | 0.06427 | 11.11 | 1.219 | 0.7892 | conservative compression regime; requires COMSOL verification |
| 10 | 75 | 500 | 5 | 0.45 | 2.5 | 0.06427 | 11.11 | 1.219 | 0.7892 | conservative compression regime; requires COMSOL verification |

## Optional figures

- Matplotlib figures created: `True`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\figures\polished\step5g_model_performance_parity.png`
- `C:\Users\19031\Documents\SoftSensor-DigitalTwin\outputs\figures\polished\step5g_inverse_design_top_candidates.png`

## Important limitations

- This is an initial surrogate modeling demonstration based on 43 physically valid COMSOL-derived cases. It is not a final validated predictive model.
- The dataset is small.
- Poisson ratio and dielectric constant are fixed in this first surrogate-ready dataset.
- Surrogate predictions are not physical verification.
- Recommended designs require follow-up COMSOL validation.

## Safeguards

- No COMSOL rerun was performed.
- No fake simulation data was generated.
- Invalid/high-compression rows were excluded from training.
