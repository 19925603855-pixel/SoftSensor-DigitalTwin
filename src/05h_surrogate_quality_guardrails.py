"""Apply Step 5H surrogate-quality guardrails and conservative ranking."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TRAINING_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_processed"
    / "verified_base_sweep48_surrogate_ready.csv"
)
METRICS_INPUT_PATH = PROJECT_ROOT / "outputs" / "reports" / "step5g_surrogate_model_metrics.csv"
CANDIDATES_INPUT_PATH = (
    PROJECT_ROOT / "outputs" / "reports" / "step5g_inverse_design_candidates.csv"
)
TOP_INPUT_PATH = (
    PROJECT_ROOT / "outputs" / "reports" / "step5g_top_inverse_design_recommendations.csv"
)

REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
QUALITY_OUTPUT_PATH = REPORT_DIR / "step5h_model_quality_assessment.csv"
CONSERVATIVE_OUTPUT_PATH = REPORT_DIR / "step5h_conservative_inverse_design_candidates.csv"
TOP_CONSERVATIVE_OUTPUT_PATH = REPORT_DIR / "step5h_top_conservative_recommendations.csv"
REPORT_PATH = REPORT_DIR / "step5h_quality_guardrails_report.md"

FEATURE_COLUMNS = ["E_kPa", "thickness_um", "pressure_kPa"]
PREDICTION_COLUMNS = [
    "predicted_compression_ratio",
    "predicted_capacitance_change_percent",
    "predicted_sensitivity_percent_per_kPa",
]
TARGET_TO_PREDICTION = {
    "compression_ratio": "predicted_compression_ratio",
    "capacitance_change_percent": "predicted_capacitance_change_percent",
    "sensitivity_percent_per_kPa": "predicted_sensitivity_percent_per_kPa",
}


def now_string() -> str:
    """Return a local timestamp string for reports."""
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")


def parse_bool(value: object) -> bool:
    """Parse bool-like CSV values robustly."""
    return str(value).strip().lower() in {"true", "1", "yes"}


def require_file(path: Path) -> None:
    """Raise a clear error if an expected input file is missing."""
    if not path.exists():
        raise FileNotFoundError(f"Required Step 5H input is missing: {path}")


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load the Step 5G outputs and surrogate-ready training data."""
    for path in [TRAINING_PATH, METRICS_INPUT_PATH, CANDIDATES_INPUT_PATH, TOP_INPUT_PATH]:
        require_file(path)

    training = pd.read_csv(TRAINING_PATH)
    metrics = pd.read_csv(METRICS_INPUT_PATH)
    candidates = pd.read_csv(CANDIDATES_INPUT_PATH)
    top_step5g = pd.read_csv(TOP_INPUT_PATH)

    for frame in [training, candidates]:
        for column in FEATURE_COLUMNS + PREDICTION_COLUMNS:
            if column in frame.columns:
                frame[column] = pd.to_numeric(frame[column], errors="coerce")
    for column in ["r2", "mae", "rmse"]:
        metrics[column] = pd.to_numeric(metrics[column], errors="coerce")
    if "selected_as_best" in metrics.columns:
        metrics["selected_as_best"] = metrics["selected_as_best"].map(parse_bool)

    invalid_training = training[
        ~training["run_status"].eq("success")
        | ~training["processed_status"].eq("processed_valid")
        | ~training["use_for_surrogate"].map(parse_bool)
        | pd.to_numeric(training["compression_ratio"], errors="coerce").ge(0.5)
    ]
    if not invalid_training.empty:
        raise ValueError(
            "Training input contains invalid/high-compression rows: "
            f"{invalid_training['design_id'].tolist()}"
        )
    return training, metrics, candidates, top_step5g


def quality_from_r2(r2: float) -> tuple[str, bool]:
    """Assign model-quality labels from R2."""
    if pd.isna(r2):
        return "unusable_for_inverse_design", False
    if r2 < 0:
        return "unusable_for_inverse_design", False
    if r2 < 0.4:
        return "low_quality", False
    if r2 < 0.8:
        return "moderate_quality", True
    return "high_quality", True


