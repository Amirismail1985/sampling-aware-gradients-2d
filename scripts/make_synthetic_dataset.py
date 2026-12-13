"""Build the synthetic replacement of the field dataset used in the paper.

The Simian field data (EGPC) cannot be distributed, so this script builds an open dataset
with the same structure and the same file formats, so that every step of the workflow,
including the well check and the scoring against known channel margins, can be run and checked.

What it writes to ``synthetic_data/`` (default):

* ``Inline_S1.segy``, ``Xline_S2.segy``, ``Traverse_S3.segy``: three crossing 2D post-stack
  lines in depth (SEG-Y rev 1, IEEE float, 5 m samples from 1000 to 3500 m, 25 m traces;
  the Traverse has irregular spacing between 25 and 28 m, like the field line).
* ``wells.csv`` and ``well_intervals.csv``: well Synthetic-1 at the crossing of Inline_S1 and
  Traverse_S3, with two gas sands logged at 2125 and 2175 m (the depths of the field well).
* ``margins_true.csv``: CDPs where the margins of the three channel bodies cross each line
  (exact, from the model).
* ``horizon_channel_top.csv``: depth of the top of the channel complex along each line.
* ``model_summary.json``: every model parameter and the random seed.

The model
---------
Layered background impedance with a compaction trend, regional dip and gentle folding,
cut by three stacked, sinuous channel bodies (parabolic cross-sections) between about
2000 and 2250 m. The channel fill is interbedded sand and shale; sands above the gas-water
contact (2190 m) carry gas and have about 26% lower impedance than shale, sands below it about 8%.
Reflectivity is computed on a 1 m grid, convolved with a Ricker wavelet in depth
(peak wavenumber 0.03 cycles per meter, wavelength about 33 m), resampled to 5 m, and
band-limited noise is added (signal-to-noise ratio 12 dB). A short-range random impedance
perturbation (3.5%, correlation about 75 m laterally and 4 m vertically) gives the lateral
roughness of real reflectors.

Usage
-----
python scripts/make_synthetic_dataset.py                  # writes ./synthetic_data
python scripts/make_synthetic_dataset.py --out my_folder --seed 3 --snr-db 8
"""
import argparse, json
from pathlib import Path

import numpy as np
import segyio
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, gaussian_filter

E0, N0 = 600000.0, 1050000.0          # map origin (UTM-like easting and northing, meters)
Z_TOP, Z_BOT, DZ_FINE, DZ = 1000.0, 3500.0, 1.0, 5.0
K_PEAK = 0.03                         # Ricker peak wavenumber, cycles per meter
GWC = 2190.0                          # gas-water contact, meters
HET_AMP, HET_TRACES, HET_DZ_M = 0.035, 3.0, 4.0   # lateral heterogeneity: amplitude, lateral and vertical correlation (traces, meters)
WELL_XY = (E0 + 12000.0, N0 + 10000.0)
GAS_SANDS = [("upper gas sand", 2124.9, 2127.5, 2124.9, 2127.2, 2125.7, 2127.3, 2125.7, 2126.6),
             ("lower gas sand", 2172.9, 2177.4, 2173.4, 2176.8, 2175.1, 2177.4, 2175.1, 2176.6)]
# channel bodies: id, top depth, maximum thickness, half width, lateral offset of the centerline, phase of the meanders
CHANNELS = [dict(id="C1", top=2040.0, thick=170.0, half_width=2400.0, offset=0.0,    phase=0.0),
            dict(id="C2", top=2085.0, thick=150.0, half_width=1500.0, offset=1300.0, phase=1.3),
            dict(id="C3", top=2005.0, thick=120.0, half_width=1200.0, offset=-1500.0, phase=2.4)]
AZ = np.radians(35.0)                  # trend of the channel belt, counter-clockwise from east
BELT_ORIGIN = np.array(WELL_XY)


