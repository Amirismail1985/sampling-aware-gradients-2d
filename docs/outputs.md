# Outputs

Every run writes its results to the output folder (default `output/<mode>/`). Tables are saved as CSV and, if `TABLE_IMAGES = True`, also as PNG. Figures are saved in the formats of `FIG_FORMATS` at `FIG_DPI`. `<line>` is the line name taken from the SEG-Y file name.

| File | Content | Paper |
|---|---|---|
| `run_settings.json` | Every parameter of the run | – |
| `Table_line_geometry.csv`, `line_geometry.csv` | Traces, CDP range, trace spacing and its variation, depth sampling | Table S1 |
| `Table_bandwidth.csv`, `FigBW_wavenumber_spectra.png` | Spectral centroid, −6 dB band, k90, Nyquist wavenumbers | Table S1, Fig. 4 |
| `Line_<line>_quicklook.png` | Section with CDP numbers and distance, for reading positions | Fig. 3 |
| `Table_attribute_summary.csv` | Median and 99th percentile of each attribute in both versions | Table S3 |
| `Sections_<line>_conventional_vs_aware.png`, `Sections_<line>_sampling_aware.png` | Attribute sections | Fig. 5 |
| `Table_A_cross_grid_invariance_mean.csv` (`_mean_ROI`) | Test A, mean over lines and cases (window; whole section) | Table 1 |
| `Table_A_cross_grid_invariance_by_case.csv`, `Table_A_by_case_mean_sd_across_lines.csv`, `A_cross_grid_invariance.csv` | Test A by line and case | Table S4 |
| `FigA_cross_grid_invariance.png` | Test A summary | Fig. 6 |
| `ErrorSections_<line>_<case>.png` | Where the coarse-grid attribute departs from the reference | Fig. 7 |
| `Table_B_gradient_inclination.csv`, `B_gradient_inclination.csv`, `FigB_gradient_inclination.png` | Test B | Table S5, Fig. 8 |
| `Table_C_vertical_scale_sensitivity.csv`, `C_vertical_scale_sensitivity.csv`, `FigC_vertical_scale_sensitivity.png` | Test C | Table S6, Fig. 9 |
| `Table_E_threshold_transfer.csv`, `E_threshold_transfer.csv`, `FigE_threshold_transfer.png` | Threshold transfer (Test D of the paper) | Table 2, Fig. 10 |
| `Table_E_between_line_comparability.csv` | Median attribute divided by window RMS, per line | Table S7 |
| `Table_D_profile_correlations.csv`, `FigD_profiles_<line>.png` | Window profiles and their correlations | Table S8, Fig. 11 |
| `Table_D_margin_scores.csv`, `Table_D_margin_AP_by_grid.csv`, `FigD_margin_scores.png` | Margin scores (only with known or interpreted margins; the synthetic run uses the model margins) | – |
| `Table_CH_fill_segments.csv`, `Table_CH_margins_vs_boundaries.csv`, `FigCH_channel_candidates_<line>.png` | Candidate fill, transitions and THDR support | Tables S9, S10, Figs. 12–14 |
| `Table_UL_fill_cover.csv`, `Table_UL_method_agreement.csv`, `Table_UL_segments.csv`, `Table_UL_silhouette.csv`, `FigUL_clusters_<line>.png` | Clustering on the recorded grid | Table 3, Figs. 15–16 |
| `Table_UL_grid_transfer.csv`, `Table_UL_grid_transfer_IoU_sd.csv`, `UL_grid_transfer.csv`, `FigUL_agreement_and_transfer.png` | Grid-transfer test of the clustering | Table 4, Fig. 17 |
| `Table_Well_positions.csv`, `Table_Well_intervals.csv`, well-profile figures | Well check, including the datum test | Tables S11–S13, Fig. 18 |
| `<line>_thdr_aware.npy`, `<line>_thdr_conv.npy`, `<line>_asag_aware.npy` | Attribute sections as NumPy arrays (optional SEG-Y with `EXPORT_SEGY = True`) | – |
| `executed_notebook.ipynb` | The notebook with all outputs, when run with `scripts/run_notebook.py` | – |

Well outputs appear only when a well lies within `WELL_MAX_OFFSET_M` of a line, so the synthetic run does not produce them.
