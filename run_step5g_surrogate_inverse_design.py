"""Run Step 5G surrogate modeling and inverse design from the project root."""

from pathlib import Path
import runpy


STEP5G_SCRIPT = (
    Path(__file__).resolve().parent / "src" / "05g_train_surrogate_and_inverse_design.py"
)


if __name__ == "__main__":
    runpy.run_path(str(STEP5G_SCRIPT), run_name="__main__")
