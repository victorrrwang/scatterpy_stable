"""
High-level FastScatter plotting interface optimized for maximum performance.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from .core import scatter_points_fast, scatter_points_rgbwt, rgbwt_to_rgba


class FastScatterPlot:
    """
    Ultra-fast scatter plot renderer using RGBWT optimization.
    
    This class provides a high-level interface for creating scatter plots
    with exceptional performance, capable of rendering millions of points
    in milliseconds.
    """
    
    def __init__(self, width=1024, height=1024, dpi=100):
        """
        Initialize FastScatterPlot.
        
        Parameters:
        -----------
        width : int
            Plot width in pixels
        height : int  
            Plot height in pixels
        dpi : int
            Dots per inch for output
        """
        self.width = width
        self.height = height
        self.dpi = dpi
        
        # Plot bounds (will be set when scatter is called)
        self.x_min = None
        self.x_max = None
        self.y_min = None
        self.y_max = None
        
        # Internal RGBWT buffer for ultra-fast rendering
        self._rgbwt = None
        self._has_data = False
    
    def set_xlim(self, x_min, x_max):
        """Set x-axis limits."""
        self.x_min = float(x_min)
        self.x_max = float(x_max)
    
    def set_ylim(self, y_min, y_max):
        """Set y-axis limits."""
        self.y_min = float(y_min)
        self.y_max = float(y_max)
    
    def scatter(self, x, y, color='blue', alpha=128, **kwargs):
        """
        Add scatter points to the plot.
        
        Parameters:
        -----------
        x, y : array-like
            Point coordinates
        color : str, tuple, or array-like
            Point color(s)
        alpha : int or array-like
            Alpha values (0-255)
        **kwargs : dict
            Additional arguments (ignored for performance)
        """
        # Convert to numpy arrays
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        
        if len(x) != len(y):
            raise ValueError("x and y must have the same length")
        
        # Set bounds automatically if not set
        if self.x_min is None:
            self.x_min = np.min(x)
            self.x_max = np.max(x)
        if self.y_min is None:
            self.y_min = np.min(y)
            self.y_max = np.max(y)
        
        # Prepare coordinates
        xy = np.column_stack([x, y])
        
        # Handle colors
        if isinstance(color, str):
            # Single color string
            rgba_color = to_rgba(color)
            rgba = np.array([int(c * 255) for c in rgba_color[:3]] + [alpha], dtype=np.uint8)
        elif isinstance(color, (tuple, list)) and len(color) in [3, 4]:
            # Single RGB or RGBA tuple
            if len(color) == 3:
                rgba = np.array([int(c * 255) for c in color] + [alpha], dtype=np.uint8)
            else:
                rgba = np.array([int(c * 255) for c in color], dtype=np.uint8)
        elif hasattr(color, '__len__') and len(color) == len(x):
            # Array of colors
            if hasattr(color[0], '__len__'):
                # Array of RGB/RGBA tuples
                rgba = np.array([[int(c * 255) for c in row] for row in color], dtype=np.uint8)
                if rgba.shape[1] == 3:
                    # Add alpha channel
                    if hasattr(alpha, '__len__'):
                        alpha_col = np.array(alpha, dtype=np.uint8).reshape(-1, 1)
                    else:
                        alpha_col = np.full((len(rgba), 1), alpha, dtype=np.uint8)
                    rgba = np.hstack([rgba, alpha_col])
            else:
                # Array of color strings or single values
                rgba_list = []
                for i, c in enumerate(color):
                    if isinstance(c, str):
                        rgba_color = to_rgba(c)
                        a = alpha[i] if hasattr(alpha, '__len__') else alpha
                        rgba_list.append([int(ch * 255) for ch in rgba_color[:3]] + [a])
                    else:
                        a = alpha[i] if hasattr(alpha, '__len__') else alpha
                        rgba_list.append([int(c * 255), int(c * 255), int(c * 255), a])
                rgba = np.array(rgba_list, dtype=np.uint8)
        else:
            raise ValueError("Invalid color specification")
        
        # Render using ultra-fast RGBWT
        if self._rgbwt is None:
            # First scatter call - create RGBWT buffer
            self._rgbwt = scatter_points_rgbwt(
                xy, rgba, self.x_min, self.x_max, self.y_min, self.y_max,
                self.width, self.height
            )
        else:
            # Subsequent calls - accumulate into existing buffer
            new_rgbwt = scatter_points_rgbwt(
                xy, rgba, self.x_min, self.x_max, self.y_min, self.y_max,
                self.width, self.height
            )
            
            # Combine RGBWT buffers (additive for RGBW, multiplicative for T)
            self._rgbwt[:, :, :4] += new_rgbwt[:, :, :4]  # Add RGBW
            self._rgbwt[:, :, 4] *= new_rgbwt[:, :, 4]    # Multiply T
        
        self._has_data = True
    
    def get_bitmap(self):
        """
        Get the rendered bitmap as RGBA array.
        
        Returns:
        --------
        ndarray, shape (height, width, 4)
            RGBA image array
        """
        if not self._has_data:
            # Return empty transparent image
            return np.zeros((self.height, self.width, 4), dtype=np.uint8)
        
        # Convert RGBWT to RGBA
        return rgbwt_to_rgba(self._rgbwt)
    
    def show(self, title=None, xlabel=None, ylabel=None, **kwargs):
        """
        Display the plot using matplotlib.
        
        Parameters:
        -----------
        title : str, optional
            Plot title
        xlabel : str, optional
            X-axis label
        ylabel : str, optional
            Y-axis label
        **kwargs : dict
            Additional matplotlib arguments
        """
        # Get the rendered bitmap
        bitmap = self.get_bitmap()
        
        # Create matplotlib figure
        fig_width = self.width / self.dpi
        fig_height = self.height / self.dpi
        fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=self.dpi)
        
        # Display the bitmap
        ax.imshow(bitmap, extent=[self.x_min, self.x_max, self.y_min, self.y_max],
                  origin='lower', aspect='auto')
        
        # Set labels and title
        if xlabel:
            ax.set_xlabel(xlabel)
        if ylabel:
            ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title)
        
        plt.tight_layout()
        plt.show()
    
    def save(self, filename, title=None, xlabel=None, ylabel=None, dpi=None, **kwargs):
        """
        Save the plot to a file.
        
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
        dpi : int, optional
            Output DPI (default: use instance DPI)
        **kwargs : dict
            Additional matplotlib arguments
        """
        if dpi is None:
            dpi = self.dpi
        
        # Get the rendered bitmap
        bitmap = self.get_bitmap()
        
        # Create matplotlib figure
        fig_width = self.width / dpi
        fig_height = self.height / dpi
        fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=dpi)
        
        # Display the bitmap
        ax.imshow(bitmap, extent=[self.x_min, self.x_max, self.y_min, self.y_max],
                  origin='lower', aspect='auto')
        
        # Set labels and title
        if xlabel:
            ax.set_xlabel(xlabel)
        if ylabel:
            ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=dpi, bbox_inches='tight', **kwargs)
        plt.close()
    
    def clear(self):
        """Clear the plot data."""
        self._rgbwt = None
        self._has_data = False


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
    plot.scatter(x, y, color, alpha)
    plot.show(title, xlabel, ylabel)
    return plot 