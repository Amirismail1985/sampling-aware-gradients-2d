"""gridgrad2d: sampling-aware gradient attributes and grid-dependence tests for 2D seismic lines.

The functions here are the core of the workflow in ``notebooks/gridgrad2d_workflow.ipynb``.
They are kept in a module so that they can be imported, reused and unit tested.
"""
from .attributes import attributes_2d, gradient_components_2d, per_sample_from_physical
from .grids import smooth_for_decimation, decimate, crop_border
from .metrics import nrmse, correlation, iou, nrmse_reduction, inclination_stats, threshold_transfer
from .fill import otsu_threshold, robust_z, runs, close_gaps, drop_short

__version__ = "1.0.0"
__all__ = [
    "attributes_2d", "gradient_components_2d", "per_sample_from_physical",
    "smooth_for_decimation", "decimate", "crop_border",
    "nrmse", "correlation", "iou", "nrmse_reduction", "inclination_stats", "threshold_transfer",
    "otsu_threshold", "robust_z", "runs", "close_gaps", "drop_short",
]
