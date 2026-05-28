"""Train Step 5G demo surrogate models and run inverse design search."""

from __future__ import annotations

from datetime import datetime
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation_processed"
    / "verified_base_sweep48_surrogate_ready.csv"
)
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
MODEL_DIR = PROJECT_ROOT / "outputs" / "models"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures" / "polished"

METRICS_PATH = REPORT_DIR / "step5g_surrogate_model_metrics.csv"
PREDICTIONS_PATH = REPORT_DIR / "step5g_surrogate_predictions_preview.csv"
CANDIDATES_PATH = REPORT_DIR / "step5g_inverse_design_candidates.csv"
TOP_RECOMMENDATIONS_PATH = REPORT_DIR / "step5g_top_inverse_design_recommendations.csv"
REPORT_PATH = REPORT_DIR / "step5g_surrogate_inverse_design_report.md"

PARITY_FIGURE_PATH = FIGURE_DIR / "step5g_model_performance_parity.png"
INVERSE_FIGURE_PATH = FIGURE_DIR / "step5g_inverse_design_top_candidates.png"

TARGET_COLUMNS = [
    "compression_ratio",
    "capacitance_change_percent",
    "sensitivity_percent_per_kPa",
]
BASE_FEATURE_COLUMNS = ["E_kPa", "thickness_um", "pressure_kPa"]
OPTIONAL_FEATURE_COLUMNS = ["poisson_ratio", "dielectric_constant"]
MODEL_FILE_NAMES = {
    "compression_ratio": "compression_ratio_surrogate.joblib",
    "capacitance_change_percent": "capacitance_change_surrogate.joblib",
    "sensitivity_percent_per_kPa": "sensitivity_surrogate.joblib",
}
LIMITATION_TEXT = (
    "This is an initial surrogate modeling demonstration based on 43 physically "
    "valid COMSOL-derived cases. It is not a final validated predictive model."
)


def now_string() -> str:
    """Return a local timestamp string for reports."""
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")


