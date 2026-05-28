"""Run Step 4H polished verified Sweep48 figures from the project root."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import runpy
import sys


PROJECT_ROOT = Path(__file__).resolve().parent
POLISH_SCRIPT = PROJECT_ROOT / "src" / "04h_polish_verified_sweep48_figures.py"
REPORT_PATH = (
    PROJECT_ROOT
    / "outputs"
    / "reports"
    / "step4h_polished_visualization_report.md"
)
PROCESSED_INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_processed"
    / "verified_base_sweep48_processed.csv"
)
SURROGATE_INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_processed"
    / "verified_base_sweep48_surrogate_ready.csv"
)
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures" / "polished"
FIGURE_PATHS = [
    FIGURE_DIR / "polished_compression_vs_pressure.png",
    FIGURE_DIR / "polished_capacitance_change_vs_pressure.png",
    FIGURE_DIR / "polished_sensitivity_heatmap.png",
    FIGURE_DIR / "polished_validity_map.png",
    FIGURE_DIR / "polished_design_space_summary.png",
]


def read_input_counts() -> tuple[str, str, str]:
    """Read row counts for the blocked report without requiring matplotlib."""
    try:
        import pandas as pd

        processed = pd.read_csv(PROCESSED_INPUT_PATH)
        surrogate = pd.read_csv(SURROGATE_INPUT_PATH)
        processed_count = str(len(processed))
        surrogate_count = str(len(surrogate))
        excluded_count = str(len(processed) - len(surrogate))
    except Exception as exc:  # noqa: BLE001 - report any local input issue clearly.
        processed_count = "not available"
        surrogate_count = "not available"
        excluded_count = f"not available; input read error: {exc}"
    return processed_count, surrogate_count, excluded_count


def write_missing_matplotlib_report(error_message: str) -> None:
    """Write a clear blocked report when matplotlib is not installed."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    checked_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")
    processed_count, surrogate_count, excluded_count = read_input_counts()
    report = [
        "# Step 4H: Polished Verified Sweep48 Visualization Report",
        "",
        "## Date/time",
        "",
        f"- Attempted at: `{checked_at}`",
        "",
        "## Inputs",
        "",
        f"- Processed input file: `{PROCESSED_INPUT_PATH}`",
        f"- Surrogate-ready input file: `{SURROGATE_INPUT_PATH}`",
        "",
        "## Matplotlib availability",
        "",
        "- Matplotlib importable: `false`",
        f"- Import error: `{error_message}`",
        "",
        "## Counts",
        "",
        f"- Number of processed rows: `{processed_count}`",
        f"- Number of surrogate-ready rows: `{surrogate_count}`",
        f"- Number of excluded rows: `{excluded_count}`",
        "",
        "## Intended figure paths",
        "",
        *[f"- `{path}`" for path in FIGURE_PATHS],
        "",
        "## Status",
        "",
        "- Polished figures were not regenerated because Step 4H requires matplotlib.",
        "- Please install dependencies with `pip install -r requirements.txt`, then rerun `python run_step4h_polish_verified_sweep48_figures.py`.",
        "",
        "## Notes",
        "",
        "- No COMSOL rerun and no machine learning training were performed.",
        "- No fake data was generated.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report), encoding="utf-8")


def main() -> int:
    """Check matplotlib availability, then run the Step 4H polish script."""
    try:
        import matplotlib  # noqa: F401
    except ModuleNotFoundError as exc:
        message = (
            "Matplotlib is not installed. Please run: "
            "pip install -r requirements.txt"
        )
        print(message)
        print(f"Import error: {exc}")
        write_missing_matplotlib_report(str(exc))
        return 1

    runpy.run_path(str(POLISH_SCRIPT), run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main())
