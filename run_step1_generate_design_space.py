"""Run the Step 1 design-space generator from the project root."""

from pathlib import Path
import runpy


GENERATOR_SCRIPT = Path(__file__).resolve().parent / "src" / "01_generate_design_space.py"


if __name__ == "__main__":
    runpy.run_path(str(GENERATOR_SCRIPT), run_name="__main__")
