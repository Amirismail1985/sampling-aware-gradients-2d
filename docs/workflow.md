# Workflow

The notebook `notebooks/gridgrad2d_workflow.ipynb` runs the steps below in order. The right-hand column gives the section of the paper that describes each step.

| Step | What it does | Paper |
|---|---|---|
| – | `MODE`: `synthetic` (small demonstration), `dataset` (bundled synthetic field dataset, `synthetic_data/`) or `segy` (your lines) | – |
| 0 | Self-test of the Python and plotting set-up | – |
| 1 | Installs missing packages, downloads SeisGrad at commit `ad7a8f7`, imports everything, runs the SeisGrad unit tests | 3.7 |
| 2 | All parameters (see `parameters.md`) | – |
| 2b | Checks that every SEG-Y file can be read and reports its sampling and depth range | 3.1 |
| 2c | Helpers that save every figure and table | – |
| 3 | Reads each line, takes the trace spacing from the CDP coordinates and the depth sampling from the header, crops it, builds the analysis window, places the wells on the lines, saves quick-look images | 3.1 |
| 3c | Vertical and lateral wavenumber spectra, centroid, −6 dB band and k90 | 3.1, Fig. 4 |
| 4 | 2D formulas of THDR, ASAG, TDR and TAHG in both versions; check against the SeisGrad 3D function and against a linear field with a known gradient | 3.2, 3.7 |
| 4b | Check that the notebook and the `gridgrad2d` module give identical results | 3.7 |
| 5 | Attributes on the recorded grid; section images | 4.1, Fig. 5 |
| 6 | Test A, cross-grid invariance: Gaussian anti-alias filter, decimation (x2-z1, x1-z2, x2-z2), NRMSE and correlation at coincident points | 3.3, 4.2 |
| 6b | Test D, transfer of an edge threshold (named Test E in the notebook code and output files); between-line comparability | 3.3, 4.5 |
| 7 | Test B, stability of the gradient inclination (concentration index, preferred inclination) | 3.3, 4.3 |
| 8 | Test C, sensitivity to the vertical scale of the stored depths | 3.3, 4.4 |
| 9 | Window profiles of THDR and ASAG against RMS amplitude, sweetness and semblance discontinuity | 3.4, 4.6 |
| 9b | Candidate channel fill (Otsu threshold on the smoothed log RMS profile) and THDR edge candidates | 3.4, 4.6 |
| 9c | k-means on principal components of window features (four feature sets), Gaussian-mixture check, silhouette scores, grid-transfer test | 3.5, 4.7 |
| 10 | Well check: position of each well on each line, attributes at the well trace against the logged gas intervals, datum test | 3.6, 4.7 |
| 11 | Exports attribute sections (optional SEG-Y) and zips the outputs | – |

## Naming note

The notebook labels the threshold-transfer test as "Test E" and the profile step as "Test D" (files `E_*` and `D_*`). In the paper, the threshold-transfer test is Test D and the profiles are part of Section 3.4.

## Core functions

The functions that carry the method are also in `src/gridgrad2d/` and are unit tested:

| Function | Paper |
|---|---|
| `attributes_2d`, `gradient_components_2d` | Eqs. (1) to (5) |
| `per_sample_from_physical` | Eq. (6) |
| `smooth_for_decimation`, `decimate`, `crop_border` | Test A |
| `nrmse`, `correlation`, `nrmse_reduction` | Eq. (8) |
| `inclination_stats` | Eq. (9), Test B |
| `iou`, `threshold_transfer` | Eq. (10), Test D |
| `otsu_threshold`, `robust_z`, `runs`, `close_gaps`, `drop_short` | Section 3.4 |
