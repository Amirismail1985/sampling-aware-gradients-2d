"""Run the full workflow notebook from the command line.

Examples
--------
python scripts/run_notebook.py                         # small synthetic demonstration, no data needed
python scripts/run_notebook.py --mode dataset          # bundled synthetic field dataset (three SEG-Y lines, well, true margins)
python scripts/run_notebook.py --mode segy --base-dir /path/to/project
python scripts/run_notebook.py --dpi 300 --out output/test
"""
import argparse, os, sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks" / "gridgrad2d_workflow.ipynb"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", choices=["synthetic", "dataset", "segy"], default="synthetic")
    p.add_argument("--base-dir", default=str(ROOT), help="project folder; SEG-Y files in <base-dir>/data")
    p.add_argument("--out", default=None, help="output folder (default <base-dir>/output/<mode>)")
    p.add_argument("--dpi", type=int, default=600, help="resolution of the saved images")
    p.add_argument("--timeout", type=int, default=3600, help="time limit per cell in seconds")
    a = p.parse_args()

    os.environ["GRIDGRAD_MODE"] = a.mode
    os.environ["GRIDGRAD_BASE_DIR"] = str(Path(a.base_dir).resolve())
    os.environ["GRIDGRAD_FIG_DPI"] = str(a.dpi)
    os.environ.setdefault("MPLBACKEND", "Agg")
    if a.out:
        os.environ["GRIDGRAD_OUT_DIR"] = str(Path(a.out).resolve())

    nb = nbformat.read(NB, as_version=4)
    client = NotebookClient(nb, timeout=a.timeout, kernel_name="python3",
                            resources={"metadata": {"path": str(NB.parent)}})
    client.execute()
    out_dir = Path(os.environ.get("GRIDGRAD_OUT_DIR", Path(a.base_dir) / "output" / a.mode))
    out_dir.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, out_dir / "executed_notebook.ipynb")
    print(f"Finished. Results and the executed notebook are in {out_dir}")


if __name__ == "__main__":
    sys.exit(main())
