# Synthetic field dataset (`synthetic_data/`)

The Simian field data used in the paper belong to the Egyptian General Petroleum Corporation (EGPC) and cannot be shared. `synthetic_data/` is an open replacement with the **same structure and file formats**, so that anyone can run every step of the workflow, including the parts that need field-type inputs: reading SEG-Y files with irregular trace spacing, the well check, and scoring the attributes against channel margins (which are exactly known here). It is **not real data**, and its numbers will not reproduce those of the paper.

## Run it

```bash
python scripts/run_notebook.py --mode dataset
```

or set `MODE = "dataset"` in Step 2 of `notebooks/gridgrad2d_workflow.ipynb`. The notebook then reads the three SEG-Y lines, `wells.csv`, `well_intervals.csv` and `margins_true.csv` from `synthetic_data/` and treats them exactly like field data. A run takes a few minutes and writes about 115 tables and figures to `output/dataset/`.

To rebuild the dataset (or a variant with another seed or noise level):

```bash
python scripts/make_synthetic_dataset.py                      # same files as distributed (seed 11, 12 dB)
python scripts/make_synthetic_dataset.py --seed 3 --snr-db 6 --out my_variant
```

## Files

| File | Content |
|---|---|
| `Inline_S1.segy` | E–W line, 1201 traces, CDP 1000–2200, 25.00 m spacing, 30 km |
| `Xline_S2.segy` | N–S line, 801 traces, CDP 500–1300, 25.00 m spacing, 20 km |
| `Traverse_S3.segy` | Arbitrary line along the channel belt, 1180 traces, CDP 2000–3179, irregular spacing 25.0–28.3 m (median 25.5 m), like the field Traverse (25.0–28.4 m) |
| `wells.csv` | Well Synthetic-1 (name, x, y, kb_m), at the crossing of Inline_S1 and Traverse_S3 |
| `well_intervals.csv` | Two gas sands (upper 2124.9–2127.5 m, lower 2172.9–2177.4 m) with sand, gas, net reservoir and net pay intervals |
| `margins_true.csv` | CDPs where the margins of the three channel bodies cross each line (line, cdp, channel) |
| `horizon_channel_top.csv` | Depth of the top of the channel complex along each line (line, cdp, depth_m), for the horizon-window option |
| `model_summary.json` | All model parameters and the random seed |

**SEG-Y format:** rev 1, IEEE float, 501 samples from 1000 to 3500 m at 5 m (stored as 5000 in the sample-interval field, the usual convention for depth data), CDP number in byte 21, CDP_X and CDP_Y in bytes 181 and 185 with scalar −100 in byte 71, measurement system meters. Amplitudes are unit-free (99th percentile = 1). SEG normal polarity: an impedance increase gives a positive amplitude.

## The model

* **Background:** layered impedance (beds 3 to 30 m thick, ±4%) on a compaction trend, with a regional dip of 0.4% and gentle folding, and a short-range random perturbation (3.5%, correlation about 75 m along the line and 4 m in depth) that gives the lateral roughness of real reflectors.
* **Channel complex:** three stacked, sinuous channel bodies with parabolic cross-sections, tops at 2005 to 2085 m, up to 170 m thick and 2.4 to 4.8 km wide, trending N55°E. The fill is interbedded sand and shale whose beds wander laterally by a few meters.
* **Fluids:** sands above the gas–water contact at 2190 m carry gas (impedance 26% below the shale); sands below it carry brine (8% below). The two logged gas sands are continuous beds that sit at their logged depths at the well.
* **Seismic:** reflectivity on a 1 m grid, convolved with a Ricker wavelet in depth (peak wavenumber 0.03 cycles per meter, wavelength about 33 m), resampled to 5 m, with band-limited noise at a signal-to-noise ratio of 12 dB.

The geometry mirrors the field case: the vertical k90 lies at half the Nyquist wavenumber (as on the Simian lines), the gas-channel window of the paper (1950–2250 m) contains the channel complex, the Traverse runs along the channel belt, and the well lies on two of the three lines, inside the channel fill.

## Typical results (seed 11)

| Quantity | Synthetic dataset | Simian lines (paper) |
|---|---|---|
| Vertical k90 / Nyquist | 0.50 | 0.52–0.55 |
| Mean NRMSE reduction, THDR | 67% | 63% |
| THDR threshold, doubled trace spacing: flagged area (conventional / sampling-aware) | 4.9× / 0.6× | 2.3–2.4× / 0.67–0.72× |
| ASAG when the depth sampling is coarsened | worse in the sampling-aware version | worse in the sampling-aware version |
| k-means transfer to doubled trace spacing, IoU (conventional / sampling-aware gradient features) | 0.87–0.88 / 0.98–0.99 | 0.18–0.32 / 0.74–0.76 |
| Well inside the candidate fill on both lines | yes | yes |

The direction of every effect matches the field case; the sizes differ because the synthetic geology is simpler. Use the dataset to learn, test and check the workflow, not to reproduce the numbers of the paper.