def interpretation_for_target(target: str, quality_label: str, r2: float) -> str:
    """Create a plain-language target interpretation."""
    if quality_label == "high_quality":
        return (
            f"{target} surrogate has strong held-out performance for a demo dataset "
            f"(R2={r2:.3f}); usable for conservative screening only."
        )
    if quality_label == "moderate_quality":
        return (
            f"{target} surrogate has moderate held-out performance (R2={r2:.3f}); "
            "use cautiously for screening, not validation."
        )
    if quality_label == "low_quality":
        return (
            f"{target} surrogate has weak held-out performance (R2={r2:.3f}); "
            "do not use as a primary inverse-design objective."
        )
    return (
        f"{target} surrogate performs worse than a baseline mean predictor "
        f"(R2={r2:.3f}); not reliable for inverse-design decisions."
    )


def assess_model_quality(metrics: pd.DataFrame) -> pd.DataFrame:
    """Assess selected best models from Step 5G metrics."""
    if "selected_as_best" not in metrics.columns:
        raise ValueError("Step 5G metrics are missing selected_as_best.")
    best = metrics[metrics["selected_as_best"]].copy()
    if best.empty:
        raise ValueError("Step 5G metrics do not identify best models.")

    rows: list[dict[str, object]] = []
    for _, row in best.iterrows():
        target = row["target"]
        r2 = float(row["r2"])
        quality_label, allowed = quality_from_r2(r2)
        rows.append(
            {
                "target": target,
                "best_model_type": row["model_type"],
                "r2": r2,
                "mae": float(row["mae"]),
                "rmse": float(row["rmse"]),
                "quality_label": quality_label,
                "allowed_for_inverse_design": allowed,
                "interpretation": interpretation_for_target(target, quality_label, r2),
            }
        )
    return pd.DataFrame(rows)


def normalize(series: pd.Series) -> pd.Series:
    """Min-max normalize with a stable constant-series fallback."""
    if series.max() == series.min():
        return pd.Series(1.0, index=series.index)
    return (series - series.min()) / (series.max() - series.min())


def build_training_bounds(training: pd.DataFrame) -> dict[str, tuple[float, float]]:
    """Return min/max ranges for the training design variables."""
    bounds: dict[str, tuple[float, float]] = {}
    for column in FEATURE_COLUMNS:
        values = pd.to_numeric(training[column], errors="coerce")
        bounds[column] = (float(values.min()), float(values.max()))
    return bounds


def row_within_bounds(row: pd.Series, bounds: dict[str, tuple[float, float]]) -> bool:
    """Check whether a candidate sits within training min/max ranges."""
    return all(bounds[column][0] <= float(row[column]) <= bounds[column][1] for column in FEATURE_COLUMNS)


def exact_training_case(row: pd.Series, training_tuples: set[tuple[float, float, float]]) -> bool:
    """Check whether a candidate exactly matches one training design tuple."""
    key = tuple(float(row[column]) for column in FEATURE_COLUMNS)
    return key in training_tuples


def uncertainty_warning(
    row: pd.Series,
    allowed_targets: set[str],
    unreliable_targets: list[str],
) -> str:
    """Create a compact uncertainty warning for one conservative candidate."""
    warnings: list[str] = []
    if unreliable_targets:
        warnings.append("compression/capacitance estimates are not trusted as exact")
    if not row["interpolation_check"]:
        warnings.append("outside training min/max range")
    elif not row["exact_training_case"]:
        warnings.append("interpolation candidate within training bounds")
    if row["E_kPa"] <= 100 and row["pressure_kPa"] >= 50:
        warnings.append("soft high-pressure region; avoid without COMSOL check")
    if row["predicted_compression_ratio"] >= 0.35:
        warnings.append("near high-compression regime by uncertain surrogate")
    if "sensitivity_percent_per_kPa" not in allowed_targets:
        warnings.append("sensitivity model not approved for ranking")
    return "; ".join(warnings) if warnings else "surrogate screening only"


