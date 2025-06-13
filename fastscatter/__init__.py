"""
FastScatter - High-performance scatter plotting for large datasets

This package provides optimized scatter plotting capabilities using C extensions
and numpy for handling millions of points efficiently.
"""

from .scatter import FastScatterPlot, quick_scatter
from .core import scatter_points_rgba, apply_gaussian_kernel

__version__ = '0.1.0'
__all__ = ['FastScatterPlot', 'quick_scatter', 'scatter_points_rgba', 'apply_gaussian_kernel'] 