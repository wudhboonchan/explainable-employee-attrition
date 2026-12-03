"""Run the ML and XAI notebooks in a fresh directory for local results."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    runs = root / ".local-runs"
    runs.mkdir(exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="run-", dir=runs))
    notebooks = ("Employee_Attrition_ML.ipynb", "Employee_Attrition_XAI.ipynb")

    for name in (*notebooks, "WA_Fn-UseC_-HR-Employee-Attrition.csv", "lime_display.py"):
        shutil.copyfile(root / name, run_dir / name)

    print(f"Notebook run directory: {run_dir}", flush=True)
    for name in notebooks:
        subprocess.run(
            [
                sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute",
                "--inplace", "--ExecutePreprocessor.timeout=1800", name,
            ],
            cwd=run_dir,
            check=True,
        )


if __name__ == "__main__":
    main()
