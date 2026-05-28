"""Run Step 2G: unit-preserving verified-base-model sweep with sanity checks."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
import platform
import shutil
import subprocess


PROJECT_ROOT = Path(__file__).resolve().parent
COMSOL_BATCH_EXE = Path(r"C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe")
COMSOL_COMPILE_EXE = Path(r"C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe")
BASE_MODEL_PATH = PROJECT_ROOT / "comsol" / "base_model_verified.mph"

UNIT_DEBUG_BATCH = PROJECT_ROOT / "scripts" / "comsol_api" / "run_step2g_unit_debug_single_case.bat"
SWEEP48_BATCH = PROJECT_ROOT / "scripts" / "comsol_api" / "run_step2f_verified_base_sweep48.bat"
UNIT_DEBUG_STDOUT = PROJECT_ROOT / "outputs" / "reports" / "step2g_unit_debug_stdout.txt"
UNIT_DEBUG_STDERR = PROJECT_ROOT / "outputs" / "reports" / "step2g_unit_debug_stderr.txt"
SWEEP48_STDOUT = PROJECT_ROOT / "outputs" / "reports" / "step2f_verified_base_sweep48_stdout.txt"
SWEEP48_STDERR = PROJECT_ROOT / "outputs" / "reports" / "step2f_verified_base_sweep48_stderr.txt"
UNIT_DEBUG_REPORT = PROJECT_ROOT / "outputs" / "reports" / "step2g_unit_debug_report.md"
SWEEP48_REPORT = PROJECT_ROOT / "outputs" / "reports" / "step2g_unitfixed_sweep48_report.md"
UNITFIXED_CSV = PROJECT_ROOT / "data" / "simulation_raw" / "verified_base_sweep48_results_unitfixed.csv"
PREVIOUS_BAD_CSV = PROJECT_ROOT / "data" / "simulation_raw" / "verified_base_sweep48_results.csv"
REPRESENTATIVE_MODEL_PATH = PROJECT_ROOT / "comsol" / "verified_base_sweep48_representative_output.mph"

COMSOL_RUNTIME_ROOT = PROJECT_ROOT / "outputs" / "comsol_runtime"
COMSOL_PREFS_DIR = COMSOL_RUNTIME_ROOT / "prefs"
COMSOL_RECOVERY_DIR = COMSOL_RUNTIME_ROOT / "recoveries"
COMSOL_TMP_DIR = COMSOL_RUNTIME_ROOT / "tmp"
COMSOL_DATA_DIR = COMSOL_RUNTIME_ROOT / "data"
COMSOL_CONFIGURATION_DIR = COMSOL_RUNTIME_ROOT / "configuration"
COMSOL_ACCESS_USER_ROOT = COMSOL_DATA_DIR / "user"
COMSOL_ACCESS_COMMON_ROOT = COMSOL_DATA_DIR / "common"
RUNTIME_BASE_MODEL_PATH = COMSOL_ACCESS_USER_ROOT / "base_model_verified.mph"
USER_COMSOL_PREFS_PATH = Path.home() / ".comsol" / "v62" / "comsol.prefs"

EXECUTION_TIMEOUT_SECONDS = 3600
EXPECTED_CASES = 48
BASE_COLUMNS = [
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
UNITFIXED_COLUMNS = BASE_COLUMNS + [
    "compression_ratio",
    "physically_valid",
    "validation_warning",
]


def encode_comsol_pref_path(path: Path) -> str:
    """Encode a Windows path for COMSOL's plain-text preferences file."""
    return str(path).replace("\\", "\\\\").replace(":", "\\:")


