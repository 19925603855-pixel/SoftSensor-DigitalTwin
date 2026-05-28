"""Generate the initial reduced parameter sweep for future COMSOL simulations."""

from itertools import product
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "design_space"
DESIGN_PARAMETERS_PATH = OUTPUT_DIR / "design_parameters.csv"
DESIGN_SUMMARY_PATH = OUTPUT_DIR / "design_space_summary.csv"

PARAMETER_VALUES = {
    "E_kPa": [50, 100, 500, 1000],
    "thickness_um": [100, 300, 500],
    "pressure_kPa": [1, 10, 50, 100],
    "poisson_ratio": [0.45, 0.48],
    "dielectric_constant": [2.5, 4.0],
}


def generate_design_table() -> pd.DataFrame:
    """Return every combination in the initial reduced design space."""
    parameter_names = list(PARAMETER_VALUES)
    combinations = product(*(PARAMETER_VALUES[name] for name in parameter_names))
    design_table = pd.DataFrame(combinations, columns=parameter_names)
    design_table.insert(
        0,
        "design_id",
        [f"D{index:04d}" for index in range(1, len(design_table) + 1)],
    )
    return design_table


def generate_design_space_summary(design_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize parameter ranges and record the total number of designs."""
    summary_rows = []
    for parameter_name, values in PARAMETER_VALUES.items():
        summary_rows.append(
            {
                "parameter_name": parameter_name,
                "values": ", ".join(str(value) for value in values),
                "n_values": len(values),
                "min_value": min(values),
                "max_value": max(values),
            }
        )

    total_designs = len(design_table)
    summary_rows.append(
        {
            "parameter_name": "total_design_combinations",
            "values": str(total_designs),
            "n_values": 1,
            "min_value": total_designs,
            "max_value": total_designs,
        }
    )
    return pd.DataFrame(summary_rows)


def save_design_space(
    design_table: pd.DataFrame, summary_table: pd.DataFrame
) -> tuple[Path, Path]:
    """Write the generated design table and summary to the project data folder."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    design_table.to_csv(DESIGN_PARAMETERS_PATH, index=False)
    summary_table.to_csv(DESIGN_SUMMARY_PATH, index=False)
    return DESIGN_PARAMETERS_PATH, DESIGN_SUMMARY_PATH


def main() -> None:
    """Generate and save Step 1 tables, then display validation information."""
    design_table = generate_design_table()
    summary_table = generate_design_space_summary(design_table)
    design_path, summary_path = save_design_space(design_table, summary_table)

    print(f"Total design combinations: {len(design_table)}")
    print(f"Design parameter table saved to: {design_path}")
    print(f"Design space summary saved to: {summary_path}")
    print("\nFirst 5 rows of design table:")
    print(design_table.head().to_string(index=False))


if __name__ == "__main__":
    main()
