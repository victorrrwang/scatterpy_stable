"""
FastScatter - Ultra-fast scatter plotting for Python

This package provides optimized scatter plotting capabilities using C extensions
and numpy for handling millions of points efficiently.
"""

import numpy as np
from .core import FastScatterPlot, scatter

# Create a global instance for matplotlib-like interface
_plot = FastScatterPlot()

def scatter(x, y, colors=None, alpha=0.5, color='blue', **kwargs):
    """Quick scatter plot function similar to matplotlib.pyplot.scatter."""
    return _plot.scatter(x, y, colors=colors, alpha=alpha, color=color, **kwargs)

def show():
    """Display the current plot."""
    return _plot.show()

def set_title(title, **kwargs):
    """Set the plot title."""
    return _plot.set_title(title, **kwargs)

def set_xlabel(label, **kwargs):
    """Set the x-axis label."""
    return _plot.set_xlabel(label, **kwargs)

def set_ylabel(label, **kwargs):
    """Set the y-axis label."""
    return _plot.set_ylabel(label, **kwargs)

def grid(visible=True, **kwargs):
    """Show/hide the grid."""
    return _plot.grid(visible, **kwargs)

def save(filename, dpi=None):
    """Save the plot to a file."""
    return _plot.save(filename, dpi=dpi)

__version__ = "0.2.0"
__all__ = ['FastScatterPlot', 'scatter', 'show', 'set_title', 'set_xlabel', 
           'set_ylabel', 'grid', 'save'] 