def prepare_runtime() -> str:
    """Create project-local COMSOL runtime directories and preferences."""
    for runtime_dir in [
        COMSOL_RUNTIME_ROOT,
        COMSOL_PREFS_DIR,
        COMSOL_RECOVERY_DIR,
        COMSOL_TMP_DIR,
        COMSOL_DATA_DIR,
        COMSOL_CONFIGURATION_DIR,
        COMSOL_ACCESS_USER_ROOT,
        COMSOL_ACCESS_COMMON_ROOT,
    ]:
        runtime_dir.mkdir(parents=True, exist_ok=True)
    if BASE_MODEL_PATH.exists():
        shutil.copy2(BASE_MODEL_PATH, RUNTIME_BASE_MODEL_PATH)

    if USER_COMSOL_PREFS_PATH.exists():
        lines = USER_COMSOL_PREFS_PATH.read_text(encoding="utf-8", errors="replace").splitlines()
    else:
        lines = []
    replacements = {
        "security.external.enable": "off",
        "security.external.filepermission": "all",
        "security.comsol.allowbatch": "on",
        "security.comsol.allowexternalprocess": "on",
        "security.comsol.allowmethods": "on",
        "tempfiles.recovery.recoverydir": encode_comsol_pref_path(COMSOL_RECOVERY_DIR),
        "tempfiles.schemes.filerootuser": encode_comsol_pref_path(COMSOL_ACCESS_USER_ROOT),
        "tempfiles.schemes.filerootcommon": encode_comsol_pref_path(COMSOL_ACCESS_COMMON_ROOT),
    }
    seen: set[str] = set()
    updated_lines: list[str] = []
    for line in lines:
        key = line.split("=", 1)[0] if "=" in line else ""
        if key in replacements:
            updated_lines.append(f"{key}={replacements[key]}")
            seen.add(key)
        else:
            updated_lines.append(line)
    for key, value in replacements.items():
        if key not in seen:
            updated_lines.append(f"{key}={value}")
    (COMSOL_PREFS_DIR / "comsol.prefs").write_text(
        "\n".join(updated_lines) + "\n", encoding="utf-8"
    )
    return (
        f"Runtime prepared under {COMSOL_RUNTIME_ROOT}; recovery={COMSOL_RECOVERY_DIR}; "
        f"tmp={COMSOL_TMP_DIR}; data={COMSOL_DATA_DIR}; configuration={COMSOL_CONFIGURATION_DIR}."
    )


def read_log_text(path: Path) -> str:
    """Read COMSOL output from UTF-8 or common Windows locale encodings."""
    if not path.exists():
        return ""
    raw_content = path.read_bytes()
    for encoding in ("utf-8", "gb18030"):
        try:
            return raw_content.decode(encoding).replace("\r\n", "\n")
        except UnicodeDecodeError:
            continue
    return raw_content.decode("utf-8", errors="replace").replace("\r\n", "\n")


