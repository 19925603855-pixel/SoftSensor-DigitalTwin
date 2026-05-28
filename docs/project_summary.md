# SoftSensor-DigitalTwin Project Summary

## Motivation

Flexible capacitive pressure sensors are often designed through iteration between material selection, geometry, mechanical deformation, and electrical response. SoftSensor-DigitalTwin demonstrates how a simplified COMSOL model can be connected to Python postprocessing and initial machine learning to create a transparent engineering data workflow.

## Workflow

The active workflow starts from a manually verified COMSOL base model with the bottom long edge fixed, the top long edge loaded downward, and side edges free. A unit-safe verified sweep updates material stiffness, dielectric thickness, and pressure. Python scripts then process COMSOL-derived deformation outputs into compressed thickness, capacitance change, and sensitivity metrics.

Invalid or high-compression cases are retained in the processed dataset but excluded from surrogate training. Initial surrogate models are trained only on physically valid COMSOL-derived cases, and quality guardrails prevent weak targets from being treated as reliable inverse-design objectives.

## Key Results

- 48 verified COMSOL-based cases were run with unit-preserving parameter updates.
- 43 cases were retained as physically valid for the surrogate-ready dataset.
- Deformation outputs were converted into simplified capacitance and sensitivity metrics using a parallel-plate estimate.
- Polished figures summarize pressure, modulus, capacitance, sensitivity, and validity trends.
- Initial surrogate modeling showed that sensitivity was the most reliable target in the small dataset.
- Conservative inverse-design screening was implemented with explicit COMSOL-verification requirements.

## Limitations

This is a portfolio demonstration, not an experimentally validated sensor design. The COMSOL model is simplified, the capacitance estimate uses an idealized relation, and the surrogate dataset is small. Poisson ratio and dielectric constant are fixed in the first surrogate-ready dataset. Candidate recommendations are screening suggestions only and require follow-up COMSOL verification.

## What Was Learned

The project highlights several practical engineering workflow lessons: verify boundary conditions visually before scaling automation, preserve units when updating COMSOL parameters through Java, separate raw simulation outputs from processed ML-ready data, and apply model-quality guardrails before interpreting inverse-design suggestions.