def conservative_note(row: pd.Series) -> str:
    """Create conservative recommendation wording."""
    if row["E_kPa"] <= 100 and row["pressure_kPa"] >= 50:
        return "avoid soft high-pressure region unless COMSOL validation confirms safety"
    if not row["exact_training_case"]:
        return "interpolation candidate within training bounds; verify with COMSOL"
    if row["predicted_compression_ratio"] >= 0.35:
        return "promising sensitivity estimate, but compression model is uncertain"
    return "surrogate-screened candidate; requires COMSOL validation"


def make_conservative_candidates(
    training: pd.DataFrame,
    candidates: pd.DataFrame,
    quality: pd.DataFrame,
) -> pd.DataFrame:
    """Apply quality guardrails and produce conservative inverse-design candidates."""
    allowed_targets = set(quality[quality["allowed_for_inverse_design"]]["target"])
    unreliable_targets = quality[~quality["allowed_for_inverse_design"]]["target"].tolist()
    bounds = build_training_bounds(training)
    training_tuples = {
        tuple(float(row[column]) for column in FEATURE_COLUMNS)
        for _, row in training.iterrows()
    }

    conservative = candidates.copy()
    conservative["interpolation_check"] = conservative.apply(row_within_bounds, axis=1, bounds=bounds)
    conservative["exact_training_case"] = conservative.apply(
        exact_training_case, axis=1, training_tuples=training_tuples
    )
    conservative["candidate_region"] = np.where(
        ~conservative["interpolation_check"],
        "outside_training_range",
        np.where(conservative["exact_training_case"], "matches_training_case", "interpolation_candidate"),
    )

    if "sensitivity_percent_per_kPa" in allowed_targets:
        conservative["guardrail_sensitivity_score"] = normalize(
            conservative["predicted_sensitivity_percent_per_kPa"]
        )
    else:
        conservative["guardrail_sensitivity_score"] = 0.0

    conservative["compression_risk_penalty"] = (
        conservative["predicted_compression_ratio"].clip(lower=0, upper=0.5) / 0.5
    )
    conservative["soft_high_pressure_penalty"] = np.where(
        (conservative["E_kPa"] <= 100) & (conservative["pressure_kPa"] >= 50),
        0.45,
        np.where((conservative["E_kPa"] <= 150) & (conservative["pressure_kPa"] >= 75), 0.25, 0.0),
    )
    conservative["interpolation_penalty"] = np.where(conservative["exact_training_case"], 0.0, 0.05)
    conservative["outside_range_penalty"] = np.where(conservative["interpolation_check"], 0.0, 0.5)
    conservative["conservative_design_score"] = (
        conservative["guardrail_sensitivity_score"]
        - 0.20 * conservative["compression_risk_penalty"]
        - conservative["soft_high_pressure_penalty"]
        - conservative["interpolation_penalty"]
        - conservative["outside_range_penalty"]
    )
    conservative["uncertainty_warning"] = conservative.apply(
        uncertainty_warning,
        axis=1,
        allowed_targets=allowed_targets,
        unreliable_targets=unreliable_targets,
    )
    conservative["requires_comsol_verification"] = True
    conservative["recommendation_note"] = conservative.apply(conservative_note, axis=1)
    conservative = conservative.sort_values(
        ["conservative_design_score", "predicted_sensitivity_percent_per_kPa"],
        ascending=[False, False],
    ).reset_index(drop=True)
    conservative["rank"] = np.arange(1, len(conservative) + 1)

    output_columns = [
        "rank",
        "E_kPa",
        "thickness_um",
        "pressure_kPa",
        "poisson_ratio",
        "dielectric_constant",
        "predicted_compression_ratio",
        "predicted_capacitance_change_percent",
        "predicted_sensitivity_percent_per_kPa",
        "conservative_design_score",
        "interpolation_check",
        "candidate_region",
        "uncertainty_warning",
        "requires_comsol_verification",
        "recommendation_note",
    ]
    return conservative[output_columns]


def markdown_table(data: pd.DataFrame, max_rows: int | None = None) -> list[str]:
    """Render a dataframe as a small Markdown table without optional dependencies."""
    display = data.copy()
    if max_rows is not None:
        display = display.head(max_rows)
    for column in display.select_dtypes(include=[np.number]).columns:
        display[column] = display[column].map(lambda value: f"{value:.4g}")
    display = display.fillna("")
    headers = [str(column) for column in display.columns]
    rows = [[str(value) for value in row] for row in display.to_numpy()]
    table = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    table.extend("| " + " | ".join(row) + " |" for row in rows)
    return table


