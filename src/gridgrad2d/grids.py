"""Decimation used in the grid-dependence tests (Test A)."""
import numpy as np
from scipy.ndimage import gaussian_filter1d


def smooth_for_decimation(a, factors, antialias=True):
    """Gaussian anti-alias filter, standard deviation 0.5 x factor, on every decimated axis."""
    if not antialias:
        return a
    out = a
    for ax, fac in enumerate(factors):
        if fac > 1:
            out = gaussian_filter1d(out, sigma=0.5 * fac, axis=ax, mode="nearest")
    return out


def decimate(a, factors, antialias=True):
    """Return (smoothed full-resolution section, decimated section).

    The reference attributes are computed on the smoothed section and sampled at the
    coincident points, so that differences reflect the grid and not the filter.
    """
    sm = smooth_for_decimation(a, factors, antialias)
    return sm, np.ascontiguousarray(sm[::factors[0], ::factors[1]])


def crop_border(a, b, m=2):
    """Remove m samples at each edge of two arrays of equal shape."""
    s = tuple(slice(m, n - m) for n in a.shape)
    return a[s], b[s]