def line_geometry(rng):
    """Trace coordinates and CDP numbers of the three lines."""
    lines = {}
    x = E0 + np.arange(0, 30000.0 + 1, 25.0); y = np.full_like(x, N0 + 10000.0)
    lines["Inline_S1"] = dict(x=x, y=y, cdp0=1000)
    y = N0 + np.arange(0, 20000.0 + 1, 25.0); x = np.full_like(y, E0 + 20000.0)
    lines["Xline_S2"] = dict(x=x, y=y, cdp0=500)
    # Traverse: through the well along the channel belt, with irregular spacing (25 to 28 m)
    n = 1180
    step = 25.0 + np.clip(np.abs(rng.normal(0.0, 0.55, n - 1)), 0.0, 1.5)   # irregular, as on a crooked line
    for _ in range(6):                                        # six stretches with wider spacing
        a = rng.integers(0, n - 120); step[a:a + rng.integers(40, 110)] = rng.uniform(26.0, 28.4)
    s = np.concatenate([[0.0], np.cumsum(step)])
    s -= s[int(0.4 * n)]                                      # the well lies 40% along the line
    d = np.array([np.cos(AZ + np.radians(12.0)), np.sin(AZ + np.radians(12.0))])
    lines["Traverse_S3"] = dict(x=WELL_XY[0] + s * d[0], y=WELL_XY[1] + s * d[1], cdp0=2000)
    return lines


def centerline(ch):
    """Dense sinuous centerline of one channel body in map coordinates."""
    s = np.arange(-30000.0, 30000.0, 10.0)
    lat = ch["offset"] + 700.0 * np.sin(2 * np.pi * s / 9000.0 + ch["phase"]) + 200.0 * np.sin(2 * np.pi * s / 3100.0 + 2 * ch["phase"])
    u = np.array([np.cos(AZ), np.sin(AZ)]); v = np.array([-np.sin(AZ), np.cos(AZ)])
    return BELT_ORIGIN[None, :] + s[:, None] * u[None, :] + lat[:, None] * v[None, :]


def signed_distance(xy, cl):
    tree = cKDTree(cl); d, k = tree.query(xy)
    k = np.clip(k, 0, len(cl) - 2); t = cl[k + 1] - cl[k]; r = xy - cl[k]
    return d * np.sign(t[:, 0] * r[:, 1] - t[:, 1] * r[:, 0])


def background_log(rng, z):
    """1D layered impedance with a compaction trend (arbitrary units)."""
    zi, imp = [], []; zc = z[0] - 400.0
    while zc < z[-1] + 400.0:
        h = rng.uniform(3.0, 30.0); zi.append(zc); imp.append(rng.normal(0.0, 0.04)); zc += h
    zi, imp = np.array(zi), np.array(imp)
    zz = np.arange(z[0] - 400.0, z[-1] + 400.0, DZ_FINE)
    log = imp[np.searchsorted(zi, zz, side="right") - 1]
    trend = 5.6 + 0.0009 * (zz - 2000.0)
    return zz, trend * (1.0 + log)


def fill_log(rng, z):
    """Sand (True) / shale (False) code of the channel fill along depth, with the two marker gas sands."""
    sand = np.zeros_like(z, bool); zc = z[0]
    while zc < z[-1]:
        h = rng.uniform(2.0, 9.0); is_sand = rng.random() < 0.55
        sand[(z >= zc) & (z < zc + h)] = is_sand; zc += h
    for _, st, sb, *_ in GAS_SANDS:
        sand[(z >= st - 3.0) & (z <= sb + 3.0)] = False      # shale around each marker sand
        sand[(z >= st) & (z <= sb)] = True
    return sand


