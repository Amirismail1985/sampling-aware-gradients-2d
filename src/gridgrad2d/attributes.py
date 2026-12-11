"""Conventional (per-sample) and sampling-aware (per-meter) gradient attributes of a 2D section.

Arrays are indexed ``a[trace, depth]``. ``dx`` is the trace spacing and ``dz`` the vertical
sampling interval, both in meters (paper, Eqs. 1 to 7).
"""
import numpy as np


def gradient_components_2d(a, dx, dz, aware=True):
    """Return (Gx, Gz). Sampling-aware: amplitude per meter (Eq. 1). Conventional: per sample."""
    a = np.asarray(a, dtype=float)
    if aware:
        return np.gradient(a, dx, dz, edge_order=2)
    return np.gradient(a, edge_order=2)


def attributes_2d(a, dx, dz, aware=True):
    """THDR, ASAG, TDR and TAHG of a 2D section (Eqs. 2 to 5).

    ``aware=False`` reproduces the per-sample implementation, in which both intervals are
    taken as one. Second-order central differences are used in the interior and one-sided
    differences at the ends of each axis.
    """
    gx, gz = gradient_components_2d(a, dx, dz, aware)
    thdr = np.abs(gx)
    asag = np.hypot(gx, gz)
    tdr = np.arctan2(gz, thdr)
    hx, hz = gradient_components_2d(thdr, dx, dz, aware)
    tahg = np.arctan2(hz, np.abs(hx))
    return {"thdr": thdr.astype(np.float32), "asag": asag.astype(np.float32),
            "tdr": tdr.astype(np.float32), "tahg": tahg.astype(np.float32)}


def per_sample_from_physical(gx, gz, dx, dz):
    """Per-sample components from physical ones (Eq. 6): Gx^s = dx Gx, Gz^s = dz Gz."""
    return np.asarray(gx) * dx, np.asarray(gz) * dz
