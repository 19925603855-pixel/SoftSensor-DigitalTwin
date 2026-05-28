"""Process Step 2G unit-fixed COMSOL sweep results into sensor metrics."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_raw"
    / "verified_base_sweep48_results_unitfixed.csv"
)
PROCESSED_OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_processed"
    / "verified_base_sweep48_processed.csv"
)
SURROGATE_OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_processed"
    / "verified_base_sweep48_surrogate_ready.csv"
)
REPORT_PATH = (
    PROJECT_ROOT
    / "outputs"
    / "reports"
    / "step3g_verified_sweep48_processing_report.md"
)

EPSILON_0_F_PER_M = 8.854187817e-12
AREA_MM2 = 25.0
AREA_M2 = AREA_MM2 * 1e-6

REQUIRED_COLUMNS = [
    "design_id",
    "E_kPa",
    "thickness_um",
    "pressure_kPa",
    "poisson_ratio",
    "dielectric_constant",
    "max_displacement_um",
    "avg_compression_um",
    "max_stress_kPa",
    "max_strain",
    "run_status",
    "warning_message",
    "compression_ratio",
    "physically_valid",
    "validation_warning",
]

NUMERIC_COLUMNS = [
    "E_kPa",
    "thickness_um",
    "pressure_kPa",
    "poisson_ratio",
    "dielectric_constant",
    "max_displacement_um",
    "avg_compression_um",
    "max_stress_kPa",
    "max_strain",
    "compression_ratio",
]

OUTPUT_COLUMNS = [
    "design_id",
    "E_kPa",
    "thickness_um",
    "pressure_kPa",
    "poisson_ratio",
    "dielectric_constant",
    "max_displacement_um",
    "avg_compression_um",
    "max_stress_kPa",
    "max_strain",
    "run_status",
    "warning_message",
    "compression_ratio",
    "physically_valid",
    "validation_warning",
    "d0_um",
    "d1_um",
    "capacitance_ratio",
    "capacitance_change_fraction",
    "capacitance_change_percent",
    "sensitivity_percent_per_kPa",
    "C0_F",
    "C1_F",
    "capacitance_change_F",
    "processed_status",
    "use_for_surrogate",
    "processing_warning",
]


def load_unitfixed_results() -> pd.DataFrame:
    """Load the Step 2G raw COMSOL result table."""
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_PATH}")
    data = pd.read_csv(INPUT_PATH)
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError(f"Missing required input columns: {missing}")
    return data


def normalize_booleans(series: pd.Series) -> pd.Series:
    """Normalize CSV boolean-like values to real booleans."""
    return series.astype(str).str.strip().str.lower().isin(["true", "1", "yes"])


def process_results(raw_data: pd.DataFrame) -> pd.DataFrame:
    """Calculate capacitive metrics and surrogate-use flags while keeping all rows."""
    processed = raw_data.copy()
    processed["warning_message"] = processed["warning_message"].fillna("")
    processed["validation_warning"] = processed["validation_warning"].fillna("")
    processed["physically_valid"] = normalize_booleans(processed["physically_valid"])

    for column in NUMERIC_COLUMNS:
        processed[column] = pd.to_numeric(processed[column], errors="coerce")

    processed["d0_um"] = processed["thickness_um"]
    processed["d1_um"] = processed["thickness_um"] - processed["avg_compression_um"]
    processed["compression_ratio"] = (
        processed["avg_compression_um"] / processed["thickness_um"]
    )

    valid_geometry = processed["d1_um"].gt(0)
    nonzero_pressure = processed["pressure_kPa"].gt(0)
    metric_mask = valid_geometry & nonzero_pressure

    processed["capacitance_ratio"] = np.nan
    processed["capacitance_change_fraction"] = np.nan
    processed["capacitance_change_percent"] = np.nan
    processed["sensitivity_percent_per_kPa"] = np.nan
    processed["C0_F"] = np.nan
    processed["C1_F"] = np.nan
    processed["capacitance_change_F"] = np.nan

    processed.loc[metric_mask, "capacitance_ratio"] = (
        processed.loc[metric_mask, "d0_um"] / processed.loc[metric_mask, "d1_um"]
    )
    processed.loc[metric_mask, "capacitance_change_fraction"] = (
        processed.loc[metric_mask, "capacitance_ratio"] - 1
    )
    processed.loc[metric_mask, "capacitance_change_percent"] = (
        processed.loc[metric_mask, "capacitance_change_fraction"] * 100
    )
    processed.loc[metric_mask, "sensitivity_percent_per_kPa"] = (
        processed.loc[metric_mask, "capacitance_change_percent"]
        / processed.loc[metric_mask, "pressure_kPa"]
    )

    d0_m = processed.loc[metric_mask, "d0_um"] * 1e-6
    d1_m = processed.loc[metric_mask, "d1_um"] * 1e-6
    dielectric_constant = processed.loc[metric_mask, "dielectric_constant"]
    processed.loc[metric_mask, "C0_F"] = (
        EPSILON_0_F_PER_M * dielectric_constant * AREA_M2 / d0_m
    )
    processed.loc[metric_mask, "C1_F"] = (
        EPSILON_0_F_PER_M * dielectric_constant * AREA_M2 / d1_m
    )
    processed.loc[metric_mask, "capacitance_change_F"] = (
        processed.loc[metric_mask, "C1_F"] - processed.loc[metric_mask, "C0_F"]
    )

    processed["processed_status"] = "processed_valid"
    processed["processing_warning"] = "none"

    failed_mask = processed["run_status"].ne("success")
    invalid_geometry_mask = processed["d1_um"].le(0)
    high_compression_mask = processed["compression_ratio"].ge(0.5)
    physically_invalid_mask = ~processed["physically_valid"]

    processed.loc[failed_mask, "processed_status"] = "failed_comsol"
    processed.loc[failed_mask, "processing_warning"] = "COMSOL failed"

    processed.loc[~failed_mask & invalid_geometry_mask, "processed_status"] = (
        "invalid_geometry"
    )
    processed.loc[~failed_mask & invalid_geometry_mask, "processing_warning"] = (
        "invalid compressed thickness"
    )

    processed.loc[
        ~failed_mask & ~invalid_geometry_mask & high_compression_mask,
        "processed_status",
    ] = "high_compression_excluded"
    processed.loc[
        ~failed_mask & ~invalid_geometry_mask & high_compression_mask,
        "processing_warning",
    ] = "high compression; excluded from surrogate dataset"

    processed.loc[
        ~failed_mask
        & ~invalid_geometry_mask
        & ~high_compression_mask
        & physically_invalid_mask,
        "processed_status",
    ] = "physically_invalid"
    processed.loc[
        ~failed_mask
        & ~invalid_geometry_mask
        & ~high_compression_mask
        & physically_invalid_mask,
        "processing_warning",
    ] = "physically invalid according to Step 2G validation"

    processed["use_for_surrogate"] = processed["processed_status"].eq("processed_valid")

    return processed[OUTPUT_COLUMNS]


def trend_sanity_text(processed: pd.DataFrame) -> list[str]:
    """Create a concise sanity-check summary from the processed sweep."""
    valid = processed[processed["use_for_surrogate"]].copy()
    lines = [
        "- Increasing pressure should generally increase compression.",
        "- Increasing Young's modulus should generally reduce compression.",
        "- High pressure with soft materials creates high-compression invalid cases.",
    ]
    if valid.empty:
        lines.append("- No surrogate-ready rows were available for trend checks.")
        return lines

    pressure_group = (
        valid.groupby("pressure_kPa")["compression_ratio"].mean().sort_index()
    )
    modulus_group = valid.groupby("E_kPa")["compression_ratio"].mean().sort_index()
    invalid_cases = processed[
        processed["processed_status"].eq("high_compression_excluded")
    ]

    lines.append(
        "- Mean compression by pressure in surrogate-ready rows: "
        + ", ".join(f"{idx:g} kPa -> {value:.4g}" for idx, value in pressure_group.items())
        + "."
    )
    lines.append(
        "- Mean compression by Young's modulus in surrogate-ready rows: "
        + ", ".join(f"{idx:g} kPa -> {value:.4g}" for idx, value in modulus_group.items())
        + "."
    )
    if not invalid_cases.empty:
        invalid_summary = invalid_cases[
            ["design_id", "E_kPa", "thickness_um", "pressure_kPa", "compression_ratio"]
        ]
        lines.append(
            "- High-compression exclusions occurred at: "
            + "; ".join(
                f"{row.design_id} (E={row.E_kPa:g} kPa, d={row.thickness_um:g} um, "
                f"P={row.pressure_kPa:g} kPa, ratio={row.compression_ratio:.3g})"
                for row in invalid_summary.itertuples(index=False)
            )
            + "."
        )
    return lines


def write_outputs(processed: pd.DataFrame) -> pd.DataFrame:
    """Write the complete processed table and surrogate-ready subset."""
    PROCESSED_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(PROCESSED_OUTPUT_PATH, index=False)
    surrogate_ready = processed[processed["use_for_surrogate"]].copy()
    surrogate_ready.to_csv(SURROGATE_OUTPUT_PATH, index=False)
    return surrogate_ready


def write_report(raw_data: pd.DataFrame, processed: pd.DataFrame, surrogate_ready: pd.DataFrame) -> None:
    """Write the Step 3G processing report."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    checked_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")
    success_rows = int(raw_data["run_status"].eq("success").sum())
    physically_valid_rows = int(normalize_booleans(raw_data["physically_valid"]).sum())
    high_compression_rows = int(
        processed["processed_status"].eq("high_compression_excluded").sum()
    )
    surrogate_rows = int(processed["use_for_surrogate"].sum())

    valid = processed[processed["use_for_surrogate"]]
    compression_min = processed["compression_ratio"].min()
    compression_max = processed["compression_ratio"].max()
    cap_change_min = valid["capacitance_change_percent"].min()
    cap_change_max = valid["capacitance_change_percent"].max()
    sensitivity_min = valid["sensitivity_percent_per_kPa"].min()
    sensitivity_max = valid["sensitivity_percent_per_kPa"].max()

    report = [
        "# Step 3G: Verified Sweep48 Processing Report",
        "",
        "## Date/time",
        "",
        f"- Processed at: `{checked_at}`",
        "",
        "## Files",
        "",
        f"- Input file: `{INPUT_PATH}`",
        f"- Processed output file: `{PROCESSED_OUTPUT_PATH}`",
        f"- Surrogate-ready output file: `{SURROGATE_OUTPUT_PATH}`",
        "",
        "## Counts",
        "",
        f"- Number of rows loaded: `{len(raw_data)}`",
        f"- Number of COMSOL-success rows: `{success_rows}`",
        f"- Number of physically valid rows: `{physically_valid_rows}`",
        f"- Number of high-compression excluded rows: `{high_compression_rows}`",
        f"- Number of rows marked use_for_surrogate = true: `{surrogate_rows}`",
        "",
        "## Metric Ranges",
        "",
        f"- min compression_ratio: `{compression_min:.12g}`",
        f"- max compression_ratio: `{compression_max:.12g}`",
        f"- min capacitance_change_percent for valid rows only: `{cap_change_min:.12g}`",
        f"- max capacitance_change_percent for valid rows only: `{cap_change_max:.12g}`",
        f"- min sensitivity_percent_per_kPa for valid rows only: `{sensitivity_min:.12g}`",
        f"- max sensitivity_percent_per_kPa for valid rows only: `{sensitivity_max:.12g}`",
        "",
        "## Trend Sanity Check",
        "",
        *trend_sanity_text(processed),
        "",
        "## Notes",
        "",
        "- All 48 rows are retained in the processed CSV.",
        "- High-compression rows are excluded only from the surrogate-ready CSV.",
        "- No COMSOL rerun, machine learning training, plotting, or synthetic data generation was performed.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report), encoding="utf-8")


def main() -> None:
    """Run Step 3G processing and print validation summary."""
    raw_data = load_unitfixed_results()
    processed = process_results(raw_data)
    surrogate_ready = write_outputs(processed)
    write_report(raw_data, processed, surrogate_ready)

    print(f"Rows loaded: {len(raw_data)}")
    print(f"Processed CSV path: {PROCESSED_OUTPUT_PATH}")
    print(f"Surrogate-ready CSV path: {SURROGATE_OUTPUT_PATH}")
    print(f"Report path: {REPORT_PATH}")
    print(f"Processed rows: {len(processed)}")
    print(f"Surrogate-ready rows: {len(surrogate_ready)}")


if __name__ == "__main__":
    main()