def ensure_output_dirs() -> None:
    """Create Step 5G output directories."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def try_import_ml_dependencies() -> tuple[dict[str, Any], list[str]]:
    """Import optional ML dependencies and return missing package names."""
    dependencies: dict[str, Any] = {}
    missing: list[str] = []
    try:
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        from sklearn.model_selection import train_test_split
    except ModuleNotFoundError as exc:
        missing.append(exc.name or "scikit-learn")
    else:
        dependencies.update(
            {
                "RandomForestRegressor": RandomForestRegressor,
                "LinearRegression": LinearRegression,
                "mean_absolute_error": mean_absolute_error,
                "mean_squared_error": mean_squared_error,
                "r2_score": r2_score,
                "train_test_split": train_test_split,
            }
        )

    try:
        import joblib
    except ModuleNotFoundError:
        dependencies["joblib"] = None
    else:
        dependencies["joblib"] = joblib

    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ModuleNotFoundError:
        dependencies["matplotlib"] = None
        dependencies["plt"] = None
    else:
        dependencies["matplotlib"] = matplotlib
        dependencies["plt"] = plt

    return dependencies, missing


def load_dataset() -> pd.DataFrame:
    """Load and validate the surrogate-ready dataset."""
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_PATH}")

    data = pd.read_csv(INPUT_PATH)
    required_columns = (
        ["design_id", "run_status", "processed_status", "use_for_surrogate"]
        + BASE_FEATURE_COLUMNS
        + OPTIONAL_FEATURE_COLUMNS
        + TARGET_COLUMNS
    )
    missing_columns = [column for column in required_columns if column not in data.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    numeric_columns = BASE_FEATURE_COLUMNS + OPTIONAL_FEATURE_COLUMNS + TARGET_COLUMNS
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    use_for_surrogate = data["use_for_surrogate"].astype(str).str.lower().eq("true")
    invalid_rows = data[
        ~data["run_status"].eq("success")
        | ~data["processed_status"].eq("processed_valid")
        | ~use_for_surrogate
        | data["compression_ratio"].ge(0.5)
        | data["compression_ratio"].le(0)
    ]
    if not invalid_rows.empty:
        raise ValueError(
            "Surrogate-ready dataset contains invalid or high-compression rows: "
            f"{invalid_rows['design_id'].tolist()}"
        )

    if len(data) < 8:
        raise ValueError("Dataset is too small for the requested train/test split.")
    return data


def select_feature_columns(data: pd.DataFrame) -> list[str]:
    """Select base features plus optional features that vary."""
    feature_columns = list(BASE_FEATURE_COLUMNS)
    for column in OPTIONAL_FEATURE_COLUMNS:
        if data[column].nunique(dropna=True) > 1:
            feature_columns.append(column)
    return feature_columns


def rmse_from_predictions(mean_squared_error: Any, y_true: pd.Series, y_pred: np.ndarray) -> float:
    """Compute RMSE in a way that works across scikit-learn versions."""
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def train_models(
    data: pd.DataFrame,
    feature_columns: list[str],
    dependencies: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, dict[str, Any]], dict[str, Any]]:
    """Train and evaluate demo surrogate models for each target."""
    train_test_split = dependencies["train_test_split"]
    LinearRegression = dependencies["LinearRegression"]
    RandomForestRegressor = dependencies["RandomForestRegressor"]
    r2_score = dependencies["r2_score"]
    mean_absolute_error = dependencies["mean_absolute_error"]
    mean_squared_error = dependencies["mean_squared_error"]

    train_indices, test_indices = train_test_split(
        data.index.to_numpy(),
        test_size=0.25,
        random_state=42,
    )
    train_data = data.loc[train_indices].copy()
    test_data = data.loc[test_indices].copy()
    x_train = train_data[feature_columns]
    x_test = test_data[feature_columns]

    metric_rows: list[dict[str, Any]] = []
    prediction_rows: list[dict[str, Any]] = []
    fitted_models: dict[str, dict[str, Any]] = {}
    best_models: dict[str, Any] = {}

    model_factories = {
        "LinearRegression": lambda: LinearRegression(),
        "RandomForestRegressor": lambda: RandomForestRegressor(
            n_estimators=300,
            random_state=42,
            min_samples_leaf=2,
        ),
    }

    for target in TARGET_COLUMNS:
        y_train = train_data[target]
        y_test = test_data[target]
        fitted_models[target] = {}
        target_metrics: list[dict[str, Any]] = []

        for model_type, factory in model_factories.items():
            model = factory()
            model.fit(x_train, y_train)
            fitted_models[target][model_type] = model

            test_predictions = model.predict(x_test)
            r2 = float(r2_score(y_test, test_predictions))
            mae = float(mean_absolute_error(y_test, test_predictions))
            rmse = rmse_from_predictions(mean_squared_error, y_test, test_predictions)

            metric_row = {
                "target": target,
                "model_type": model_type,
                "n_samples": len(data),
                "n_train": len(train_data),
                "n_test": len(test_data),
                "r2": r2,
                "mae": mae,
                "rmse": rmse,
                "feature_columns": ";".join(feature_columns),
                "selected_as_best": False,
                "notes": LIMITATION_TEXT,
            }
            metric_rows.append(metric_row)
            target_metrics.append(metric_row)

            for split_name, split_data, predictions in [
                ("train", train_data, model.predict(x_train)),
                ("test", test_data, test_predictions),
            ]:
                for (_, row), prediction in zip(split_data.iterrows(), predictions):
                    true_value = float(row[target])
                    absolute_error = abs(float(prediction) - true_value)
                    relative_error = (
                        np.nan
                        if true_value == 0
                        else 100.0 * absolute_error / abs(true_value)
                    )
                    prediction_rows.append(
                        {
                            "target": target,
                            "model_type": model_type,
                            "split": split_name,
                            "design_id": row["design_id"],
                            "true_value": true_value,
                            "predicted_value": float(prediction),
                            "absolute_error": absolute_error,
                            "relative_error_percent": relative_error,
                        }
                    )

        best_metric = min(target_metrics, key=lambda row: row["rmse"])
        best_metric["selected_as_best"] = True
        best_models[target] = fitted_models[target][best_metric["model_type"]]

    metrics = pd.DataFrame(metric_rows)
    predictions = pd.DataFrame(prediction_rows)
    split_info = {
        "train_indices": train_indices,
        "test_indices": test_indices,
        "n_train": len(train_data),
        "n_test": len(test_data),
    }
    return metrics, predictions, best_models, split_info


def save_best_models(
    best_models: dict[str, Any],
    feature_columns: list[str],
    dependencies: dict[str, Any],
) -> tuple[bool, list[Path]]:
    """Save best models if joblib is available."""
    joblib = dependencies.get("joblib")
    if joblib is None:
        return False, []

    saved_paths: list[Path] = []
    for target, model in best_models.items():
        path = MODEL_DIR / MODEL_FILE_NAMES[target]
        payload = {
            "target": target,
            "model": model,
            "feature_columns": feature_columns,
            "limitation": LIMITATION_TEXT,
        }
        joblib.dump(payload, path)
        saved_paths.append(path)
    return True, saved_paths


def create_candidate_grid(feature_columns: list[str]) -> pd.DataFrame:
    """Create the Step 5G inverse-design candidate grid."""
    rows: list[dict[str, float]] = []
    for e_kpa, thickness_um, pressure_kpa in product(
        [50, 75, 100, 150, 250, 500, 750, 1000],
        [100, 150, 200, 300, 400, 500],
        [1, 5, 10, 25, 50, 75, 100],
    ):
        rows.append(
            {
                "E_kPa": float(e_kpa),
                "thickness_um": float(thickness_um),
                "pressure_kPa": float(pressure_kpa),
                "poisson_ratio": 0.45,
                "dielectric_constant": 2.5,
            }
        )
    candidates = pd.DataFrame(rows)
    output_columns: list[str] = []
    for column in feature_columns + OPTIONAL_FEATURE_COLUMNS:
        if column not in output_columns:
            output_columns.append(column)
    return candidates[output_columns].drop_duplicates()


def recommendation_note(row: pd.Series) -> str:
    """Create a short recommendation note for one candidate."""
    compression = row["predicted_compression_ratio"]
    if compression >= 0.4:
        return "high response but close to compression limit; requires COMSOL verification"
    if compression <= 0.15:
        return "conservative compression regime; requires COMSOL verification"
    return "high sensitivity with acceptable compression; requires COMSOL verification"


def run_inverse_design(
    best_models: dict[str, Any],
    feature_columns: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame, int, int]:
    """Predict candidate performance and rank inverse-design suggestions."""
    candidates = create_candidate_grid(feature_columns)
    grid_size = len(candidates)
    x_candidates = candidates[feature_columns]

    ranked = candidates.copy()
    ranked["predicted_compression_ratio"] = best_models["compression_ratio"].predict(x_candidates)
    ranked["predicted_capacitance_change_percent"] = best_models[
        "capacitance_change_percent"
    ].predict(x_candidates)
    ranked["predicted_sensitivity_percent_per_kPa"] = best_models[
        "sensitivity_percent_per_kPa"
    ].predict(x_candidates)

    valid = ranked[
        ranked["predicted_compression_ratio"].lt(0.5)
        & ranked["predicted_compression_ratio"].gt(0)
        & ranked["predicted_capacitance_change_percent"].gt(0)
        & ranked["predicted_sensitivity_percent_per_kPa"].gt(0)
    ].copy()

    sensitivity = valid["predicted_sensitivity_percent_per_kPa"]
    if sensitivity.max() == sensitivity.min():
        valid["normalized_sensitivity"] = 1.0
    else:
        valid["normalized_sensitivity"] = (
            (sensitivity - sensitivity.min()) / (sensitivity.max() - sensitivity.min())
        )
    valid["compression_penalty"] = valid["predicted_compression_ratio"] / 0.5
    valid["design_score"] = valid["normalized_sensitivity"] - 0.5 * valid["compression_penalty"]
    valid = valid.sort_values("design_score", ascending=False).reset_index(drop=True)
    valid["rank"] = np.arange(1, len(valid) + 1)
    valid["recommendation_note"] = valid.apply(recommendation_note, axis=1)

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
        "design_score",
        "recommendation_note",
    ]
    valid = valid[output_columns]
    return valid, valid.head(10).copy(), grid_size, len(valid)


def create_optional_figures(
    predictions: pd.DataFrame,
    top_recommendations: pd.DataFrame,
    metrics: pd.DataFrame,
    dependencies: dict[str, Any],
) -> tuple[bool, list[Path]]:
    """Create simple optional figures if matplotlib is available."""
    plt = dependencies.get("plt")
    if plt is None:
        return False, []

    best_pairs = metrics[metrics["selected_as_best"]].set_index("target")["model_type"].to_dict()
    fig, axes = plt.subplots(1, len(TARGET_COLUMNS), figsize=(13.5, 4))
    for ax, target in zip(axes, TARGET_COLUMNS):
        model_type = best_pairs[target]
        subset = predictions[
            predictions["target"].eq(target)
            & predictions["model_type"].eq(model_type)
            & predictions["split"].eq("test")
        ]
        ax.scatter(subset["true_value"], subset["predicted_value"], s=45, edgecolor="black")
        min_value = min(subset["true_value"].min(), subset["predicted_value"].min())
        max_value = max(subset["true_value"].max(), subset["predicted_value"].max())
        ax.plot([min_value, max_value], [min_value, max_value], "--", color="#555555")
        ax.set_title(target)
        ax.set_xlabel("True value")
        ax.set_ylabel("Predicted value")
        ax.grid(True, alpha=0.3)
    fig.suptitle("Step 5G Best-Model Test Parity", fontweight="bold")
    fig.tight_layout()
    fig.savefig(PARITY_FIGURE_PATH, dpi=220, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.8))
    labels = [
        f"#{int(row.rank)} E={row.E_kPa:g}, d={row.thickness_um:g}, P={row.pressure_kPa:g}"
        for row in top_recommendations.itertuples()
    ]
    ax.barh(labels[::-1], top_recommendations["design_score"].iloc[::-1], color="#2c7fb8")
    ax.set_xlabel("Design score")
    ax.set_title("Step 5G Top Surrogate-Suggested Candidates", fontweight="bold")
    ax.grid(True, axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(INVERSE_FIGURE_PATH, dpi=220, bbox_inches="tight")
    plt.close(fig)

    return True, [PARITY_FIGURE_PATH, INVERSE_FIGURE_PATH]


def markdown_table(data: pd.DataFrame, max_rows: int | None = None) -> list[str]:
    """Convert a dataframe to a simple markdown table."""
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


def write_blocked_report(missing: list[str], input_rows: int | str) -> None:
    """Write a report when required ML dependencies are unavailable."""
    ensure_output_dirs()
    report = [
        "# Step 5G: Initial Surrogate Model and Inverse Design Report",
        "",
        "## Date/time",
        "",
        f"- Attempted at: `{now_string()}`",
        "",
        "## Input dataset",
        "",
        f"- Path: `{INPUT_PATH}`",
        f"- Rows detected: `{input_rows}`",
        "",
        "## Status",
        "",
        "- Step 5G did not train models because scikit-learn is not available.",
        f"- Missing dependency: `{', '.join(missing)}`",
        "- Install dependencies with `pip install -r requirements.txt`, then rerun `python run_step5g_surrogate_inverse_design.py`.",
        "",
        "## Safeguards",
        "",
        "- No COMSOL rerun was performed.",
        "- No fake simulation data was generated.",
        "- Invalid/high-compression rows were not used for training.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report), encoding="utf-8")


def write_success_report(
    data: pd.DataFrame,
    feature_columns: list[str],
    metrics: pd.DataFrame,
    saved_model_paths: list[Path],
    model_files_saved: bool,
    grid_size: int,
    valid_candidate_count: int,
    top_recommendations: pd.DataFrame,
    figures_created: bool,
    figure_paths: list[Path],
) -> None:
    """Write the main Step 5G report."""
    best_metrics = metrics[metrics["selected_as_best"]][["target", "model_type", "rmse", "mae", "r2"]]
    report = [
        "# Step 5G: Initial Surrogate Model and Inverse Design Report",
        "",
        "## Date/time",
        "",
        f"- Generated at: `{now_string()}`",
        "",
        "## Input dataset",
        "",
        f"- Path: `{INPUT_PATH}`",
        f"- Number of samples: `{len(data)}`",
        "",
        "## Features and targets",
        "",
        f"- Feature columns: `{', '.join(feature_columns)}`",
        f"- Target columns: `{', '.join(TARGET_COLUMNS)}`",
        "- Train/test split: `test_size=0.25`, `random_state=42`",
        "- Model types trained: `LinearRegression`, `RandomForestRegressor`",
        "",
        "## Metrics summary",
        "",
        *markdown_table(metrics[["target", "model_type", "r2", "mae", "rmse", "selected_as_best"]]),
        "",
        "## Best model selected for each target",
        "",
        *markdown_table(best_metrics),
        "",
        "## Saved model files",
        "",
        f"- Model files saved with joblib: `{model_files_saved}`",
        *[f"- `{path}`" for path in saved_model_paths],
        "",
        "## Inverse design demo",
        "",
        f"- Candidate grid size: `{grid_size}`",
        f"- Valid candidates after surrogate filtering: `{valid_candidate_count}`",
        "- Warning: These are surrogate-suggested candidate designs and require COMSOL verification before being treated as physical results.",
        "",
        "## Top 10 inverse design recommendations",
        "",
        *markdown_table(top_recommendations, max_rows=10),
        "",
        "## Optional figures",
        "",
        f"- Matplotlib figures created: `{figures_created}`",
        *[f"- `{path}`" for path in figure_paths],
        "",
        "## Important limitations",
        "",
        f"- {LIMITATION_TEXT}",
        "- The dataset is small.",
        "- Poisson ratio and dielectric constant are fixed in this first surrogate-ready dataset.",
        "- Surrogate predictions are not physical verification.",
        "- Recommended designs require follow-up COMSOL validation.",
        "",
        "## Safeguards",
        "",
        "- No COMSOL rerun was performed.",
        "- No fake simulation data was generated.",
        "- Invalid/high-compression rows were excluded from training.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report), encoding="utf-8")


def main() -> None:
    """Run Step 5G surrogate training and inverse design."""
    ensure_output_dirs()
    try:
        input_rows: int | str = len(pd.read_csv(INPUT_PATH)) if INPUT_PATH.exists() else "input missing"
    except Exception as exc:  # noqa: BLE001 - report local read issues clearly.
        input_rows = f"not available; {exc}"

    dependencies, missing = try_import_ml_dependencies()
    if missing:
        write_blocked_report(missing, input_rows)
        print("Step 5G blocked: scikit-learn is required.")
        print("Install dependencies with: pip install -r requirements.txt")
        print(f"Report: {REPORT_PATH}")
        return

    data = load_dataset()
    feature_columns = select_feature_columns(data)
    metrics, predictions, best_models, _split_info = train_models(data, feature_columns, dependencies)
    metrics.to_csv(METRICS_PATH, index=False)
    predictions.to_csv(PREDICTIONS_PATH, index=False)

    model_files_saved, saved_model_paths = save_best_models(best_models, feature_columns, dependencies)
    candidates, top_recommendations, grid_size, valid_candidate_count = run_inverse_design(
        best_models, feature_columns
    )
    candidates.to_csv(CANDIDATES_PATH, index=False)
    top_recommendations.to_csv(TOP_RECOMMENDATIONS_PATH, index=False)

    figures_created, figure_paths = create_optional_figures(
        predictions, top_recommendations, metrics, dependencies
    )
    write_success_report(
        data=data,
        feature_columns=feature_columns,
        metrics=metrics,
        saved_model_paths=saved_model_paths,
        model_files_saved=model_files_saved,
        grid_size=grid_size,
        valid_candidate_count=valid_candidate_count,
        top_recommendations=top_recommendations,
        figures_created=figures_created,
        figure_paths=figure_paths,
    )

    print(f"Input samples: {len(data)}")
    print(f"Feature columns: {feature_columns}")
    print(f"Metrics: {METRICS_PATH}")
    print(f"Predictions preview: {PREDICTIONS_PATH}")
    print(f"Inverse design candidates: {CANDIDATES_PATH}")
    print(f"Top recommendations: {TOP_RECOMMENDATIONS_PATH}")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
