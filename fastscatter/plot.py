"""
FastScatterPlot class for high-performance scatter plotting.

This module provides a matplotlib-like interface for creating scatter plots
with optimized C backend for handling millions of points efficiently.
"""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from .core import (
    scatter_points_hyper_fast, scatter_points_fast, scatter_points_rgbwt, 
    rgbwt_to_rgba, create_color_array,
    scatter_points_ultra_optimized, scatter_points_zero_copy, FastScatterBuffer
)


class FastScatterPlot:
    """
    High-performance scatter plot renderer with multiple optimization backends.
    
    This class provides a simple interface for creating scatter plots with
    millions of points using optimized C code. It offers multiple backends
    with different performance/quality trade-offs:
    
    - 'ultra_optimized': Maximum performance using numpy memory layout (Target: <0.3s for 10M points)
    - 'zero_copy': Fastest with pre-allocated buffers (Target: <0.25s for 10M points)  
    - 'hyper_fast': Scattermore-inspired simplified blending (Target: <0.4s for 10M points)
    - 'fast': Balanced performance and quality
    - 'accurate': Highest quality alpha blending
    
    Example:
    --------
    >>> plot = FastScatterPlot(1024, 1024, backend='ultra_optimized')
    >>> plot.scatter(x, y, color='blue', alpha=128)
    >>> plot.save('output.png')
    """
    
    def __init__(self, width, height, backend='ultra_optimized'):
        """
        Initialize FastScatterPlot.
        
        Parameters:
        -----------
        width, height : int
            Image dimensions in pixels
        backend : str, default='ultra_optimized'
            Rendering backend to use:
            - 'ultra_optimized': Maximum performance with numpy optimization
            - 'zero_copy': Fastest with buffer reuse
            - 'hyper_fast': Scattermore-style simplified blending  
            - 'fast': Balanced performance/quality
            - 'accurate': Highest quality
        """
        self.width = width
        self.height = height
        self.backend = backend
        self.image = None
        
        # Initialize persistent buffer for zero_copy backend
        if backend == 'zero_copy':
            self._buffer = FastScatterBuffer(width, height)
        else:
            self._buffer = None
        
        # Pre-allocate output buffer for ultra_optimized backend
        if backend == 'ultra_optimized':
            self._output_buffer = np.zeros((height, width, 4), dtype=np.uint8, order='C')
        else:
            self._output_buffer = None
    
    def scatter(self, x, y, color='blue', alpha=128):
        """
        Add scatter points to the plot.
        
        Parameters:
        -----------
        x, y : array-like
            Point coordinates
        color : str, tuple, or array-like
            Point colors. Can be:
            - Color name ('red', 'blue', etc.)
            - Hex string ('#FF0000')
            - RGB tuple (255, 0, 0)
            - Array of colors for each point
        alpha : int or array-like, default=128
            Alpha transparency (0-255)
        """
        # Convert to numpy arrays
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        
        if len(x) != len(y):
            raise ValueError("x and y must have the same length")
        
        # Create coordinate array
        xy = np.column_stack([x, y])
        
        # Ensure contiguous memory layout for optimal performance
        if not xy.flags['C_CONTIGUOUS']:
            xy = np.ascontiguousarray(xy)
        
        # Create color array
        rgba = create_color_array(len(x), color, alpha)
        
        # Ensure contiguous memory layout
        if not rgba.flags['C_CONTIGUOUS']:
            rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
        
        # Calculate data bounds
        x_min, x_max = float(x.min()), float(x.max())
        y_min, y_max = float(y.min()), float(y.max())
        
        # Add small padding to avoid edge effects
        x_range = x_max - x_min
        y_range = y_max - y_min
        padding = 0.01
        x_min -= x_range * padding
        x_max += x_range * padding
        y_min -= y_range * padding
        y_max += y_range * padding
        
        # Render using selected backend
        if self.backend == 'ultra_optimized':
            if self._output_buffer is not None:
                self.image = scatter_points_zero_copy(
                    xy, rgba, x_min, x_max, y_min, y_max, 
                    self.width, self.height, self._output_buffer
                )
            else:
                self.image = scatter_points_ultra_optimized(
                    xy, rgba, x_min, x_max, y_min, y_max, self.width, self.height
                )
        elif self.backend == 'zero_copy':
            self.image = self._buffer.scatter(xy, rgba, x_min, x_max, y_min, y_max)
        elif self.backend == 'hyper_fast':
            self.image = scatter_points_hyper_fast(
                xy, rgba, x_min, x_max, y_min, y_max, self.width, self.height
            )
        elif self.backend == 'fast':
            self.image = scatter_points_fast(
                xy, rgba, x_min, x_max, y_min, y_max, self.width, self.height
            )
        elif self.backend == 'accurate':
            rgbwt = scatter_points_rgbwt(
                xy, rgba, x_min, x_max, y_min, y_max, self.width, self.height
            )
            self.image = rgbwt_to_rgba(rgbwt)
        else:
            raise ValueError(f"Unknown backend: {self.backend}")
    
    def save(self, filename, title=None, xlabel=None, ylabel=None, dpi=100):
        """
        Save the scatter plot to a file.
        
        Parameters:
        -----------
        filename : str
            Output filename
        title : str, optional
            Plot title
        xlabel, ylabel : str, optional
            Axis labels
        dpi : int, default=100
            Output resolution
        """
        if self.image is None:
            raise ValueError("No data to save. Call scatter() first.")
        
        # Convert to PIL Image and save
        pil_image = Image.fromarray(self.image, 'RGBA')
        
        if any([title, xlabel, ylabel]):
            # Create matplotlib figure for labels
            fig, ax = plt.subplots(figsize=(self.width/dpi, self.height/dpi), dpi=dpi)
            ax.imshow(self.image, origin='lower', extent=[0, 1, 0, 1])
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            
            if title:
                ax.set_title(title)
            if xlabel:
                ax.set_xlabel(xlabel)
            if ylabel:
                ax.set_ylabel(ylabel)
            
            plt.tight_layout()
            plt.savefig(filename, dpi=dpi, bbox_inches='tight')
            plt.close()
        else:
            pil_image.save(filename)
    
    def show(self):
        """Display the scatter plot using matplotlib."""
        if self.image is None:
            raise ValueError("No data to show. Call scatter() first.")
        
        plt.figure(figsize=(10, 10))
        plt.imshow(self.image, origin='lower')
        plt.axis('off')
        plt.show()
    
    def get_image(self):
        """
        Get the rendered image as a numpy array.
        
        Returns:
        --------
        ndarray, shape (height, width, 4), dtype=uint8
            RGBA image array
        """
        if self.image is None:
            raise ValueError("No data available. Call scatter() first.")
        
        # Return copy for zero_copy backend to avoid modification
        if self.backend == 'zero_copy':
            return self._buffer.get_copy()
        else:
            return self.image.copy()


def quick_scatter(x, y, color='blue', alpha=128, width=1024, height=1024, 
                 backend='ultra_optimized', filename=None):
    """
    Quick scatter plot function for immediate plotting.
    
    Parameters:
    -----------
    x, y : array-like
        Point coordinates
    color : str, tuple, or array-like, default='blue'
        Point colors
    alpha : int, default=128
        Alpha transparency (0-255)
    width, height : int, default=1024
        Image dimensions
    backend : str, default='ultra_optimized'
        Rendering backend
    filename : str, optional
        If provided, save to this file
        
    Returns:
    --------
    ndarray : The rendered image
    """
    plot = FastScatterPlot(width, height, backend=backend)
    plot.scatter(x, y, color=color, alpha=alpha)
    
    if filename:
        plot.save(filename)
    
    return plot.get_image()


# ... existing code ... 