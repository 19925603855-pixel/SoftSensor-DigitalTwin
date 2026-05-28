# COMSOL Automation Plan

Automation is intentionally deferred until a manually built base model has solved successfully for at least one design case. The initial model should be inspected for units, boundary selection, mesh adequacy, solver behavior, and physically reasonable deformation before batch execution begins.

## Route A: Manual `base_model.mph` and COMSOL Batch Mode

Build and validate `base_model.mph` in the COMSOL desktop interface, then run parameterized jobs with COMSOL batch commands. This route keeps the model transparent and is practical when batch execution is available in the installed license.

## Route B: LiveLink for MATLAB Automation

Use MATLAB with COMSOL LiveLink to read each design row, update model parameters, solve, and export requested quantities. This route is useful when LiveLink is licensed and MATLAB provides the preferred orchestration environment.

## Route C: COMSOL Java API Automation

Use the COMSOL Java API to load or build the model, alter parameters, run solves, and write exports. This can provide extensive control, but it introduces more implementation work for an initial portfolio workflow.

## Recommended First Implementation

Route A or Route B is recommended for the first working version, depending on the available COMSOL installation and license features. A manually verified `base_model.mph` remains the prerequisite for either route.

## Intended Batch Workflow

1. Manually verify that one base COMSOL model design case converges.
2. Read `data/design_space/design_parameters.csv`.
3. For each `design_id`, update the COMSOL parameters:
   `E_kPa`, `thickness_um`, `pressure_kPa`, `poisson_ratio`, and `dielectric_constant`.
4. Run the stationary solid mechanics solver.
5. Export key deformation, stress, and strain outputs.
6. Aggregate the exported quantities into `data/simulation_raw/comsol_simulation_results.csv`.
7. Process only successfully exported, traceable simulation data in Python during a later project step.

Step 1 creates no working automation script and no simulation results. The automation route must first be selected based on the installed COMSOL products and license availability.

## Step 2 Automation Readiness Note

Step 2A detected a local COMSOL 6.2 installation at `C:\COMSOL62\Multiphysics\bin\win64`. Because COMSOL is not on `PATH`, automation will use the explicit absolute path to `comsolbatch.exe`.

Next automation route:

1. First run a smoke test.
2. Then run one verified `base_model.mph`.
3. Then run a small batch of design cases.
4. Only then attempt larger parameter sweeps.

## Step 2C Java API Demo (Archived)

Step 2C attempts a minimal COMSOL Java API single-case model. If successful, Step 2D will convert the single-case script into a small parameter sweep.

The Step 2C model is an API functionality demonstration and must not be treated as a validated scientific model. If exact COMSOL Java API syntax or licensing prevents a successful run, the error logs will be retained and the next fallback is to export a simple manually verified model from COMSOL Desktop as Java.

Step 2C is now archived because the active route uses a manually verified COMSOL base model rather than generating geometry and boundary conditions from Java.

## Step 2D Corrected Small Sweep (Archived)

Step 2D corrects the boundary selection after manual visual inspection found that a previous Java API load assignment targeted the wrong boundary. The corrected setup fixes the bottom long edge, applies downward pressure to the top long edge, and leaves the left and right side edges free.

The Step 2D sweep uses 8 cases only. It is an automation and model-building test, not a validated full parameter sweep.

The Step 2D generated-from-scratch workflow is archived under `archive/deprecated_generated_model_workflow/` for traceability. It is no longer the main route for producing simulation results.

## Step 2E Verified Base Model Route

The active simulation route is now verified-base-model automation. Future parameter sweeps should load `comsol/base_model_verified.mph`, update parameters, solve, and export results without rebuilding the COMSOL geometry from Java.

The previous generated-from-scratch Java API workflow is archived. This change reduces boundary-selection ambiguity because the geometry and boundary conditions are manually checked in COMSOL Desktop before automation begins.

Step 2E runs an 8-case small sweep from the verified base model only. The next step after visual validation is to process `data/simulation_raw/verified_base_small_sweep_results.csv` and compute capacitance change in Python.

## Step 2F Verified Base Model 48-Case Sweep

The active route is the verified base model sweep. The deprecated route remains the generated-from-scratch Java geometry workflow archived under `archive/deprecated_generated_model_workflow/`.

Step 2F uses `comsol/base_model_verified.mph` and runs 48 mechanically focused cases selected from `data/design_space/design_parameters.csv`. The sweep varies `E_kPa`, `thickness_um`, and `pressure_kPa`, while holding `poisson_ratio = 0.45` and `dielectric_constant = 2.5` for the first stable mechanical sweep.

Future steps will process `data/simulation_raw/verified_base_sweep48_results.csv` and compute capacitance change, sensitivity, and validity metrics before any surrogate-model training is attempted.
