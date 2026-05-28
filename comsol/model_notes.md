# Manual COMSOL Setup Guide

## 1. Model Wizard

Create a new model using:

```text
2D -> Solid Mechanics -> Stationary Study
```

## 2. Geometry

Create one rectangle representing the soft dielectric layer:

| Geometry parameter | Value |
| --- | --- |
| Width | `5 mm` |
| Height | `thickness_um` |

The electrode layers are not explicitly modeled in this initial mechanical approximation.

## 3. Parameters

Define these model parameters so a future sweep can update them from the design table:

| Parameter | Meaning |
| --- | --- |
| `E_kPa` | Young's modulus of the dielectric layer |
| `thickness_um` | Initial dielectric thickness |
| `pressure_kPa` | Applied pressure |
| `poisson_ratio` | Poisson's ratio of the dielectric material |
| `dielectric_constant` | Relative dielectric constant used later in Python |

## 4. Material

Assign a linear elastic material to the rectangle:

| Material property | COMSOL value |
| --- | --- |
| Young's modulus | `E_kPa` |
| Poisson's ratio | `poisson_ratio` |

Use consistent parameter units when defining the COMSOL model, for example `E_kPa[kPa]`, `thickness_um[um]`, and `pressure_kPa[kPa]`.

## 5. Boundary Conditions

| Boundary | Condition |
| --- | --- |
| Bottom boundary | Fixed constraint |
| Top boundary | Pressure load = `pressure_kPa` |
| Side boundaries | Free |

## 6. Outputs To Export

Future COMSOL result exports should contain:

- `design_id`
- `E_kPa`
- `thickness_um`
- `pressure_kPa`
- `poisson_ratio`
- `dielectric_constant`
- `max_displacement_um`
- `avg_compression_um`
- `max_stress_kPa`
- `max_strain`

## 7. Notes

Near-incompressible materials with `poisson_ratio` close to `0.5` may be harder to converge. Start with `poisson_ratio = 0.45` before trying `0.48`.

Only a manually checked, converged base case should be used as the starting point for future parameter automation.
