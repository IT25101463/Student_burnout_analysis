"""Execute preprocessing notebooks in memory to regenerate their EDA PNG files."""

from __future__ import annotations

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"
NAMES = [
    "IT25100604_Data_Cleaning.ipynb",
    "IT25100885_Outlier_Removal.ipynb",
    "IT25101235_Feature_Engineering.ipynb",
    "IT25101463_Encoding.ipynb",
    "IT25101414_Scaling.ipynb",
    "IT25100689_Class_Balancing.ipynb",
]


def execute_notebook(name: str) -> None:
    path = NOTEBOOKS / name
    notebook = nbformat.read(path, as_version=4)
    # The older scaling notebook uses paths relative to notebooks/. The other
    # five notebooks consistently use the project root as their working path.
    working_directory = NOTEBOOKS if name == "IT25101414_Scaling.ipynb" else ROOT
    client = NotebookClient(
        notebook,
        timeout=600,
        kernel_name="python3",
        resources={"metadata": {"path": str(working_directory)}},
        allow_errors=False,
    )
    client.execute()
    print(f"Rendered EDA from {name}", flush=True)


if __name__ == "__main__":
    requested = sys.argv[1:] or NAMES
    unknown = sorted(set(requested) - set(NAMES))
    if unknown:
        raise SystemExit(f"Unknown notebook name(s): {', '.join(unknown)}")
    failures = []
    for notebook_name in requested:
        try:
            execute_notebook(notebook_name)
        except Exception as exc:  # keep rendering independent notebooks
            failures.append((notebook_name, exc))
            print(f"FAILED {notebook_name}: {exc}", file=sys.stderr, flush=True)
    if failures:
        raise SystemExit(1)
