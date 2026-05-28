"""Run Step 5H surrogate quality guardrails from the project root."""

from pathlib import Path
import runpy


STEP5H_SCRIPT = Path(__file__).resolve().parent / "src" / "05h_surrogate_quality_guardrails.py"


if __name__ == "__main__":
    runpy.run_path(str(STEP5H_SCRIPT), run_name="__main__")