def write_report(
    training: pd.DataFrame,
    quality: pd.DataFrame,
    conservative: pd.DataFrame,
    top_conservative: pd.DataFrame,
) -> None:
    """Write the Step 5H guardrails report."""
    allowed = quality[quality["allowed_for_inverse_design"]]["target"].tolist()
    not_reliable = quality[~quality["allowed_for_inverse_design"]]["target"].tolist()
    report = [
        "# Step 5H: Surrogate Quality Guardrails Report",
        "",
        "## Date/time",
        "",
        f"- Generated at: `{now_string()}`",
        "",
        "## Input files",
        "",
        f"- Training dataset: `{TRAINING_PATH}`",
        f"- Step 5G metrics: `{METRICS_INPUT_PATH}`",
        f"- Step 5G inverse candidates: `{CANDIDATES_INPUT_PATH}`",
        f"- Step 5G top recommendations: `{TOP_INPUT_PATH}`",
        "",
        "## Training samples",
        "",
        f"- Surrogate-ready samples used by Step 5G: `{len(training)}`",
        "",
        "## Model quality assessment",
        "",
        *markdown_table(quality),
        "",
        "## Inverse design target permissions",
        "",
        f"- Allowed for conservative inverse-design ranking: `{', '.join(allowed) if allowed else 'none'}`",
        f"- Not reliable enough for design-objective use: `{', '.join(not_reliable) if not_reliable else 'none'}`",
        "",
        "## Conservative inverse design methodology",
        "",
        "- Step 5H keeps Step 5G predictions but changes the interpretation and ranking guardrails.",
        "- Ranking prioritizes predicted sensitivity only when the sensitivity surrogate passes quality checks.",
        "- Compression and capacitance predictions are retained as screening context, but are not treated as validated physical values when their models have poor R2.",
        "- Candidates in soft, high-pressure regions are penalized because those regions are close to invalid/high-compression behavior.",
        "- Every recommendation is marked as requiring COMSOL verification.",
        "",
        "## Top 10 conservative candidates",
        "",
        *markdown_table(top_conservative, max_rows=10),
        "",
        "## Limitations",
        "",
        "- Only 43 physically valid COMSOL-derived training samples are available.",
        "- RandomForest predictions can be stepwise and may repeat values between nearby candidates.",
        "- Compression and capacitance surrogate quality is limited.",
        "- Inverse-design outputs require COMSOL verification before being treated as physical results.",
        "",
        "## Safeguards",
        "",
        "- No COMSOL rerun was performed.",
        "- No fake simulation data was generated.",
        "- Invalid/high-compression rows were excluded.",
        "",
        "## Output files",
        "",
        f"- `{QUALITY_OUTPUT_PATH}`",
        f"- `{CONSERVATIVE_OUTPUT_PATH}`",
        f"- `{TOP_CONSERVATIVE_OUTPUT_PATH}`",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report), encoding="utf-8")


def main() -> None:
    """Run Step 5H quality assessment and conservative inverse-design filtering."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    training, metrics, candidates, _top_step5g = load_inputs()
    quality = assess_model_quality(metrics)
    conservative = make_conservative_candidates(training, candidates, quality)
    top_conservative = conservative.head(10).copy()

    quality.to_csv(QUALITY_OUTPUT_PATH, index=False)
    conservative.to_csv(CONSERVATIVE_OUTPUT_PATH, index=False)
    top_conservative.to_csv(TOP_CONSERVATIVE_OUTPUT_PATH, index=False)
    write_report(training, quality, conservative, top_conservative)

    print(f"Training samples: {len(training)}")
    print(f"Quality assessment: {QUALITY_OUTPUT_PATH}")
    print(f"Conservative candidates: {CONSERVATIVE_OUTPUT_PATH}")
    print(f"Top conservative recommendations: {TOP_CONSERVATIVE_OUTPUT_PATH}")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
