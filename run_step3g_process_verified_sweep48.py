"""Run the Step 3G verified sweep48 processing script from the project root."""

from pathlib import Path
import runpy


PROCESSING_SCRIPT = (
    Path(__file__).resolve().parent / "src" / "03g_process_verified_sweep48_results.py"
)


if __name__ == "__main__":
    runpy.run_path(str(PROCESSING_SCRIPT), run_name="__main__")
