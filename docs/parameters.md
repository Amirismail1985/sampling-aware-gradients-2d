# Parameters

All parameters are set in **Step 2** of `notebooks/gridgrad2d_workflow.ipynb` (the only cell you need to edit). Every run writes the values it used to `run_settings.json` in the output folder.

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `GRIDGRAD_MODE` | `synthetic` | `synthetic` runs on two lines cut from the SeisGrad channel model; `dataset` runs on the bundled synthetic field dataset (`synthetic_data/`); `segy` reads your SEG-Y files |
| `GRIDGRAD_BASE_DIR` | repository folder | project folder; SEG-Y files are expected in `<BASE_DIR>/data` |
| `GRIDGRAD_OUT_DIR` | `<BASE_DIR>/output/<MODE>` | folder that receives every table, figure and settings file |
| `GRIDGRAD_FIG_DPI` | `600` | resolution of the saved images |

## Settings in Step 2


The Simian lines are stored in the **depth domain** (metres). The vertical sample interval comes from the SEG-Y header (5 m), so no velocity is needed and the vertical derivative is Gz = ∂A/∂z directly. Every value with a **PLACEHOLDER** comment must be replaced with a value from your own project.

* `MODE`: `"segy"` uses your lines. `"synthetic"` builds two demonstration lines.
* `BASE_DIR` is the folder that holds your data and receives the results. `SEGY_PATHS` lists the SEG-Y files, one per line. Both are ordinary Windows or Linux paths. Write Windows paths as raw strings, `r"G:\..."`, or with forward slashes. Edit the file names to match yours: the notebook stops with a clear message if a file is not found.
* `CDP_BYTE` is the trace-header byte that holds the CDP (shot-point) number. Its default, 21, is the SEG-Y standard. Positions in the horizon and margin files are given as these CDP numbers.
* `SPLIT_BYTE`: if one SEG-Y file contains several lines, give the header byte that tells them apart (for example 9, the field-record number) and the file is split into lines. Leave `None` for one line per file.
* `DX_M`: trace spacing in metres. `None` computes it from the CDP_X/CDP_Y coordinates in the headers. Set it if the coordinates are missing.
* `DEPTH_UNIT_FACTOR` converts the depth values stored in the file to metres (1.0 when the file is already in metres, 0.3048 for feet). Step 3 prints the measurement system of the binary header (1 = metres, 2 = feet) as a check.
* `ROI_CDP`, `ROI_Z_M` crop each line to the interval of interest. `ROI_CDP` can also be a dictionary with one range per line name.
* **Reservoir window.** Tests A (second table), B, D and E look only at the reservoir. For the Simian lines it is 1950 to 2250 m (`RESERVOIR_INTERVAL_M`), and the lines are cropped to 1500 to 3000 m (`ROI_Z_M`) so that the shallow section, which would dominate any maximum, is left out. With a horizon (`HORIZON_FILE`, CSV with columns `line, cdp, depth_m`) the window is ±`HALF_WINDOW_M` around it. Without a horizon the window is the interval `RESERVOIR_INTERVAL_M` on every trace. If both are missing, the whole cropped depth range is used, which dilutes the result.
* **Channel margins.** Read the CDP numbers where a margin crosses each line from the quick-look images of Step 3b, then type them into `MARGIN_CDPS` (for example `{"line_01": [1203, 1250]}`) or upload a CSV with columns `line, cdp` through `MARGINS_FILE`. They allow margin-recovery scores in Test D.
* **Images.** Every figure and every results table is saved at `FIG_DPI` (default 600) in the formats of `FIG_FORMATS`, and everything is zipped in Step 11.
* **Wells.** `WELLS` gives each well's X and Y in the coordinate system of the SEG-Y headers. Step 3 finds the nearest trace on every line and the offset in metres; lines farther than `WELL_MAX_OFFSET_M` are not used for the well check. `WELL_INTERVALS` lists the depth intervals read from the well log (sand, gas effect, net reservoir, net pay) in the same depth datum as the seismic. The Simian-2 values were read from the interpreted log image and are accurate to about 0.3 m; replace them with the values from the digital log when you have them. The wells are only **marked** on the sections and the base map. They are not tied to the seismic, and no synthetic seismogram is made.
* **Channel boundaries without interpretation (Step 9b).** `SMOOTH_M`, `FILL_METHOD`, `FILL_Z`, `MERGE_GAP_M`, `EDGE_PROM_Z`, `MIN_FILL_M` and `BOUNDARY_TOL_M` control how candidate channel fill and boundaries are found. They are descriptive candidates, not validated picks, and the defaults can be changed.
* **Unsupervised clustering (Step 9c).** `UL_K` is the number of clusters (2 gives an anomalous cluster and a background), `UL_MAX_PC` the number of principal components kept, `UL_N_INIT` the number of random starts and `UL_SEED` the random seed. The window features, the smoothing length (`SMOOTH_M`) and the post-processing (`MERGE_GAP_M`, `MIN_FILL_M`) are shared with Step 9b. The algorithm needs no picks and no labels.
* `THRESH_PERCENTILE` is the percentile of the reference attribute used as the edge threshold in Test E.
* `Z_SCALES`: vertical-scale factors of Test C. A factor s means the stored depths are too large (s > 1) or too small (s < 1) by that factor, as happens when the velocity of a depth conversion is wrong.

## Values used for the Simian paper

| Setting | Value |
|---|---|
| `ROI_Z_M` | (1500, 3000) m |
| `RESERVOIR_INTERVAL_M` | (1950, 2250) m (no horizon file) |
| `DECIM_CASES` | x2-z1, x1-z2, x2-z2 |
| `ANTIALIAS` | True (Gaussian, sigma = 0.5 x factor) |
| `THRESH_PERCENTILE` | 95 |
| `INC_TOP_FRACTION` | 0.10 |
| `Z_SCALES` | 0.7, 0.8, 0.9, 1.0, 1.1, 1.2 |
| `SMOOTH_M`, `MERGE_GAP_M`, `MIN_FILL_M`, `BOUNDARY_TOL_M` | 200, 500, 400, 100 m |
| `FILL_METHOD`, `EDGE_PROM_Z` | `otsu`, 2.0 |
| `UL_K`, `UL_MAX_PC`, `UL_N_INIT`, `UL_SEED` | 2, 3, 10, 0 |
| `WELL_MAX_OFFSET_M`, `WELL_HALF_TRACES` | 50 m, 2 |
