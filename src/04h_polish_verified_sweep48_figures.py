"""Create polished Step 4H figures from verified Sweep48 processed data."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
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
REPORT_PATH = (
    PROJECT_ROOT
    / "outputs"
    / "reports"
    / "step4h_polished_visualization_report.md"
)

FIGURE_PATHS = {
    "compression": FIGURE_DIR / "polished_compression_vs_pressure.png",
    "capacitance": FIGURE_DIR / "polished_capacitance_change_vs_pressure.png",
    "sensitivity": FIGURE_DIR / "polished_sensitivity_heatmap.png",
    "validity": FIGURE_DIR / "polished_validity_map.png",
    "summary": FIGURE_DIR / "polished_design_space_summary.png",
}

NUMERIC_COLUMNS = [
    "E_kPa",
    "thickness_um",
    "pressure_kPa",
    "compression_ratio",
    "capacitance_change_percent",
    "sensitivity_percent_per_kPa",
]

E_COLORS = {
    50.0: "#1b9e77",
    100.0: "#d95f02",
    500.0: "#7570b3",
    1000.0: "#e7298a",
}
STATUS_COLORS = {
    "processed_valid": "#2c7fb8",
    "high_compression_excluded": "#fdae61",
    "invalid_geometry": "#d7191c",
}
THICKNESS_MARKERS = {
    100.0: "o",
    300.0: "s",
    500.0: "^",
}


def configure_matplotlib() -> None:
    """Use a clean, readable style suitable for GitHub README figures."""
    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "savefig.dpi": 220,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "legend.fontsize": 8,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linewidth": 0.8,
            "lines.linewidth": 2.0,
        }
    )


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load Step 3G processed and surrogate-ready datasets."""
    if not PROCESSED_INPUT_PATH.exists():
        raise FileNotFoundError(f"Processed input not found: {PROCESSED_INPUT_PATH}")
    if not SURROGATE_INPUT_PATH.exists():
        raise FileNotFoundError(f"Surrogate-ready input not found: {SURROGATE_INPUT_PATH}")

    processed = pd.read_csv(PROCESSED_INPUT_PATH)
    surrogate = pd.read_csv(SURROGATE_INPUT_PATH)
    for frame in (processed, surrogate):
        for column in NUMERIC_COLUMNS:
            if column in frame.columns:
                frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return processed, surrogate


def _sorted_values(frame: pd.DataFrame, column: str) -> list[float]:
    return sorted(frame[column].dropna().unique().tolist())


def plot_compression_vs_pressure(surrogate: pd.DataFrame) -> None:
    """Create a faceted compression-ratio plot by thickness."""
    thicknesses = _sorted_values(surrogate, "thickness_um")
    fig, axes = plt.subplots(1, len(thicknesses), figsize=(13.5, 4.2), sharey=True)
    if len(thicknesses) == 1:
        axes = [axes]

    for ax, thickness in zip(axes, thicknesses):
        subset = surrogate[surrogate["thickness_um"].eq(thickness)]
        for e_kpa, group in subset.groupby("E_kPa"):
            group = group.sort_values("pressure_kPa")
            ax.plot(
                group["pressure_kPa"],
                group["compression_ratio"],
                marker="o",
                color=E_COLORS.get(float(e_kpa), None),
                label=f"{e_kpa:g} kPa",
            )
        ax.set_xscale("log")
        ax.set_title(f"Thickness = {thickness:g} um")
        ax.set_xlabel("Pressure (kPa, log scale)")
        ax.axhline(0.5, color="#555555", linestyle="--", linewidth=1.0, alpha=0.7)
        ax.text(0.02, 0.92, "validity limit = 0.5", transform=ax.transAxes, fontsize=8)
    axes[0].set_ylabel("Compression ratio")
    axes[-1].legend(title="E", loc="best", frameon=True)
    fig.suptitle("Compression Ratio vs Pressure", fontweight="bold", y=1.03)
    fig.tight_layout()
    fig.savefig(FIGURE_PATHS["compression"], bbox_inches="tight")
    plt.close(fig)


