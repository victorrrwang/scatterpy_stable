"""
High-level scatter plotting interface.

This module provides the FastScatterPlot class which offers a matplotlib-like
interface for creating high-performance scatter plots.
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from .core import scatter_points_rgba, apply_gaussian_kernel, create_color_array


class FastScatterPlot:
    """
    High-performance scatter plot renderer.
    
    This class provides a fast alternative to matplotlib's scatter plot
    for large datasets by using C extensions and bitmap rendering.
    """
    
    def __init__(self, width=1024, height=1024, dpi=100):
        """
        Initialize the scatter plot renderer.
        
        Parameters:
        -----------
        width : int
            Width of the plot in pixels
        height : int  
            Height of the plot in pixels
        dpi : int
            Dots per inch for display purposes
        """
        self.width = width
        self.height = height
        self.dpi = dpi
        self.x_lim = None
        self.y_lim = None
        self.bitmap = None
        
    def scatter(self, x, y, color=None, alpha=128, blur_sigma=0.0):
        """
        Create a scatter plot from x, y coordinates.
        
        Parameters:
        -----------
        x : array-like
            X coordinates of points
        y : array-like
            Y coordinates of points
        color : str, tuple, or array-like, optional
            Color specification. Can be a single color or array of colors.
        alpha : int
            Alpha transparency value (0-255)
        blur_sigma : float
            Standard deviation for Gaussian blur. 0 means no blur.
            
        Returns:
        --------
        self : FastScatterPlot
            Returns self for method chaining
        """
        # Convert to numpy arrays
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        
        if len(x) != len(y):
            raise ValueError("x and y must have the same length")
        
        # Create xy coordinate array
        xy = np.column_stack([x, y])
        
        # Set limits if not already set
        if self.x_lim is None:
            margin_x = (x.max() - x.min()) * 0.05
            self.x_lim = (x.min() - margin_x, x.max() + margin_x)
        if self.y_lim is None:
            margin_y = (y.max() - y.min()) * 0.05
            self.y_lim = (y.min() - margin_y, y.max() + margin_y)
        
        # Create color array
        rgba = create_color_array(len(x), color, alpha)
        
        # Render points to bitmap
        self.bitmap = scatter_points_rgba(
            xy, rgba, self.x_lim, self.y_lim, self.width, self.height
        )
        
        # Apply blur if requested
        if blur_sigma > 0:
            self.bitmap = apply_gaussian_kernel(self.bitmap, blur_sigma)
        
        return self
    
    def set_xlim(self, x_min, x_max):
        """Set x-axis limits."""
        self.x_lim = (float(x_min), float(x_max))
        return self
    
    def set_ylim(self, y_min, y_max):
        """Set y-axis limits."""
        self.y_lim = (float(y_min), float(y_max))
        return self
    
    def show(self, title=None, xlabel=None, ylabel=None, figsize=None):
        """
        Display the scatter plot using matplotlib.
        
        Parameters:
        -----------
        title : str, optional
            Plot title
        xlabel : str, optional
            X-axis label
        ylabel : str, optional
            Y-axis label
        figsize : tuple, optional
            Figure size in inches
        """
        if self.bitmap is None:
            raise ValueError("No data to plot. Call scatter() first.")
        
        # Create figure
        if figsize is None:
            figsize = (self.width / self.dpi, self.height / self.dpi)
        
        fig, ax = plt.subplots(figsize=figsize, dpi=self.dpi)
        
        # Convert bitmap to PIL Image and then to matplotlib format
        # Note: PIL expects RGBA in different order than our bitmap
        img_data = self.bitmap.copy()
        img = Image.fromarray(img_data, 'RGBA')
        
        # Display the image
        ax.imshow(img, extent=[self.x_lim[0], self.x_lim[1], 
                              self.y_lim[0], self.y_lim[1]], 
                 aspect='auto', origin='lower')
        
        # Set labels and title
        if xlabel:
            ax.set_xlabel(xlabel)
        if ylabel:
            ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title)
        
        # Set limits
        ax.set_xlim(self.x_lim)
        ax.set_ylim(self.y_lim)
        
        plt.tight_layout()
        plt.show()
        
        return self
    
    def save(self, filename, title=None, xlabel=None, ylabel=None, figsize=None, dpi=None):
        """
        Save the scatter plot to a file.
        
        Parameters:
        -----------
        filename : str
            Output filename
        title : str, optional
            Plot title
        xlabel : str, optional
            X-axis label
        ylabel : str, optional
            Y-axis label
        figsize : tuple, optional
            Figure size in inches
        dpi : int, optional
            Resolution for saved image
        """
        if self.bitmap is None:
            raise ValueError("No data to plot. Call scatter() first.")
        
        # Create figure
        if figsize is None:
            figsize = (self.width / self.dpi, self.height / self.dpi)
        if dpi is None:
            dpi = self.dpi
        
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        
        # Convert bitmap to PIL Image
        img_data = self.bitmap.copy()
        img = Image.fromarray(img_data, 'RGBA')
        
        # Display the image
        ax.imshow(img, extent=[self.x_lim[0], self.x_lim[1], 
                              self.y_lim[0], self.y_lim[1]], 
                 aspect='auto', origin='lower')
        
        # Set labels and title
        if xlabel:
            ax.set_xlabel(xlabel)
        if ylabel:
            ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title)
        
        # Set limits
        ax.set_xlim(self.x_lim)
        ax.set_ylim(self.y_lim)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=dpi, bbox_inches='tight')
        plt.close()
        
        return self
    
    def get_bitmap(self):
        """
        Get the raw RGBA bitmap data.
        
        Returns:
        --------
        numpy.ndarray
            RGBA bitmap of shape (height, width, 4)
        """
        return self.bitmap.copy() if self.bitmap is not None else None


def quick_scatter(x, y, color=None, alpha=128, blur_sigma=0.0, 
                 width=1024, height=1024, title=None, xlabel=None, ylabel=None):
    """
    Quick scatter plot function for convenience.
    
    Parameters:
    -----------
    x, y : array-like
        Point coordinates
    color : str, tuple, or array-like, optional
        Color specification
    alpha : int
        Alpha transparency (0-255)
    blur_sigma : float
        Gaussian blur standard deviation
    width, height : int
        Plot dimensions in pixels
    title, xlabel, ylabel : str, optional
        Plot labels
        
    Returns:
    --------
    FastScatterPlot
        The scatter plot object
    """
    plot = FastScatterPlot(width, height)
    plot.scatter(x, y, color, alpha, blur_sigma)
    plot.show(title, xlabel, ylabel)
    return plot 