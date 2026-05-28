# COMSOL Java API Scripts

This folder contains COMSOL Java API scripts for investigating programmatic model creation and execution.

Step 2C is a minimal single-case API demo for a simplified flexible capacitive pressure sensor dielectric layer. It attempts to create one 2D solid mechanics model with a fixed bottom edge and loaded top edge, solve one stationary case, and retain evaluated quantities only when COMSOL produces them.

This is not a final validated scientific model. The boundary assignments, plane strain formulation, mesh, material assumptions, solver configuration, and extracted quantities must be reviewed in the generated COMSOL model before using the workflow for design studies.

The demo does not use confidential or unpublished data, does not read the design-space CSV, and does not perform a parameter sweep.

## Intended Outputs

When the Java API model compiles and solves successfully, it writes:

- `comsol/generated_single_case_model.mph`
- `data/simulation_raw/single_case_results.csv`

COMSOL batch security settings on this installation prevent compiled Java code from directly writing arbitrary workspace files. Therefore, the Java class prints COMSOL-evaluated quantities to the captured batch log, `comsolbatch.exe` saves the solved model through its trusted `-outputfile` option, and the Python launcher writes the CSV only after both a solved-model artifact and the COMSOL result marker are present.

The first demo exports maximum displacement, approximate vertical compression, and maximum von Mises stress. Maximum strain is intentionally marked as not evaluated until its expression and interpretation are reviewed in the saved model.

Execution records are written to:

- `outputs/reports/step2c_single_case_stdout.txt`
- `outputs/reports/step2c_single_case_stderr.txt`
- `outputs/reports/step2c_single_case_report.md`

If API syntax, licensing, or solution setup fails, the log and report record that failure; no result CSV should be treated as valid unless a solve completes.
