# Troubleshooting

| Message or symptom | Cause and fix |
|---|---|
| `SEG-Y file(s) not found` | Check `BASE_DIR`, `DATA_DIR` and `SEGY_PATHS` in Step 2. On Windows write paths as `r"G:\folder\file.segy"` or with forward slashes. |
| `trace coordinates are zero in the headers` | Set `DX_M` (trace spacing in meters) in Step 2. |
| SeisGrad download fails | Download https://github.com/epleite/seisgrad-sampling-aware/archive/ad7a8f7.zip, unzip it next to the notebook and rename the folder `seisgrad-sampling-aware`. |
| `Candidate channel boundaries: nothing found` | The fill rule found no transitions with THDR support. This is a result, not an error; lower `EDGE_PROM_Z` or `MIN_FILL_M` to explore. |
| Figures do not appear in Jupyter | Use *Kernel > Restart & Run All*; check that the notebook is trusted. Saved PNG files are written regardless. |
| Memory error | Crop the lines with `ROI_CDP` and `ROI_Z_M`, or lower `FIG_DPI`. |
| Results differ slightly between computers | Floating-point differences in SciPy/NumPy versions change the last digits; k-means uses a fixed seed (`UL_SEED`). |
