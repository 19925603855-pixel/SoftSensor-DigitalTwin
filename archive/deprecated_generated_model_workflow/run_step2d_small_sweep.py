"""Run and parse the Step 2D corrected COMSOL Java API small sweep."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
import platform
import subprocess


PROJECT_ROOT = Path(__file__).resolve().parent
COMSOL_BATCH_EXE = Path(r"C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe")
COMSOL_COMPILE_EXE = Path(r"C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe")
JAVA_MODEL_PATH = PROJECT_ROOT / "scripts" / "comsol_api" / "SoftSensorSmallSweep.java"
BATCH_SCRIPT_PATH = PROJECT_ROOT / "scripts" / "comsol_api" / "run_step2d_small_sweep.bat"
STDOUT_PATH = PROJECT_ROOT / "outputs" / "reports" / "step2d_small_sweep_stdout.txt"
STDERR_PATH = PROJECT_ROOT / "outputs" / "reports" / "step2d_small_sweep_stderr.txt"
REPORT_PATH = PROJECT_ROOT / "outputs" / "reports" / "step2d_small_sweep_report.md"
RESULT_CSV_PATH = PROJECT_ROOT / "data" / "simulation_raw" / "small_sweep_results.csv"
REPRESENTATIVE_MODEL_PATH = (
    PROJECT_ROOT / "comsol" / "generated_small_sweep_representative.mph"
)
BATCH_SAVED_MODEL_PATH = (
    PROJECT_ROOT / "comsol" / "generated_small_sweep_representative_Model.mph"
)
BATCH_SAVED_MODEL_CANDIDATES = [
    BATCH_SAVED_MODEL_PATH,
    PROJECT_ROOT / "comsol" / "generated_small_sweep_representative_step2d_case_1.mph",
]
TRANSIENT_BATCH_PATHS = [
    PROJECT_ROOT / "comsol" / "generated_small_sweep_representative.mph.status",
    PROJECT_ROOT / "comsol" / "generated_small_sweep_representative.mph.recovery",
]
EXECUTION_TIMEOUT_SECONDS = 900
EXPECTED_CASES = 8
CSV_COLUMNS = [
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
]


def read_log_text(path: Path) -> str:
    """Decode COMSOL output generated under either UTF-8 or Windows Chinese locale."""
    if not path.exists():
        return ""
    raw_content = path.read_bytes()
    for encoding in ("utf-8", "gb18030"):
        try:
            return raw_content.decode(encoding).replace("\r\n", "\n")
        except UnicodeDecodeError:
            continue
    return raw_content.decode("utf-8", errors="replace").replace("\r\n", "\n")


def read_excerpt(path: Path, max_characters: int = 3500) -> str:
    """Read a log excerpt for the markdown report."""
    content = read_log_text(path).strip()
    if not content:
        return "(no output)"
    relevant_patterns = [
        "Step 2D corrected COMSOL Java API small sweep",
        "COMSOL batch executable:",
        "COMSOL compiler executable:",
        "Java source:",
        "Compiler return code:",
        "Command:",
        "Running Step 2D",
        "Exactly 8 fixed demo cases",
        "Solving D2D_",
        "STEP2D_RESULT,",
        "Representative model selected",
        "Step 2D corrected small sweep completed.",
        "COMSOL batch return code:",
    ]
    relevant_lines = [
        line
        for line in content.splitlines()
        if any(pattern in line for pattern in relevant_patterns)
    ]
    if relevant_lines:
        content = "\n".join(relevant_lines)
    if len(content) > max_characters:
        return f"{content[:max_characters]}\n... [excerpt truncated]"
    return content


def parse_results(stdout_text: str) -> list[dict[str, str]]:
    """Parse machine-readable STEP2D_RESULT lines from COMSOL stdout."""
    rows: list[dict[str, str]] = []
    for line in stdout_text.splitlines():
        if not line.startswith("STEP2D_RESULT,"):
            continue
        parts = next(csv.reader([line]))
        values = parts[1:]
        if len(values) < len(CSV_COLUMNS):
            values.extend([""] * (len(CSV_COLUMNS) - len(values)))
        if len(values) > len(CSV_COLUMNS):
            values = values[: len(CSV_COLUMNS) - 1] + [",".join(values[len(CSV_COLUMNS) - 1 :])]
        rows.append(dict(zip(CSV_COLUMNS, values)))
    return rows


def write_results_csv(rows: list[dict[str, str]]) -> None:
    """Write parsed COMSOL-evaluated results into the Step 2D raw-data CSV."""
    RESULT_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RESULT_CSV_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def promote_representative_model(result_rows: list[dict[str, str]]) -> bool:
    """Promote COMSOL's batch-saved representative model when the sweep produced results."""
    candidate = next((path for path in BATCH_SAVED_MODEL_CANDIDATES if path.exists()), None)
    if not result_rows or candidate is None:
        return REPRESENTATIVE_MODEL_PATH.exists()
    if REPRESENTATIVE_MODEL_PATH.exists():
        candidate.unlink()
        return True
    candidate.replace(REPRESENTATIVE_MODEL_PATH)
    return REPRESENTATIVE_MODEL_PATH.exists()


def clean_transient_batch_files() -> None:
    """Remove only transient status/recovery files created by COMSOL batch."""
    for transient_path in TRANSIENT_BATCH_PATHS:
        if transient_path.exists():
            transient_path.unlink()