def run_batch(batch_path: Path) -> tuple[int | None, str]:
    """Run a Windows batch file and capture launcher-level output."""
    try:
        completed = subprocess.run(
            ["cmd", "/c", str(batch_path)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=EXECUTION_TIMEOUT_SECONDS,
            check=False,
        )
        launcher_output = "\n".join(
            text for text in [completed.stdout.strip(), completed.stderr.strip()] if text
        )
        return completed.returncode, launcher_output
    except subprocess.TimeoutExpired:
        return None, f"Execution exceeded {EXECUTION_TIMEOUT_SECONDS} seconds and was stopped."


def parse_parameter_lines(stdout_text: str, prefix: str) -> dict[str, dict[str, str]]:
    """Parse UNIT_DEBUG_PARAMETER or STEP2G_PARAMETER lines."""
    parsed: dict[str, dict[str, str]] = {}
    for line in stdout_text.splitlines():
        if not line.startswith(prefix + ","):
            continue
        parts = next(csv.reader([line]))
        if prefix == "UNIT_DEBUG_PARAMETER" and len(parts) >= 4:
            _, phase, name, value = parts[:4]
        elif prefix == "STEP2G_PARAMETER" and len(parts) >= 5:
            _, _design_id, phase, name, value = parts[:5]
        else:
            continue
        parsed.setdefault(phase, {})[name] = value
    return parsed


def parse_result_lines(stdout_text: str, marker: str) -> list[dict[str, str]]:
    """Parse COMSOL machine-readable result lines."""
    rows: list[dict[str, str]] = []
    for line in stdout_text.splitlines():
        if not line.startswith(marker + ","):
            continue
        parts = next(csv.reader([line]))
        values = parts[1:]
        if len(values) < len(BASE_COLUMNS):
            values.extend([""] * (len(BASE_COLUMNS) - len(values)))
        if len(values) > len(BASE_COLUMNS):
            values = values[: len(BASE_COLUMNS) - 1] + [
                ",".join(values[len(BASE_COLUMNS) - 1 :])
            ]
        rows.append(dict(zip(BASE_COLUMNS, values)))
    return rows


def to_float(value: str) -> float | None:
    """Convert strings, including NaN, into a float or None."""
    try:
        parsed = float(str(value).strip())
    except (TypeError, ValueError):
        return None
    if parsed != parsed:
        return None
    return parsed


def validate_row(row: dict[str, str]) -> dict[str, str]:
    """Add physical sanity flags to one COMSOL result row."""
    warnings: list[str] = []
    thickness_um = to_float(row.get("thickness_um", ""))
    pressure_kpa = to_float(row.get("pressure_kPa", ""))
    avg_compression_um = to_float(row.get("avg_compression_um", ""))
    max_stress_kpa = to_float(row.get("max_stress_kPa", ""))
    compression_ratio: float | None = None

    if thickness_um and avg_compression_um is not None:
        compression_ratio = avg_compression_um / thickness_um
    else:
        warnings.append("compression_ratio_not_available")

    physically_valid = True
    if row.get("run_status") != "success":
        physically_valid = False
        warnings.append("run_status_not_success")
    if avg_compression_um is None or avg_compression_um <= 0:
        physically_valid = False
        warnings.append("avg_compression_um_nonpositive_or_missing")
    if compression_ratio is None or compression_ratio >= 0.5:
        physically_valid = False
        warnings.append("compression_ratio_missing_or_ge_0.5")
    if (
        max_stress_kpa is None
        or pressure_kpa is None
        or max_stress_kpa < 0.01 * pressure_kpa
    ):
        physically_valid = False
        warnings.append("max_stress_kPa_far_below_pressure")

    enriched = dict(row)
    enriched["compression_ratio"] = (
        f"{compression_ratio:.12g}" if compression_ratio is not None else "NaN"
    )
    enriched["physically_valid"] = "true" if physically_valid else "false"
    enriched["validation_warning"] = "; ".join(warnings)
    return enriched


def units_preserved(after_params: dict[str, str]) -> bool:
    """Check whether unit-bearing parameters retained their explicit units."""
    return (
        "[kPa]" in after_params.get("E_kPa", "")
        and "[um]" in after_params.get("thickness_um", "")
        and "[kPa]" in after_params.get("pressure_kPa", "")
    )


def write_unit_debug_report(
    return_code: int | None,
    launcher_output: str,
    stdout_text: str,
    stderr_text: str,
    debug_row: dict[str, str] | None,
    debug_validated: dict[str, str] | None,
) -> bool:
    """Write the unit debug report and return whether the gate passed."""
    params = parse_parameter_lines(stdout_text, "UNIT_DEBUG_PARAMETER")
    before_params = params.get("before_update", {})
    after_params = params.get("after_update", {})
    units_ok = units_preserved(after_params)
    physically_valid = debug_validated is not None and debug_validated["physically_valid"] == "true"
    passed = bool(debug_row and units_ok and physically_valid)
    checked_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")

    lines = [
        "# Step 2G Unit Debug Report",
        "",
        "## Date/time",
        "",
        f"- Attempted at: `{checked_at}`",
        "",
        "## Execution",
        "",
        f"- Base model path: `{BASE_MODEL_PATH}`",
        f"- Base model exists: `{'Yes' if BASE_MODEL_PATH.exists() else 'No'}`",
        f"- Command attempted: `{UNIT_DEBUG_BATCH}`",
        f"- Return code: `{return_code}`",
        f"- Unit debug case: `UNIT_DEBUG_001`",
        f"- Units preserved: `{'Yes' if units_ok else 'No'}`",
        f"- Physically valid: `{'Yes' if physically_valid else 'No'}`",
        "",
        "## Parameters before update",
        "",
        "```text",
        "\n".join(f"{key}: {value}" for key, value in sorted(before_params.items())) or "(not captured)",
        "```",
        "",
        "## Parameters after update",
        "",
        "```text",
        "\n".join(f"{key}: {value}" for key, value in sorted(after_params.items())) or "(not captured)",
        "```",
        "",
        "## Result",
        "",
        f"- max_displacement_um: `{debug_row.get('max_displacement_um') if debug_row else 'NaN'}`",
        f"- avg_compression_um: `{debug_row.get('avg_compression_um') if debug_row else 'NaN'}`",
        f"- max_stress_kPa: `{debug_row.get('max_stress_kPa') if debug_row else 'NaN'}`",
        f"- compression_ratio: `{debug_validated.get('compression_ratio') if debug_validated else 'NaN'}`",
        f"- physically_valid: `{debug_validated.get('physically_valid') if debug_validated else 'false'}`",
        f"- warning_message: `{debug_row.get('warning_message') if debug_row else 'debug_result_not_available'}`",
        f"- validation_warning: `{debug_validated.get('validation_warning') if debug_validated else 'debug_result_not_available'}`",
        "",
        "## Stdout excerpt",
        "",
        "```text",
        excerpt(stdout_text, 6000),
        "```",
        "",
        "## Stderr excerpt",
        "",
        "```text",
        excerpt(stderr_text, 3000),
        "```",
    ]
    if launcher_output:
        lines.extend(["", "## Launcher output", "", "```text", launcher_output, "```"])
    lines.extend(
        [
            "",
            "## Gate decision",
            "",
            "The corrected 48-case sweep will run only if the single unit-debug case succeeds, preserves units, and passes the physical sanity checks.",
            "",
            f"- Gate passed: `{'Yes' if passed else 'No'}`",
            "",
        ]
    )
    UNIT_DEBUG_REPORT.parent.mkdir(parents=True, exist_ok=True)
    UNIT_DEBUG_REPORT.write_text("\n".join(lines), encoding="utf-8")
    return passed


def excerpt(text: str, max_characters: int) -> str:
    """Return a compact excerpt for markdown reports."""
    text = text.strip()
    if not text:
        return "(no output)"
    if len(text) <= max_characters:
        return text
    return f"{text[:max_characters]}\n... [excerpt truncated]"


def write_unitfixed_csv(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Write corrected Step 2G results with sanity-validation columns."""
    enriched_rows = [validate_row(row) for row in rows]
    UNITFIXED_CSV.parent.mkdir(parents=True, exist_ok=True)
    with UNITFIXED_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=UNITFIXED_COLUMNS)
        writer.writeheader()
        writer.writerows(enriched_rows)
    return enriched_rows


def write_sweep_report(
    return_code: int | None,
    launcher_output: str,
    stdout_text: str,
    stderr_text: str,
    rows: list[dict[str, str]],
    enriched_rows: list[dict[str, str]],
    sweep_was_run: bool,
) -> None:
    """Write the Step 2G corrected 48-case sweep report."""
    checked_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S (UTC%z)")
    successful = sum(row.get("run_status") == "success" for row in rows)
    physically_valid = sum(row.get("physically_valid") == "true" for row in enriched_rows)
    physically_invalid = len(enriched_rows) - physically_valid
    compression_values = [
        value for value in (to_float(row.get("compression_ratio", "")) for row in enriched_rows) if value is not None
    ]
    stress_values = [
        value for value in (to_float(row.get("max_stress_kPa", "")) for row in enriched_rows) if value is not None
    ]
    parameter_lines = parse_parameter_lines(stdout_text, "STEP2G_PARAMETER")
    unit_confirmation = any(
        units_preserved({key: value for key, value in phase_values.items()})
        for phase, phase_values in parameter_lines.items()
        if phase == "after_update"
    )

    lines = [
        "# Step 2G Unit-Fixed 48-Case Sweep Report",
        "",
        "## Date/time",
        "",
        f"- Attempted at: `{checked_at}`",
        "",
        "## Execution",
        "",
        f"- Base model path: `{BASE_MODEL_PATH}`",
        f"- Sweep was run: `{'Yes' if sweep_was_run else 'No'}`",
        f"- Unit-preserving parameter update confirmation: `{'Yes' if unit_confirmation else 'No'}`",
        f"- Command attempted: `{SWEEP48_BATCH}`",
        f"- Return code: `{return_code}`",
        f"- Number of cases expected: `{EXPECTED_CASES}`",
        f"- Number of cases attempted: `{len(rows)}`",
        f"- Number of successful COMSOL cases: `{successful}`",
        f"- Number of physically valid cases: `{physically_valid}`",
        f"- Number of physically invalid cases: `{physically_invalid}`",
        f"- min compression_ratio: `{min(compression_values) if compression_values else 'NaN'}`",
        f"- max compression_ratio: `{max(compression_values) if compression_values else 'NaN'}`",
        f"- min max_stress_kPa: `{min(stress_values) if stress_values else 'NaN'}`",
        f"- max max_stress_kPa: `{max(stress_values) if stress_values else 'NaN'}`",
        f"- Output CSV path: `{UNITFIXED_CSV}`",
        f"- Output CSV exists: `{'Yes' if UNITFIXED_CSV.exists() else 'No'}`",
        f"- Representative solved model path: `{REPRESENTATIVE_MODEL_PATH}`",
        f"- Representative solved model exists: `{'Yes' if REPRESENTATIVE_MODEL_PATH.exists() else 'No'}`",
        "",
        "## Unit bug note",
        "",
        f"The previous Step 2F results at `{PREVIOUS_BAD_CSV}` are kept as evidence of the unit-stripping bug and are not overwritten or used as corrected results.",
        "",
        "## Stdout excerpt",
        "",
        "```text",
        excerpt(stdout_text, 6000),
        "```",
        "",
        "## Stderr excerpt",
        "",
        "```text",
        excerpt(stderr_text, 3000),
        "```",
    ]
    if launcher_output:
        lines.extend(["", "## Launcher output", "", "```text", launcher_output, "```"])
    lines.extend(
        [
            "",
            "## Guardrails",
            "",
            "No fake data, machine learning training, or final plotting was performed.",
            "",
        ]
    )
    SWEEP48_REPORT.parent.mkdir(parents=True, exist_ok=True)
    SWEEP48_REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    """Run Step 2G unit debug first, then the corrected sweep if the gate passes."""
    runtime_note = prepare_runtime()
    if not BASE_MODEL_PATH.exists():
        raise FileNotFoundError(f"Verified base model not found: {BASE_MODEL_PATH}")
    if not COMSOL_BATCH_EXE.exists():
        raise FileNotFoundError(f"COMSOL batch executable not found: {COMSOL_BATCH_EXE}")
    if not COMSOL_COMPILE_EXE.exists():
        raise FileNotFoundError(f"COMSOL compiler executable not found: {COMSOL_COMPILE_EXE}")

    debug_return_code, debug_launcher_output = run_batch(UNIT_DEBUG_BATCH)
    debug_stdout = read_log_text(UNIT_DEBUG_STDOUT)
    debug_stderr = read_log_text(UNIT_DEBUG_STDERR)
    debug_rows = parse_result_lines(debug_stdout, "UNIT_DEBUG_RESULT")
    debug_row = debug_rows[0] if debug_rows else None
    debug_validated = validate_row(debug_row) if debug_row else None
    gate_passed = write_unit_debug_report(
        debug_return_code,
        f"{runtime_note}\n{debug_launcher_output}".strip(),
        debug_stdout,
        debug_stderr,
        debug_row,
        debug_validated,
    )

    sweep_return_code: int | None = None
    sweep_launcher_output = ""
    sweep_stdout = ""
    sweep_stderr = ""
    rows: list[dict[str, str]] = []
    enriched_rows: list[dict[str, str]] = []
    if gate_passed:
        sweep_return_code, sweep_launcher_output = run_batch(SWEEP48_BATCH)
        sweep_stdout = read_log_text(SWEEP48_STDOUT)
        sweep_stderr = read_log_text(SWEEP48_STDERR)
        rows = parse_result_lines(sweep_stdout, "STEP2F_RESULT")
        enriched_rows = write_unitfixed_csv(rows) if rows else []
    else:
        sweep_launcher_output = "Unit debug gate failed; corrected 48-case sweep was not run."

    write_sweep_report(
        sweep_return_code,
        sweep_launcher_output,
        sweep_stdout,
        sweep_stderr,
        rows,
        enriched_rows,
        gate_passed,
    )

    print(f"Unit debug report path: {UNIT_DEBUG_REPORT}")
    print(f"Unit debug gate passed: {'Yes' if gate_passed else 'No'}")
    print(f"Corrected sweep report path: {SWEEP48_REPORT}")
    print(f"Corrected sweep CSV path: {UNITFIXED_CSV}")
    print(f"Corrected sweep CSV exists: {'Yes' if UNITFIXED_CSV.exists() else 'No'}")
    print(f"Previous Step 2F CSV preserved: {'Yes' if PREVIOUS_BAD_CSV.exists() else 'No'}")


if __name__ == "__main__":
    main()