def plot_capacitance_change_vs_pressure(surrogate: pd.DataFrame) -> None:
    """Create a faceted capacitance-change plot by thickness."""
    thicknesses = _sorted_values(surrogate, "thickness_um")
    fig, axes = plt.subplots(1, len(thicknesses), figsize=(13.5, 4.2), sharey=False)
    if len(thicknesses) == 1:
        axes = [axes]

    for ax, thickness in zip(axes, thicknesses):
        subset = surrogate[surrogate["thickness_um"].eq(thickness)]
        for e_kpa, group in subset.groupby("E_kPa"):
            group = group.sort_values("pressure_kPa")
            ax.plot(
                group["pressure_kPa"],
                group["capacitance_change_percent"],
                marker="o",
                color=E_COLORS.get(float(e_kpa), None),
                label=f"{e_kpa:g} kPa",
            )
        ax.set_xscale("log")
        ax.set_title(f"Thickness = {thickness:g} um")
        ax.set_xlabel("Pressure (kPa, log scale)")
    axes[0].set_ylabel("Capacitance change (%)")
    axes[-1].legend(title="E", loc="best", frameon=True)
    fig.suptitle("Capacitance Change vs Pressure", fontweight="bold", y=1.03)
    fig.tight_layout()
    fig.savefig(FIGURE_PATHS["capacitance"], bbox_inches="tight")
    plt.close(fig)


def plot_sensitivity_heatmap(surrogate: pd.DataFrame) -> None:
    """Create an annotated mean sensitivity heatmap."""
    pivot = surrogate.pivot_table(
        index="E_kPa",
        columns="pressure_kPa",
        values="sensitivity_percent_per_kPa",
        aggfunc="mean",
    ).sort_index()
    pivot = pivot.reindex(sorted(pivot.columns), axis=1)

    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    image = ax.imshow(pivot.values, aspect="auto", cmap="viridis")
    ax.set_xticks(np.arange(pivot.shape[1]), labels=[f"{v:g}" for v in pivot.columns])
    ax.set_yticks(np.arange(pivot.shape[0]), labels=[f"{v:g}" for v in pivot.index])
    ax.set_xlabel("Pressure (kPa)")
    ax.set_ylabel("Young's modulus E (kPa)")
    ax.set_title("Mean Sensitivity (%/kPa)", fontweight="bold")
    ax.grid(False)

    for row_idx in range(pivot.shape[0]):
        for col_idx in range(pivot.shape[1]):
            value = pivot.iloc[row_idx, col_idx]
            if pd.isna(value):
                label = "NA"
            else:
                label = f"{value:.2f}"
            ax.text(col_idx, row_idx, label, ha="center", va="center", color="white")

    cbar = fig.colorbar(image, ax=ax, shrink=0.9)
    cbar.set_label("Sensitivity (%/kPa)")
    fig.tight_layout()
    fig.savefig(FIGURE_PATHS["sensitivity"], bbox_inches="tight")
    plt.close(fig)


def plot_validity_map(processed: pd.DataFrame) -> None:
    """Create a clear validity map for all processed rows."""
    fig, ax = plt.subplots(figsize=(8.5, 5.8))
    thickness_offsets = {
        thickness: offset
        for thickness, offset in zip(
            _sorted_values(processed, "thickness_um"),
            np.linspace(-2.0, 2.0, processed["thickness_um"].nunique()),
        )
    }

    for status, status_subset in processed.groupby("processed_status"):
        for thickness, group in status_subset.groupby("thickness_um"):
            x_values = group["pressure_kPa"] + thickness_offsets.get(thickness, 0.0)
            ax.scatter(
                x_values,
                group["E_kPa"],
                s=85,
                marker=THICKNESS_MARKERS.get(float(thickness), "o"),
                color=STATUS_COLORS.get(status, "#777777"),
                edgecolor="black",
                linewidth=0.6,
                alpha=0.9,
            )

    ax.set_yscale("log")
    ax.set_xticks(_sorted_values(processed, "pressure_kPa"))
    ax.set_xlabel("Pressure (kPa), slight horizontal offset by thickness")
    ax.set_ylabel("Young's modulus E (kPa, log scale)")
    ax.set_title("Validity Map of Verified 48-Case Sweep", fontweight="bold")

    status_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="",
            color="w",
            markerfacecolor=color,
            markeredgecolor="black",
            label=status,
            markersize=8,
        )
        for status, color in STATUS_COLORS.items()
    ]
    thickness_handles = [
        Line2D(
            [0],
            [0],
            marker=marker,
            linestyle="",
            color="w",
            markerfacecolor="#bdbdbd",
            markeredgecolor="black",
            label=f"{thickness:g} um",
            markersize=8,
        )
        for thickness, marker in THICKNESS_MARKERS.items()
    ]
    status_legend = ax.legend(handles=status_handles, title="Processed status", loc="upper right")
    ax.add_artist(status_legend)
    ax.legend(handles=thickness_handles, title="Thickness", loc="lower left")
    fig.tight_layout()
    fig.savefig(FIGURE_PATHS["validity"], bbox_inches="tight")
    plt.close(fig)


