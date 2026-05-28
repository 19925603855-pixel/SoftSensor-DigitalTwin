# Step 3: Small-Sweep Processing Report

## Date/time

- Processed at: `2026-05-28 03:42:22 (UTC+0800)`

## Files

- Input file: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\data\simulation_raw\small_sweep_results.csv`
- Output file: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\data\simulation_processed\small_sweep_processed.csv`

## Counts

- Number of rows loaded: `8`
- Number of successful COMSOL runs: `8`
- Number of processed rows: `8`
- Number of invalid rows: `0`
- Number of high-compression warnings: `0`

## Key Trends From The 8-Case Demo

- Increasing pressure should generally increase compression.
- Increasing Young's modulus should generally reduce compression.
- Changing dielectric constant affects absolute capacitance but not `Delta C / C0` in this simplified formula.

## Summary Table

| design_id | E_kPa | thickness_um | pressure_kPa | avg_compression_um | capacitance_change_percent | sensitivity_percent_per_kPa | processed_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D2D_001 | 100 | 300 | 10 | 26.1114 | 9.53358 | 0.953358 | processed |
| D2D_002 | 100 | 300 | 50 | 130.557 | 77.0506 | 1.54101 | processed |
| D2D_003 | 500 | 300 | 10 | 5.22228 | 1.7716 | 0.17716 | processed |
| D2D_004 | 500 | 300 | 50 | 26.1114 | 9.53358 | 0.190672 | processed |
| D2D_005 | 100 | 100 | 10 | 7.07436 | 7.61293 | 0.761293 | processed |
| D2D_006 | 100 | 500 | 10 | 49.4574 | 10.9773 | 1.09773 | processed |
| D2D_007 | 100 | 300 | 10 | 23.7411 | 8.59379 | 0.859379 | processed |
| D2D_008 | 100 | 300 | 10 | 26.1114 | 9.53358 | 0.953358 | processed |

## Disclaimer

This is a simplified processing demo based on a small COMSOL API sweep, not a validated final sensor model.

No COMSOL model was rerun in Step 3. No machine learning model was trained and no final plots were created.
