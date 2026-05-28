"""Launch one minimal COMSOL Java API model attempt and record its outcome."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import platform
import re
import subprocess


PROJECT_ROOT = Path(__file__).resolve().parent
COMSOL_BATCH_EXE = Path(r"C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe")
COMSOL_COMPILE_EXE = Path(r"C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe")
JAVA_MODEL_PATH = PROJECT_ROOT / "scripts" / "comsol_api" / "SoftSensorSingleCase.java"
BATCH_SCRIPT_PATH = PROJECT_ROOT / "scripts" / "comsol_api" / "run_step2c_single_case.bat"
STDOUT_PATH = PROJECT_ROOT / "outputs" / "reports" / "step2c_single_case_stdout.txt"
STDERR_PATH = PROJECT_ROOT / "outputs" / "reports" / "step2c_single_case_stderr.txt"
REPORT_PATH = PROJECT_ROOT / "outputs" / "reports" / "step2c_single_case_report.md"
GENERATED_MODEL_PATH = PROJECT_ROOT / "comsol" / "generated_single_case_model.mph"
BATCH_SAVED_MODEL_PATH = PROJECT_ROOT / "comsol" / "generated_single_case_model_Model.mph"
RESULT_CSV_PATH = PROJECT_ROOT / "data" / "simulation_raw" / "single_case_results.csv"
TRANSIENT_BATCH_PATHS = [
    PROJECT_ROOT / "comsol" / "generated_single_case_model.mph.status",
    PROJECT_ROOT / "comsol" / "generated_single_case_model.mph.recovery",
]
EXECUTION_TIMEOUT_SECONDS = 600
RESULT_MARKER = re.compile(
    r"^STEP2C_RESULT,([+-]?[0-9.eE+-]+),([+-]?[0-9.eE+-]+),([+-]?[0-9.eE+-]+)$",
    re.MULTILINE,
)


def read_excerpt(path: Path, max_characters: int = 3000) -> str:
    """Read an execution log excerpt without failing when a log is absent."""
    if not path.exists():
        return "(log file was not created)"
    content = read_log_text(path).strip()
    if not content:
        return "(no output)"
    if len(content) > max_characters:
        return f"{content[:max_characters]}\n... [excerpt truncated]"
    return content


def read_log_text(path: Path) -> str:
    """Decode COMSOL output generated under either UTF-8 or Windows Chinese locale."""
    raw_content = path.read_bytes()
    for encoding in ("gb18030", "utf-8"):
        try:
            return raw_content.decode(encoding).replace("\r\n", "\n")
        except UnicodeDecodeError:
            continue
    return raw_content.decode("utf-8", errors="replace").replace("\r\n", "\n")


def write_real_result_csv(stdout_text: str, model_created_this_run: bool) -> bool:
    """Write a CSV only when COMSOL printed evaluated result values."""
    match = RESULT_MARKER.search(stdout_text)
    if not match or not model_created_this_run:
        return False
    max_displacement_um, compression_um, max_stress_kpa = match.groups()
    lines = [
        "case_id,E_kPa,thickness_um,pressure_kPa,poisson_ratio,dielectric_constant,"
        "max_displacement_um,approx_compression_um,max_von_mises_stress_kPa,"
        "max_strain,model_run_status,solver_return_status,limitations",
        "SINGLE_CASE_API_DEMO,100,300,10,0.45,2.5,"
        f"{max_displacement_um},{compression_um},{max_stress_kpa},not_evaluated,"
        "completed,stationary_solve_completed,"
        "\"Max strain not evaluated in Step 2C; saved model requires manual verification.\"",
    ]
    RESULT_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULT_CSV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return True


def write_report(
    command: str,
    return_code: int | None,
    stdout: str,
    stderr: str,
    csv_from_comsol_values: bool,
    attempted_at: str | None = None,
) -> None:
    """Write a factual markdown record for this single-case execution attempt."""
    model_exists = GENERATED_MODEL_PATH.exists()
    result_exists = RESULT_CSV_PATH.exists()
    successful = return_code == 0 and model_exists and result_exists
    if successful:
        conclusion = (
            "The COMSOL Java API single-case demo completed and created a model "
            "file plus a result CSV from the attempted stationary solve. This is "
            "an automation functionality demonstration, not a validated model."
        )
        next_step = (
            "Open and review the generated model in COMSOL Desktop to verify "
            "boundary assignments, plane strain formulation, mesh, and evaluated "
            "quantities before any small parameter batch is considered."
        )
    else:
        conclusion = (
            "The COMSOL Java API single-case demo did not produce both expected "
            "artifacts successfully. No FEA result should be inferred from this attempt."
        )
        next_step = (
            "Review the stdout/stderr logs and export a minimal verified model "
            "from COMSOL Desktop as Java to obtain version-correct API syntax."
        )

    checked_at = attempted_at or datetime.now().astimezone().strftime(
        "%Y-%m-%d %H:%M:%S (UTC%z)"
    )
    lines = [
        "# Step 2C: COMSOL Java API Single-Case Report",
        "",
        "## Date/time",
        "",
        f"- Attempted at: `{checked_at}`",
        "",
        "## Paths",
        "",
        f"- COMSOL batch executable: `{COMSOL_BATCH_EXE}`",
        f"- COMSOL compiler executable: `{COMSOL_COMPILE_EXE}`",
        f"- Java model source: `{JAVA_MODEL_PATH}`",
        f"- Batch executable exists: `{'Yes' if COMSOL_BATCH_EXE.exists() else 'No'}`",
        f"- Compiler executable exists: `{'Yes' if COMSOL_COMPILE_EXE.exists() else 'No'}`",
        f"- Java model source exists: `{'Yes' if JAVA_MODEL_PATH.exists() else 'No'}`",
        "",
        "## Execution",
        "",
        f"- Operating system: `{platform.system()} {platform.release()}`",
        f"- Command attempted: `{command}`",
        f"- Return code: `{return_code}`",
        f"- Generated model exists: `{'Yes' if model_exists else 'No'}`",
        f"- Single-case result CSV exists: `{'Yes' if result_exists else 'No'}`",
        f"- CSV written from COMSOL-evaluated log values: `{'Yes' if csv_from_comsol_values else 'No'}`",
        "",
        "## Stdout excerpt",
        "",
        "```text",
        stdout,
        "```",
        "",
        "## Stderr excerpt",
        "",
        "```text",
        stderr,
        "```",
        "",
        "## Conclusion",
        "",
        conclusion,
        "",
        "## Recommended next step",
        "",
        next_step,
        "",
        "This step attempts one explicitly defined API demo case only. It does "
        "not read `data/design_space/design_parameters.csv`, run a sweep, train "
        "a model, or create final plots.",
        "",
    ]
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    """Execute the Windows runner and produce a clear validation summary."""
    command = str(BATCH_SCRIPT_PATH)
    return_code: int | None = None
    launcher_error = ""
    model_existed_before = GENERATED_MODEL_PATH.exists()
    result_existed_before = RESULT_CSV_PATH.exists()
    if not COMSOL_BATCH_EXE.exists():
        launcher_error = f"COMSOL batch executable not found: {COMSOL_BATCH_EXE}"
    elif not JAVA_MODEL_PATH.exists():
        launcher_error = f"Java model source not found: {JAVA_MODEL_PATH}"
    elif not BATCH_SCRIPT_PATH.exists():
        launcher_error = f"Batch runner not found: {BATCH_SCRIPT_PATH}"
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
            launcher_error = "\n".join(
                text for text in [completed.stdout.strip(), completed.stderr.strip()] if text
            )
        except subprocess.TimeoutExpired:
            launcher_error = (
                f"Execution exceeded {EXECUTION_TIMEOUT_SECONDS} seconds and was stopped."
            )

    stdout_full = read_log_text(STDOUT_PATH) if STDOUT_PATH.exists() else ""
    model_created_this_run = False
    result_marker_present = RESULT_MARKER.search(stdout_full) is not None
    if result_marker_present and BATCH_SAVED_MODEL_PATH.exists() and not model_existed_before:
        BATCH_SAVED_MODEL_PATH.replace(GENERATED_MODEL_PATH)
        model_created_this_run = True
    if result_marker_present and model_existed_before:
        launcher_error = (
            f"{launcher_error}\nExisting generated model preserved; new batch-saved "
            "model was not promoted over it."
        ).strip()
    if BATCH_SAVED_MODEL_PATH.exists():
        BATCH_SAVED_MODEL_PATH.unlink()
    for transient_path in TRANSIENT_BATCH_PATHS:
        if transient_path.exists():
            transient_path.unlink()
    csv_from_comsol_values = False
    if not result_existed_before:
        csv_from_comsol_values = write_real_result_csv(stdout_full, model_created_this_run)
    stdout = read_excerpt(STDOUT_PATH)
    stderr = read_excerpt(STDERR_PATH)
    if launcher_error:
        stderr = f"{stderr}\n\nLauncher output:\n{launcher_error}".strip()
    write_report(command, return_code, stdout, stderr, csv_from_comsol_values)
    callable_success = (
        return_code == 0
        and GENERATED_MODEL_PATH.exists()
        and RESULT_CSV_PATH.exists()
    )

    print(f"COMSOL batch executable exists: {'Yes' if COMSOL_BATCH_EXE.exists() else 'No'}")
    print(f"Java model source exists: {'Yes' if JAVA_MODEL_PATH.exists() else 'No'}")
    print(f"Command attempted: {command}")
    print(f"Return code: {return_code}")
    print(f"Path to Step 2C report: {REPORT_PATH}")
    print(f"Generated COMSOL model exists: {'Yes' if GENERATED_MODEL_PATH.exists() else 'No'}")
    print(f"Single-case results CSV exists: {'Yes' if RESULT_CSV_PATH.exists() else 'No'}")
    print(f"Single-case COMSOL API demo completed: {'Yes' if callable_success else 'No'}")


if __name__ == "__main__":
    main()