def build(out, seed=11, snr_db=12.0):
    rng = np.random.default_rng(seed)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    zf = np.arange(Z_TOP - 100.0, Z_BOT + 100.0 + DZ_FINE / 2, DZ_FINE)
    zz_bg, imp_bg = background_log(rng, zf)
    sand_code = fill_log(rng, zf)
    cls = {c["id"]: centerline(c) for c in CHANNELS}
    lines = line_geometry(rng)
    nw = int(round(150.0 / DZ_FINE)); zw = np.arange(-nw, nw + 1) * DZ_FINE
    u = (np.pi * K_PEAK * zw) ** 2; wav = (1 - 2 * u) * np.exp(-u)
    keep = (zf >= Z_TOP - 1e-6) & (zf <= Z_BOT + 1e-6) & (np.round((zf - Z_TOP) / DZ) * DZ == np.round(zf - Z_TOP, 6))
    z_out = zf[keep]
    margins, horizon = [], []
    for name, L in lines.items():
        x, y = L["x"], L["y"]; xy = np.column_stack([x, y]); n = len(x)
        cdp = L["cdp0"] + np.arange(n)
        # structure: regional dip (0.4% to the north-east) and gentle folding
        shift = 0.004 * ((x - E0) * 0.6 + (y - N0) * 0.8) + 25.0 * np.sin(2 * np.pi * (x - E0) / 14000.0) * np.cos(2 * np.pi * (y - N0) / 11000.0)
        imp = np.interp(zf[None, :] - shift[:, None], zz_bg, imp_bg)
        imp *= 1.0 + 0.02 * gaussian_filter1d(rng.standard_normal(n), 40)[:, None]     # mild lateral variation
        het = gaussian_filter(rng.standard_normal(imp.shape), sigma=(HET_TRACES, HET_DZ_M / DZ_FINE))
        imp *= 1.0 + HET_AMP * het / het.std()                                 # short-range heterogeneity (a few hundred meters)
        top_complex = np.full(n, np.nan)
        rw = np.hypot(x - WELL_XY[0], y - WELL_XY[1])
        fsh = 4.0 * np.sin(2 * np.pi * rw / 1700.0)                   # zero at the well, so the logged depths hold there
        for c in CHANNELS:
            d = signed_distance(xy, cls[c["id"]]); hw = c["half_width"]
            inside = np.abs(d) < hw
            base = c["top"] + shift * 0.3 + c["thick"] * (1.0 - (d / hw) ** 2)
            top = c["top"] + shift * 0.3
            body = inside[:, None] & (zf[None, :] >= top[:, None]) & (zf[None, :] <= base[:, None])
            shale = 5.6 + 0.0009 * (zf - 2000.0)
            sc = np.interp(zf[None, :] - fsh[:, None], zf, sand_code.astype(float)) > 0.5   # fill beds wander laterally
            factor = np.where(sc, np.where(zf[None, :] < GWC, 0.74, 0.92), 1.03)
            imp = np.where(body, shale[None, :] * factor, imp)
            top_complex = np.where(inside, np.fmin(top_complex, top), top_complex)
            edge = np.where(np.diff((np.abs(d) < hw).astype(int)) != 0)[0]
            for i in edge:
                margins.append(dict(line=name, cdp=int(cdp[i + 1]), channel=c["id"]))
        refl = np.zeros_like(imp); refl[:, 1:] = (imp[:, 1:] - imp[:, :-1]) / (imp[:, 1:] + imp[:, :-1])
        seis = fftconvolve(refl, wav[None, :], mode="same", axes=1)
        noise = fftconvolve(rng.standard_normal(refl.shape), wav[None, :], mode="same", axes=1)
        noise *= np.std(seis) / np.std(noise) * 10 ** (-snr_db / 20.0)
        data = (seis + noise)[:, keep].astype(np.float32)
        data *= 1.0 / np.percentile(np.abs(data), 99)             # unit-free amplitudes, 99th percentile = 1
        write_segy(out / f"{name}.segy", data, z_out, cdp, x, y, name)
        for i in range(n):
            if np.isfinite(top_complex[i]): horizon.append(dict(line=name, cdp=int(cdp[i]), depth_m=round(float(top_complex[i]), 2)))
        print(f"{name}: {n} traces, {data.shape[1]} samples, spacing median {np.median(np.hypot(np.diff(x), np.diff(y))):.2f} m")
    import pandas as pd
    pd.DataFrame(margins).sort_values(["line", "cdp"]).to_csv(out / "margins_true.csv", index=False)
    pd.DataFrame(horizon).to_csv(out / "horizon_channel_top.csv", index=False)
    pd.DataFrame([dict(name="Synthetic-1", x=WELL_XY[0], y=WELL_XY[1], kb_m=30.0)]).to_csv(out / "wells.csv", index=False)
    rows = []
    for nm, st, sb, gt, gb, rt, rb, pt, pb in GAS_SANDS:
        rows += [("Synthetic-1", nm, "sand", st, sb), ("Synthetic-1", nm, "gas", gt, gb),
                 ("Synthetic-1", nm, "net_res", rt, rb), ("Synthetic-1", nm, "net_pay", pt, pb)]
    pd.DataFrame(rows, columns=["well", "name", "kind", "top_m", "base_m"]).to_csv(out / "well_intervals.csv", index=False)
    summary = dict(seed=seed, snr_db=snr_db, ricker_peak_wavenumber_cpm=K_PEAK, depth_range_m=[Z_TOP, Z_BOT], dz_m=DZ,
                   reflectivity_grid_m=DZ_FINE, gas_water_contact_m=GWC, channels=CHANNELS, belt_azimuth_deg=35.0,
                   well=dict(name="Synthetic-1", x=WELL_XY[0], y=WELL_XY[1]), polarity="SEG normal: impedance increase = positive amplitude",
                   note="Synthetic replacement of the Simian field dataset; not real data.")
    (out / "model_summary.json").write_text(json.dumps(summary, indent=2))
    print("Written to", out.resolve())


