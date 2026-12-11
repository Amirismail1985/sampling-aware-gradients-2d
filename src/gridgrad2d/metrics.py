"""Agreement measures (Eqs. 8 to 10) and the threshold-transfer test (Test D)."""
import numpy as np


def nrmse(a, b):
    """Normalized RMS error ||a - b|| / ||a|| (Eq. 8); a is the reference."""
    a = np.asarray(a, dtype=float).ravel(); b = np.asarray(b, dtype=float).ravel()
    den = np.linalg.norm(a)
    return float(np.linalg.norm(a - b) / den) if den > 0 else float("nan")


def correlation(a, b):
    """Pearson correlation of two arrays."""
    a = np.asarray(a, dtype=float).ravel(); b = np.asarray(b, dtype=float).ravel()
    if a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def nrmse_reduction(nrmse_conv, nrmse_aware):
    """Percentage reduction 100 x (1 - NRMSE_aware / NRMSE_conv)."""
    return 100.0 * (1.0 - nrmse_aware / nrmse_conv)


def iou(p, q):
    """Intersection over union of two boolean masks (Eq. 10)."""
    p = np.asarray(p, bool); q = np.asarray(q, bool)
    u = np.logical_or(p, q).sum()
    return float(np.logical_and(p, q).sum() / u) if u else float("nan")


def inclination_stats(gx, gz, w, mask):
    """Second-harmonic concentration index (Eq. 9) and preferred inclination (degrees).

    The inclination theta = atan2(Gz, Gx) modulo 180 degrees is 0 for lateral and 90 for
    vertical amplitude change. Returns (dict, theta, weights).
    """
    th = np.arctan2(gz[mask], gx[mask]) % np.pi
    wt = w[mask]
    if wt.size == 0 or np.sum(wt) == 0:
        return dict(concentration=float("nan"), preferred_deg=float("nan")), th, wt
    s = np.sum(wt * np.exp(2j * th))
    return (dict(concentration=float(np.abs(s) / np.sum(wt)),
                 preferred_deg=float((np.degrees(np.angle(s)) / 2.0) % 180.0)), th, wt)


def threshold_transfer(reference, coarse, percentile=95.0):
    """Test D: apply the reference threshold unchanged to the coarse-grid attribute.

    Both inputs are the attribute values at coincident points inside the analysis window.
    Returns the IoU with the fixed threshold, the IoU with a threshold refitted on the
    coarse grid (the pattern-only ceiling) and the flagged-area ratio.
    """
    r = np.asarray(reference, float); e = np.asarray(coarse, float)
    t = np.percentile(r, percentile)
    m_ref, m_fix = r > t, e > t
    m_refit = e > np.percentile(e, percentile)
    return dict(iou_fixed=iou(m_ref, m_fix), iou_refitted=iou(m_ref, m_refit),
                area_ratio=float(m_fix.sum() / max(m_ref.sum(), 1)))