def write_report(
    command: str,
    return_code: int | None,
    stdout_excerpt: str,
    stderr_excerpt: str,
    rows: list[dict[str, str]],
    representative_model_exists: bool,
    attempted_at: str | None = None,
) -> None:
    """Write the Step 2D execution report."""
    attempted = len(rows)
    successful = sum(row["run_status"] == "success" for row in rows)
    failed = sum(row["run_status"] == "failed" for row in rows)
    checked_at = attempted_at or datetime.now().astimezone().strftime(
        "%Y-%m-%d %H:%M:%S (UTC%z)"
    )

    lines = [
        "# Step 2D: Corrected COMSOL Java API Small Sweep Report",
        "",
        "## Date/time",
        "",
        f"- Attempted at: `{checked_at}`",
        "",
        "## COMSOL paths",
        "",
        f"- COMSOL batch executable: `{COMSOL_BATCH_EXE}`",
        f"- COMSOL compiler executable: `{COMSOL_COMPILE_EXE}`",
        f"- Java source: `{JAVA_MODEL_PATH}`",
        f"- Batch executable exists: `{'Yes' if COMSOL_BATCH_EXE.exists() else 'No'}`",
        f"- Compiler executable exists: `{'Yes' if COMSOL_COMPILE_EXE.exists() else 'No'}`",
        f"- Java source exists: `{'Yes' if JAVA_MODEL_PATH.exists() else 'No'}`",
        "",
        "## Execution",
        "",
        f"- Operating system: `{platform.system()} {platform.release()}`",
        f"- Command attempted: `{command}`",
        f"- Return code: `{return_code}`",
        f"- Number of cases attempted: `{attempted}`",
        f"- Number of successful cases: `{successful}`",
        f"- Number of failed cases: `{failed}`",
        f"- Output CSV path: `{RESULT_CSV_PATH}`",
        f"- Representative model exists: `{'Yes' if representative_model_exists else 'No'}`",
        f"- Representative model path: `{REPRESENTATIVE_MODEL_PATH}`",
        "",
        "## Boundary correction note",
        "",
        "Manual inspection after Step 2C found that a previous load assignment targeted a side boundary. "
        "Step 2D uses the verified rectangle boundary mapping documented in the Java source: "
        "bottom long edge fixed, top long edge loaded downward, and left/right side edges free.",
        "",
        "## Stdout excerpt",
        "",
        "```text",
        stdout_excerpt,
        "```",
        "",
        "## Stderr excerpt",
        "",
        "```text",
        stderr_excerpt,
        "```",
        "",
        "## Important note",
        "",
        "This is an 8-case COMSOL automation test, not a validated full sweep. "
        "The results should be used to inspect automation behavior and model setup only. "
        "No machine learning model was trained and no final plots were generated.",
        "",
        "## Recommended next step",
        "",
        "Open `comsol/generated_small_sweep_representative.mph` in COMSOL Desktop to visually verify "
        "the corrected boundary conditions. After that visual validation, process "
        "`data/simulation_raw/small_sweep_results.csv` in Python and compute capacitance change.",
        "",
    ]
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    """Run Step 2D and print the requested validation summary."""
    command = str(BATCH_SCRIPT_PATH)
    return_code: int | None = None
    launcher_output = ""

    if not COMSOL_BATCH_EXE.exists():
        launcher_output = f"COMSOL batch executable not found: {COMSOL_BATCH_EXE}"
    elif not COMSOL_COMPILE_EXE.exists():
        launcher_output = f"COMSOL compiler executable not found: {COMSOL_COMPILE_EXE}"
    elif not JAVA_MODEL_PATH.exists():
        launcher_output = f"Java source not found: {JAVA_MODEL_PATH}"
    else:
        try:
            completed = subprocess.run(
                ["cmd", "/c", str(BATCH_SCRIPT_PATH)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=EXECUTION_TIMEOUT_SECONDS,
                check=False,
            )
            return_code = completed.returncode
            launcher_output = "\n".join(
                text for text in [completed.stdout.strip(), completed.stderr.strip()] if text
            )
        except subprocess.TimeoutExpired:
            launcher_output = (
                f"Execution exceeded {EXECUTION_TIMEOUT_SECONDS} seconds and was stopped."
            )

    stdout_text = read_log_text(STDOUT_PATH)
    stderr_text = read_log_text(STDERR_PATH)
    rows = parse_results(stdout_text)
    if rows:
        write_results_csv(rows)
    representative_model_exists = promote_representative_model(rows)
    clean_transient_batch_files()

    stderr_excerpt = read_excerpt(STDERR_PATH)
    if launcher_output:
        stderr_excerpt = f"{stderr_excerpt}\n\nLauncher output:\n{launcher_output}".strip()
    write_report(
        command,
        return_code,
        read_excerpt(STDOUT_PATH),
        stderr_excerpt,
        rows,
        representative_model_exists,
    )

    successful = sum(row["run_status"] == "success" for row in rows)
    failed = sum(row["run_status"] == "failed" for row in rows)

    print(f"COMSOL batch executable exists: {'Yes' if COMSOL_BATCH_EXE.exists() else 'No'}")
    print(f"COMSOL compiler executable exists: {'Yes' if COMSOL_COMPILE_EXE.exists() else 'No'}")
    print(f"Java source exists: {'Yes' if JAVA_MODEL_PATH.exists() else 'No'}")
    print(f"Command attempted: {command}")
    print(f"Return code: {return_code}")
    print(f"Cases attempted: {len(rows)}")
    print(f"Successful cases: {successful}")
    print(f"Failed cases: {failed}")
    print(f"Output CSV path: {RESULT_CSV_PATH}")
    print(f"Step 2D report path: {REPORT_PATH}")
    print(f"Representative model exists: {'Yes' if representative_model_exists else 'No'}")


if __name__ == "__main__":
    main()
