"""Candidate channel fill along a line from a 1D profile (Section 3.4)."""
import numpy as np


def otsu_threshold(v, bins=128):
    """Otsu threshold of a 1D sample: the value that maximizes the between-class variance."""
    h, edges = np.histogram(v, bins=bins)
    p = h / h.sum(); mids = 0.5 * (edges[:-1] + edges[1:])
    w0 = np.cumsum(p); w1 = 1.0 - w0; m0 = np.cumsum(p * mids)
    with np.errstate(divide="ignore", invalid="ignore"):
        between = (m0[-1] * w0 - m0) ** 2 / (w0 * w1)
    return float(mids[np.nanargmax(between)])


def robust_z(v, ok):
    """(v - median) / (1.4826 MAD), using the samples where ok is True."""
    med = np.median(v[ok]); mad = max(1.4826 * np.median(np.abs(v[ok] - med)), 1e-12)
    return (v - med) / mad


def runs(mask):
    """(start, stop) index pairs of the True runs of a boolean vector; stop is exclusive."""
    d = np.diff(np.concatenate([[0], np.asarray(mask).astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def close_gaps(mask, max_gap):
    """Close gaps of at most max_gap samples between True runs."""
    out = np.asarray(mask, bool).copy(); rr = runs(out)
    for (_, b0), (a1, _) in zip(rr[:-1], rr[1:]):
        if a1 - b0 <= max_gap:
            out[b0:a1] = True
    return out


def drop_short(mask, min_len):
    """Remove True runs shorter than min_len samples."""
    out = np.zeros(len(mask), bool)
    for s0, s1 in runs(mask):
        if s1 - s0 >= min_len:
            out[s0:s1] = True
    return out
