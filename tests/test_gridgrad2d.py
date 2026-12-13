"""Unit tests for gridgrad2d. Run with:  python -m pytest -q"""
import math
import numpy as np
import pytest

from gridgrad2d import (attributes_2d, gradient_components_2d, per_sample_from_physical, decimate,
                        nrmse, iou, nrmse_reduction, inclination_stats, threshold_transfer,
                        otsu_threshold, runs, close_gaps, drop_short)


def wavy_section(dx=25.0, dz=5.0, nx=120, nz=200, seed=0):
    rng = np.random.default_rng(seed)
    x = np.arange(nx)[:, None] * dx; z = np.arange(nz)[None, :] * dz
    a = np.sin(2 * np.pi * 0.03 * (z + 20 * np.sin(2 * np.pi * x / 1500))) * (1 + 0.5 * (x > nx * dx / 2))
    return a + 0.01 * rng.standard_normal(a.shape)


def test_linear_field_has_known_physical_gradient():
    dx, dz = 10.0, 5.0
    x = np.arange(12)[:, None] * dx; z = np.arange(14)[None, :] * dz
    r = attributes_2d(2 * x + 4 * z, dx, dz, aware=True)
    assert np.allclose(r["thdr"], 2.0, atol=1e-4)
    assert np.allclose(r["asag"], math.hypot(2, 4), atol=1e-4)
    assert np.allclose(r["tdr"], math.atan2(4, 2), atol=1e-5)


def test_per_sample_components_follow_eq6():
    a = wavy_section(); dx, dz = 25.0, 5.0
    gx, gz = gradient_components_2d(a, dx, dz, aware=True)
    gxs, gzs = gradient_components_2d(a, dx, dz, aware=False)
    ex, ez = per_sample_from_physical(gx, gz, dx, dz)
    assert np.allclose(gxs, ex) and np.allclose(gzs, ez)


def test_conventional_thdr_is_aware_thdr_times_dx():
    a = wavy_section(); dx, dz = 25.0, 5.0
    c = attributes_2d(a, dx, dz, aware=False); s = attributes_2d(a, dx, dz, aware=True)
    assert np.allclose(c["thdr"], s["thdr"] * dx, rtol=1e-5)


def test_conventional_tilt_depends_on_aspect_ratio():
    a = wavy_section(); dx, dz = 25.0, 5.0
    gx, gz = gradient_components_2d(a, dx, dz, aware=True)
    c = attributes_2d(a, dx, dz, aware=False); s = attributes_2d(a, dx, dz, aware=True)
    rho = dx / dz
    ok = np.abs(gx) > 1e-3 * np.abs(gx).max()
    assert np.allclose(np.tan(c["tdr"][ok]), np.tan(s["tdr"][ok]) / rho, rtol=1e-3)


def test_sampling_aware_thdr_is_more_grid_invariant():
    a = wavy_section()
    sm, coarse = decimate(a, (2, 1))
    err = {}
    for aware in (False, True):
        ref = attributes_2d(sm, 25.0, 5.0, aware)["thdr"][::2, :]
        est = attributes_2d(coarse, 50.0, 5.0, aware)["thdr"]
        err[aware] = nrmse(ref[2:-2, 2:-2], est[2:-2, 2:-2])
    assert err[True] < err[False]
    assert nrmse_reduction(err[False], err[True]) > 0


def test_metrics_basic_values():
    assert nrmse([1, 2, 3], [1, 2, 3]) == 0
    assert iou([1, 1, 0, 0], [1, 0, 1, 0]) == pytest.approx(1 / 3)
    th = np.full(10, np.pi / 2); gx = np.cos(th); gz = np.sin(th)
    st, _, _ = inclination_stats(gx, gz, np.ones(10), np.ones(10, bool))
    assert st["concentration"] == pytest.approx(1.0) and st["preferred_deg"] == pytest.approx(90.0)


def test_threshold_transfer_detects_scale_shift():
    r = np.random.default_rng(1).random(5000)
    same = threshold_transfer(r, r)
    doubled = threshold_transfer(r, 2 * r)
    assert same["area_ratio"] == pytest.approx(1.0) and same["iou_fixed"] == pytest.approx(1.0)
    assert doubled["area_ratio"] > 2 and doubled["iou_refitted"] == pytest.approx(1.0)


def test_fill_helpers():
    v = np.concatenate([np.random.default_rng(2).normal(0, 0.1, 300), np.random.default_rng(3).normal(2, 0.1, 100)])
    t = otsu_threshold(v)
    assert 0.2 < t < 1.8          # any value between the two populations
    m = np.array([1, 1, 0, 1, 1, 0, 0, 0, 1], bool)
    assert runs(m) == [(0, 2), (3, 5), (8, 9)]
    assert close_gaps(m, 1).tolist()[:5] == [True] * 5
    assert drop_short(m, 2).tolist() == [True, True, False, True, True, False, False, False, False]


def test_synthetic_dataset_files_are_readable():
    """The bundled synthetic dataset has the expected geometry and companion files."""
    from pathlib import Path
    import pandas as pd
    segyio = pytest.importorskip("segyio")
    d = Path(__file__).resolve().parents[1] / "synthetic_data"
    if not (d / "Inline_S1.segy").is_file():
        pytest.skip("synthetic_data not built (python scripts/make_synthetic_dataset.py)")
    for name, ntr in (("Inline_S1", 1201), ("Xline_S2", 801), ("Traverse_S3", 1180)):
        with segyio.open(str(d / f"{name}.segy"), ignore_geometry=True) as f:
            assert f.tracecount == ntr and len(f.samples) == 501
            assert segyio.tools.dt(f) == 5000 and f.samples[0] == 1000
            x = np.asarray(f.attributes(segyio.TraceField.CDP_X)[:]) / 100.0
            y = np.asarray(f.attributes(segyio.TraceField.CDP_Y)[:]) / 100.0
            assert 24.9 < np.median(np.hypot(np.diff(x), np.diff(y))) < 26.0
    w = pd.read_csv(d / "wells.csv"); assert list(w.columns[:3]) == ["name", "x", "y"]
    assert len(pd.read_csv(d / "well_intervals.csv")) == 8
    assert set(pd.read_csv(d / "margins_true.csv").columns) >= {"line", "cdp"}
