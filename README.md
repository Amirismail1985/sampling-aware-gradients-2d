# gridgrad2d

**Sampling-aware (per-meter) seismic gradient attributes and grid-dependence tests for 2D lines in depth, with unsupervised (k-means) channel delineation. Includes a synthetic test case that runs the whole workflow without any field data.**

This repository holds the code for the article:

> Ismail, A., Shehata, A.A., Abdel-Fattah, M.I., Saleh, M.A., Ahmad, A.B., Saadon, A.B., Fnais, M.S., Abdelrahman, K. *Grid dependence of seismic gradient attributes and unsupervised mapping of a gas-bearing channel, Simian field, offshore Western Nile Delta, Egypt.* Submitted to *Computers & Geosciences*.

Gradient attributes such as the total horizontal derivative (THDR), analytic-signal amplitude (ASAG), tilt derivative (TDR) and tilt-normalized horizontal gradient (TAHG) are usually computed per sample. A per-sample derivative equals the physical derivative multiplied by the sampling interval, so its values, and any threshold or trained model built on them, change when the trace spacing or the depth sampling changes. The code computes the attributes in conventional (per-sample) and sampling-aware (per-meter) form on 2D post-stack lines in depth, measures how much they change between grids, and tests how this affects threshold rules and k-means delineation of channel fill.

## What is in the repository

| Path | Content |
|---|---|
| `notebooks/gridgrad2d_workflow.ipynb` | The complete workflow (Steps 1 to 11): reading SEG-Y, bandwidth, attributes, Tests A to D, candidate fill, k-means clustering and its grid-transfer test, well check, export |
| `src/gridgrad2d/` | Core functions as an importable module: attributes (Eqs. 1–7 of the paper), decimation, metrics (Eqs. 8–10), threshold transfer, fill helpers |
| `tests/` | Unit tests of the module (`python -m pytest`) |
| `scripts/run_notebook.py` | Runs the notebook from the command line, without opening Jupyter |
| `synthetic_data/`, `scripts/make_synthetic_dataset.py` | Open synthetic replacement of the field dataset (SEG-Y lines, well, log intervals, true margins) and the script that builds it |
| `docs/` | Workflow, parameters, outputs, data format and troubleshooting |
| `examples/` | Templates of the optional CSV inputs (wells, log intervals, horizon, margins) |
| `environment.yml`, `requirements.txt`, `pyproject.toml` | Software environment |

## Installation

Python 3.10 or later. With conda:

```bash
git clone https://github.com/Amirismail1985/sampling-aware-gradients-2d.git
cd sampling-aware-gradients-2d
conda env create -f environment.yml
conda activate gridgrad2d
pip install -e .
```

or with pip only:

```bash
pip install -r requirements.txt
pip install -e .
```

The first run of the notebook downloads the reference implementation SeisGrad (Leite, 2026; MIT license, https://github.com/epleite/seisgrad-sampling-aware) at the pinned commit `ad7a8f7`, which supplies the semblance baseline, the error metrics and the synthetic channel model. An internet connection is needed once.

## Quick start (no field data needed)

```bash
python -m pytest -q                                   # unit tests, a few seconds
python scripts/run_notebook.py --mode dataset         # full workflow on the bundled synthetic field dataset
python scripts/run_notebook.py                        # small demonstration on two lines of the SeisGrad channel model
```

**Synthetic field dataset.** `synthetic_data/` replaces the restricted Simian data with an open dataset of the same structure: three crossing 2D SEG-Y lines in depth (one with irregular trace spacing), a stacked gas-channel complex at 2000 to 2250 m, a well with two logged gas sands, and the exact channel margins. The `dataset` mode runs every step on it, including the well check and margin scoring, and writes about 115 tables and figures to `output/dataset/`. See `docs/synthetic_dataset.md`; `scripts/make_synthetic_dataset.py` rebuilds it or makes variants.

Open `notebooks/gridgrad2d_workflow.ipynb` in Jupyter to run any mode step by step.

## Running on your own 2D lines

1. Put the SEG-Y files (post-stack, 2D, depth domain, one line per file) in `data/` and edit `SEGY_PATHS` in Step 2 of the notebook, or follow `docs/data.md`.
2. Set the analysis window (`RESERVOIR_INTERVAL_M` or a horizon file) and, if you have them, the well positions and log intervals.
3. Run:

```bash
python scripts/run_notebook.py --mode segy --base-dir /path/to/project   # your own lines
```

Every result is written to `output/segy/` as CSV and PNG (600 dpi by default), together with `run_settings.json`, which records every parameter of the run. `docs/outputs.md` lists each output file and the table or figure of the paper it corresponds to.

## Data availability

The Simian seismic and well data belong to the Egyptian General Petroleum Corporation (EGPC) and cannot be redistributed. The bundled synthetic field dataset has the same structure and formats and runs through the identical code path, so every step can be checked without them. The parameter values used for the paper are listed in `docs/parameters.md`.

## Reproducibility

* All random steps use a fixed seed (`UL_SEED = 0`).
* The SeisGrad dependency is pinned to commit `ad7a8f7`.
* Step 4 checks the 2D attributes against the SeisGrad 3D function (relative tolerance 1e-4 for THDR and ASAG, 1e-3 for the angles), and Step 4b checks that the notebook and the `gridgrad2d` module give identical results.
* Tested end to end with Python 3.11 on Windows (Simian data) and with Python 3.13, NumPy 2.5, SciPy 1.18 and scikit-learn 1.9 on Linux (synthetic mode).

## Hardware

Any desktop or laptop computer with 4 GB of memory. A run on three lines of about 1500 traces by 300 samples takes a few minutes and 1 to 2 GB of memory.

## How to cite

Please cite the article (above) and this software (`CITATION.cff`), and SeisGrad:
Leite, E.P., 2026. SeisGrad: sampling-aware gradient attributes for 3D seismic volumes (Version 1.0.0) [software]. https://github.com/epleite/seisgrad-sampling-aware

## License

MIT (see `LICENSE`). Contact: Amir Ismail, amir_ismail@science.capu.edu.eg
