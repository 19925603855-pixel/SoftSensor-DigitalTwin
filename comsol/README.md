# COMSOL Modeling Workspace

This folder documents the planned finite element analysis portion of SoftSensor-DigitalTwin. COMSOL will later be used to calculate pressure-induced deformation of a soft dielectric layer for each candidate design in `data/design_space/design_parameters.csv`.

The first working COMSOL model should be built and checked manually. After a single design case solves reliably, an approved automation route can update model parameters, run the solver, and export deformation and stress quantities. Python will then use the exported deformation result to estimate capacitance change.

## Initial Model Assumptions

- Simplified 2D plane strain model
- Soft dielectric layer only
- Top pressure load
- Bottom fixed constraint
- Linear elastic approximation
- Solid mechanics first
- Capacitance estimated in Python using deformation result
- No confidential or unpublished research models included

No COMSOL simulation data is included at Step 1.