def write_segy(path, data, z, cdp, x, y, name):
    spec = segyio.spec(); spec.format = 5; spec.samples = z; spec.tracecount = data.shape[0]
    with segyio.create(str(path), spec) as f:
        txt = {1: f"SYNTHETIC 2D LINE {name} IN DEPTH (METERS) - NOT REAL DATA",
               2: "GENERATED BY scripts/make_synthetic_dataset.py (sampling-aware-gradients-2d)",
               3: f"SAMPLE INTERVAL {DZ:.0f} M (STORED AS {int(DZ * 1000)} IN THE HEADER), FIRST SAMPLE {z[0]:.0f} M",
               4: "CDP BYTE 21, CDP_X BYTE 181, CDP_Y BYTE 185, COORDINATE SCALAR BYTE 71 = -100",
               5: "IEEE FLOAT, SEG NORMAL POLARITY, MIT LICENSE"}
        f.text[0] = segyio.tools.create_text_header(txt)
        f.bin.update(hns=len(z), hdt=int(DZ * 1000), format=5, mfeet=1)
        for i in range(data.shape[0]):
            f.header[i] = {segyio.TraceField.TRACE_SEQUENCE_LINE: i + 1, segyio.TraceField.CDP: int(cdp[i]),
                           segyio.TraceField.SourceGroupScalar: -100,
                           segyio.TraceField.CDP_X: int(round(x[i] * 100)), segyio.TraceField.CDP_Y: int(round(y[i] * 100)),
                           segyio.TraceField.TRACE_SAMPLE_COUNT: len(z), segyio.TraceField.TRACE_SAMPLE_INTERVAL: int(DZ * 1000),
                           segyio.TraceField.DelayRecordingTime: int(round(z[0]))}
            f.trace[i] = data[i]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "synthetic_data"))
    p.add_argument("--seed", type=int, default=11)
    p.add_argument("--snr-db", type=float, default=12.0)
    a = p.parse_args()
    build(a.out, a.seed, a.snr_db)