def plot_design_space_summary(processed: pd.DataFrame, surrogate: pd.DataFrame) -> None:
    """Create a compact summary chart for case counts and status counts."""
    excluded_rows = len(processed) - len(surrogate)
    overview = pd.Series(
        {
            "Total cases": len(processed),
            "Surrogate-ready": len(surrogate),
            "Excluded": excluded_rows,
        }
    )
    status_counts = processed["processed_status"].value_counts().reindex(
        ["processed_valid", "high_compression_excluded", "invalid_geometry"], fill_value=0
    )

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    axes[0].bar(overview.index, overview.values, color=["#6baed6", "#31a354", "#fd8d3c"])
    axes[0].set_title("Dataset Summary")
    axes[0].set_ylabel("Number of cases")
    axes[0].set_ylim(0, max(overview.values) * 1.2)
    for index, value in enumerate(overview.values):
        axes[0].text(index, value + 0.8, str(int(value)), ha="center", fontweight="bold")

    status_colors = [STATUS_COLORS.get(status, "#777777") for status in status_counts.index]
    axes[1].bar(status_counts.index, status_counts.values, color=status_colors)
    axes[1].set_title("Processed Status Counts")
    axes[1].set_ylabel("Number of cases")
    axes[1].tick_params(axis="x", rotation=25)
    axes[1].set_ylim(0, max(status_counts.max(), 1) * 1.2)
    for index, value in enumerate(status_counts.values):
        axes[1].text(index, value + 0.4, str(int(value)), ha="center", fontweight="bold")

    fig.suptitle("Verified Sweep48 Design Space Summary", fontweight="bold", y=1.03)
    fig.tight_layout()
    fig.savefig(FIGURE_PATHS["summary"], bbox_inches="tight")
    plt.close(fig)


def create_figures(processed: pd.DataFrame, surrogate: pd.DataFrame) -> None:
    """Create all Step 4H polished figures."""
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    plot_compression_vs_pressure(surrogate)
    plot_capacitance_change_vs_pressure(surrogate)
    plot_sensitivity_heatmap(surrogate)
    plot_validity_map(processed)
    plot_design_space_summary(processed, surrogate)


def write_report(processed: pd.DataFrame, surrogate: pd.DataFrame) -> None:
    """Write the Step 4H polished visualization report."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    checked_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")
    excluded_rows = len(processed) - len(surrogate)

    report = [
        "# Step 4H: Polished Verified Sweep48 Visualization Report",
        "",
        "## Date/time",
        "",
        f"- Generated at: `{checked_at}`",
        "",
        "## Inputs",
        "",
        f"- Processed input file: `{PROCESSED_INPUT_PATH}`",
        f"- Surrogate-ready input file: `{SURROGATE_INPUT_PATH}`",
        "",
        "## Matplotlib availability",
        "",
        f"- Matplotlib version: `{matplotlib.__version__}`",
        "",
        "## Counts",
        "",
        f"- Number of processed rows: `{len(processed)}`",
        f"- Number of surrogate-ready rows: `{len(surrogate)}`",
        f"- Number of excluded rows: `{excluded_rows}`",
        "",
        "## Figure paths",
        "",
        *[f"- `{path}`" for path in FIGURE_PATHS.values()],
        "",
        "## Figure interpretation",
        "",
        "- `polished_compression_vs_pressure.png`: higher pressure increases compression; lower modulus gives stronger deformation.",
        "- `polished_capacitance_change_vs_pressure.png`: capacitance change rises as the dielectric layer compresses.",
        "- `polished_sensitivity_heatmap.png`: softer materials and lower pressures tend to produce higher percent-per-kPa sensitivity within the valid subset.",
        "- `polished_validity_map.png`: excluded cases cluster in soft, high-pressure regions.",
        "- `polished_design_space_summary.png`: 48 total cases were processed, with 43 retained for surrogate modeling and 5 excluded.",
        "",
        "## Notes",
        "",
        "- Figures use only Step 3G processed outputs.",
        "- No COMSOL rerun and no machine learning training were performed.",
        "- No fake data was generated.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report), encoding="utf-8")


def main() -> None:
    """Run Step 4H polished visualization generation."""
    configure_matplotlib()
    processed, surrogate = load_inputs()
    create_figures(processed, surrogate)
    write_report(processed, surrogate)

    print(f"Processed rows: {len(processed)}")
    print(f"Surrogate-ready rows: {len(surrogate)}")
    print(f"Excluded rows: {len(processed) - len(surrogate)}")
    print(f"Matplotlib version: {matplotlib.__version__}")
    for path in FIGURE_PATHS.values():
        print(f"Figure: {path}")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
