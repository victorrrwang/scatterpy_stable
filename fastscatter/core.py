"""
Core functions for FastScatter - high-performance scatter plotting.

This module provides the Python interface to the C extension functions
for fast scatter plotting and image processing operations.
"""

import numpy as np
import matplotlib.pyplot as plt
from . import _scatter_core
from ._scatter_core import (
    scatter_points_direct_rgba_c,
    scatter_points_rgbwt_c,
    rgbwt_to_rgba_c,
    scatter_points_ultra_fast_c,
    scatter_points_numpy_optimized_c,
    scatter_points_preallocated_c
)
try:
    from numba import njit
    _HAS_NUMBA = True
except ImportError:
    _HAS_NUMBA = False


def scatter_points_rgba(xy, rgba, x_min, x_max, y_min, y_max, width, height):
    """
    Ultra-fast scatter plotting using optimized RGBA rendering.
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2)
        Point coordinates as [x, y] pairs
    rgba : ndarray, shape (4,) or (n_points, 4)
        Color values as RGBA (0-255). Single color or per-point colors.
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array
    """
    # Create output array
    output = np.zeros((height, width, 4), dtype=np.uint8)
    
    # Call ultra-fast C function
    _scatter_core.scatter_points_ultra_fast_c(
        xy, rgba, output, x_min, x_max, y_min, y_max, width, height
    )
    
    return output


def scatter_points_rgbwt(xy, rgba, x_min, x_max, y_min, y_max, width, height):
    """
    Ultra-fast RGBWT scatter plotting for order-independent blending.
    
    RGBWT format uses:
    - R, G, B: Premultiplied color channels
    - W: Weight (total alpha accumulated)
    - T: Transparency (1 - alpha, multiplied for each point)
    
    This format allows order-independent blending where RGBW values are added
    and T values are multiplied.
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2)
        Point coordinates as [x, y] pairs
    rgba : ndarray, shape (4,) or (n_points, 4)
        Color values as RGBA (0-255). Single color or per-point colors.
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
        
    Returns:
    --------
    ndarray, shape (height, width, 5), dtype=float32
        RGBWT image array
    """
    # Create RGBWT output array
    output = np.zeros((height, width, 5), dtype=np.float32)
    
    # Call optimized C function
    _scatter_core.scatter_points_rgbwt_c(
        xy, rgba, output, x_min, x_max, y_min, y_max, width, height
    )
    
    return output


def rgbwt_to_rgba(rgbwt):
    """
    Convert RGBWT format back to RGBA with ultra-fast processing.
    
    Conversion formula:
    - A = 1 - T (alpha from transparency)
    - R, G, B = (R, G, B) / W * 255 (divide premultiplied values by weight)
    
    Parameters:
    -----------
    rgbwt : ndarray, shape (height, width, 5), dtype=float32
        RGBWT image array
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array
    """
    height, width = rgbwt.shape[:2]
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    
    # Call ultra-fast C conversion
    _scatter_core.rgbwt_to_rgba_c(rgbwt, rgba)
    
    return rgba


def scatter_points_fast(xy, rgba, x_min, x_max, y_min, y_max, width, height):
    """
    Hyper-optimized scatter plotting combining RGBWT rendering and RGBA conversion.
    
    This is the fastest scatter plotting function, optimized for maximum performance
    with 10+ million points. Uses aggressive optimizations including:
    - Loop unrolling
    - Batch processing for cache efficiency
    - Direct pointer arithmetic
    - Stack allocation for small images
    - Minimal function call overhead
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2)
        Point coordinates as [x, y] pairs
    rgba : ndarray, shape (4,) or (n_points, 4)
        Color values as RGBA (0-255). Single color or per-point colors.
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array
    """
    # Create output array
    output = np.zeros((height, width, 4), dtype=np.uint8)
    
    # Call hyper-optimized C function that combines RGBWT + RGBA conversion
    _scatter_core.scatter_points_ultra_fast_c(
        xy, rgba, output, x_min, x_max, y_min, y_max, width, height
    )
    
    return output


def scatter_points_hyper_fast(xy, rgba, x_min, x_max, y_min, y_max, width, height):
    """
    Hyper-optimized scatter plotting inspired by scattermore.
    
    This function uses simplified alpha blending and direct RGBA manipulation
    to achieve maximum performance (~0.4s for 10M points). It trades some
    blending accuracy for speed, making it ideal for large datasets.
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2)
        Point coordinates as [x, y] pairs
    rgba : ndarray, shape (4,) or (n_points, 4)
        Color values as RGBA (0-255). Single color or per-point colors.
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array
        
    Notes:
    ------
    This function uses simplified alpha blending similar to scattermore:
    - First point at pixel: direct assignment
    - Subsequent points: additive blending with bit-shift optimization
    - Much faster than proper alpha blending for low alpha values
    """
    # Create output array
    output = np.zeros((height, width, 4), dtype=np.uint8)
    
    # Call hyper-optimized C function
    _scatter_core.scatter_points_direct_rgba_c(
        xy, rgba, output, x_min, x_max, y_min, y_max, width, height
    )
    
    return output


def scatter_points_rgbwt(xy, rgba, x_min, x_max, y_min, y_max, width, height):
    """
    RGBWT-based scatter plotting with proper alpha blending.
    
    This function provides the most accurate color blending using the RGBWT
    (Red, Green, Blue, Weight, Transparency) approach. It's slower than the
    hyper-optimized versions but provides better visual quality for overlapping
    points with varying alpha values.
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2)
        Point coordinates as [x, y] pairs
    rgba : ndarray, shape (4,) or (n_points, 4)
        Color values as RGBA (0-255). Single color or per-point colors.
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array
    """
    # Create RGBWT buffer
    rgbwt_buffer = np.zeros((height, width, 5), dtype=np.float32)
    
    # Render to RGBWT
    _scatter_core.scatter_points_rgbwt_c(
        xy, rgba, rgbwt_buffer, x_min, x_max, y_min, y_max, width, height
    )
    
    # Convert to RGBA
    output = np.zeros((height, width, 4), dtype=np.uint8)
    _scatter_core.rgbwt_to_rgba_c(rgbwt_buffer, output)
    
    return output


def apply_gaussian_kernel(image, sigma=1.0, radius=2):
    """
    Apply Gaussian blur to an RGBA image.
    
    Note: This function is retained for compatibility but is not recommended
    for use with the RGBWT approach due to potential blending issues.
    
    Parameters:
    -----------
    image : ndarray, shape (height, width, 4), dtype=uint8
        Input RGBA image
    sigma : float, default=1.0
        Standard deviation of the Gaussian kernel
    radius : int, default=2
        Radius of the kernel (kernel size = 2*radius + 1)
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        Blurred RGBA image
    """
    output = np.zeros_like(image)
    
    # Simple box blur implementation (placeholder)
    # For production use, consider using scipy.ndimage.gaussian_filter
    kernel_size = 2 * radius + 1
    kernel = np.ones((kernel_size, kernel_size)) / (kernel_size * kernel_size)
    
    for c in range(4):  # Process each channel
        from scipy.ndimage import convolve
        output[:, :, c] = convolve(image[:, :, c].astype(np.float32), kernel, mode='reflect').astype(np.uint8)
    
    return output


def create_color_array(n_points, color=None, alpha=128):
    """
    Create a color array for scatter plotting.
    
    Parameters:
    -----------
    n_points : int
        Number of points
    color : tuple, str, or array-like, optional
        Color specification. Can be:
        - RGB tuple (r, g, b) with values 0-255
        - RGBA tuple (r, g, b, a) with values 0-255
        - Hex color string like '#FF0000'
        - Array of colors for each point
    alpha : int
        Alpha value (0-255) if not specified in color
        
    Returns:
    --------
    numpy.ndarray
        RGBA color array of shape (n_points, 4) or (4,) for single color
    """
    if color is None:
        # Default blue with transparency
        return np.array([64, 128, 255, alpha], dtype=np.uint8)
    
    if isinstance(color, str):
        # Parse hex color
        if color.startswith('#'):
            color = color[1:]
        if len(color) == 6:
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)
            return np.array([r, g, b, alpha], dtype=np.uint8)
        else:
            raise ValueError("Invalid hex color format")
    
    elif isinstance(color, (list, tuple)):
        color = np.array(color, dtype=np.uint8)
        if len(color) == 3:
            # RGB -> RGBA
            return np.array([color[0], color[1], color[2], alpha], dtype=np.uint8)
        elif len(color) == 4:
            # Already RGBA
            return color.astype(np.uint8)
        else:
            raise ValueError("Color tuple must have 3 or 4 elements")
    
    elif isinstance(color, np.ndarray):
        color = color.astype(np.uint8)
        if color.ndim == 1:
            if len(color) == 3:
                return np.array([color[0], color[1], color[2], alpha], dtype=np.uint8)
            elif len(color) == 4:
                return color
            else:
                raise ValueError("Color array must have 3 or 4 elements")
        elif color.ndim == 2:
            if color.shape[1] == 3:
                # Add alpha channel
                rgba = np.zeros((color.shape[0], 4), dtype=np.uint8)
                rgba[:, :3] = color
                rgba[:, 3] = alpha
                return rgba
            elif color.shape[1] == 4:
                return color
            else:
                raise ValueError("Color array must have 3 or 4 columns")
        else:
            raise ValueError("Color array must be 1D or 2D")
    
    else:
        raise ValueError("Unsupported color format")


def scatter_points_ultra_optimized(xy, rgba, x_min, x_max, y_min, y_max, width, height):
    """
    Ultra-optimized scatter plotting using numpy's memory layout advantages.
    
    This function leverages numpy's contiguous memory layout and processes
    points in blocks for optimal cache performance. It's designed to be
    faster than scattermore by eliminating array conversion overhead.
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2), dtype=float64
        Point coordinates as [x, y] pairs. Must be C-contiguous.
    rgba : ndarray, shape (4,) or (n_points, 4), dtype=uint8
        Color values as RGBA (0-255). Must be C-contiguous.
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array
        
    Notes:
    ------
    - Arrays must be C-contiguous for optimal performance
    - Uses block processing for better cache efficiency
    - Eliminates Python-C array conversion overhead
    - Target: <0.3s for 10M points
    """
    # Ensure arrays are contiguous for maximum performance
    if not xy.flags['C_CONTIGUOUS']:
        xy = np.ascontiguousarray(xy, dtype=np.float64)
    if not rgba.flags['C_CONTIGUOUS']:
        rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
    
    # Create contiguous output array
    output = np.zeros((height, width, 4), dtype=np.uint8, order='C')
    
    # Call ultra-optimized C function
    _scatter_core.scatter_points_numpy_optimized_c(
        xy, rgba, output, x_min, x_max, y_min, y_max, width, height
    )
    
    return output


def scatter_points_zero_copy(xy, rgba, x_min, x_max, y_min, y_max, width, height, output_buffer=None):
    """
    Zero-copy scatter plotting that works directly with pre-allocated buffers.
    
    This function eliminates all array allocation overhead by working directly
    with pre-allocated numpy arrays or raw memory buffers. This is the fastest
    possible approach for repeated plotting operations.
    
    Parameters:
    -----------
    xy : ndarray, shape (n_points, 2), dtype=float64
        Point coordinates as [x, y] pairs
    rgba : ndarray, shape (4,) or (n_points, 4), dtype=uint8
        Color values as RGBA (0-255)
    x_min, x_max, y_min, y_max : float
        Data bounds for coordinate transformation
    width, height : int
        Output image dimensions in pixels
    output_buffer : ndarray, optional
        Pre-allocated output buffer. If None, creates new array.
        
    Returns:
    --------
    ndarray, shape (height, width, 4), dtype=uint8
        RGBA image array (same as output_buffer if provided)
        
    Notes:
    ------
    - For maximum performance, pre-allocate output_buffer
    - Reuse the same buffer for multiple plots to eliminate allocation overhead
    - Target: <0.25s for 10M points with pre-allocated buffer
    """
    if output_buffer is None:
        output_buffer = np.zeros((height, width, 4), dtype=np.uint8, order='C')
    else:
        # Clear the buffer
        output_buffer.fill(0)
    
    # Ensure input arrays are contiguous
    if not xy.flags['C_CONTIGUOUS']:
        xy = np.ascontiguousarray(xy, dtype=np.float64)
    if not rgba.flags['C_CONTIGUOUS']:
        rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
    
    # Call zero-copy C function
    _scatter_core.scatter_points_numpy_optimized_c(
        xy, rgba, output_buffer, x_min, x_max, y_min, y_max, width, height
    )
    
    return output_buffer


class FastScatterBuffer:
    """
    High-performance scatter plotting with persistent buffers.
    
    This class maintains pre-allocated buffers to eliminate allocation overhead
    for repeated plotting operations. It's designed for applications that need
    to render many scatter plots with the same dimensions.
    
    Example:
    --------
    >>> buffer = FastScatterBuffer(1024, 1024)
    >>> for data_batch in data_batches:
    ...     image = buffer.scatter(xy, rgba, x_min, x_max, y_min, y_max)
    ...     # Process image...
    """
    
    def __init__(self, width, height):
        """Initialize with fixed dimensions."""
        self.width = width
        self.height = height
        self.output_buffer = np.zeros((height, width, 4), dtype=np.uint8, order='C')
        self._temp_xy = None
        self._temp_rgba = None
    
    def scatter(self, xy, rgba, x_min, x_max, y_min, y_max):
        """
        Render scatter plot using persistent buffers.
        
        Parameters:
        -----------
        xy : ndarray, shape (n_points, 2)
            Point coordinates
        rgba : ndarray, shape (4,) or (n_points, 4)
            Color values
        x_min, x_max, y_min, y_max : float
            Data bounds
            
        Returns:
        --------
        ndarray : The rendered image (same buffer reused)
        """
        # Ensure contiguous arrays, reusing temporary buffers if possible
        if not xy.flags['C_CONTIGUOUS'] or xy.dtype != np.float64:
            if self._temp_xy is None or self._temp_xy.shape[0] < xy.shape[0]:
                self._temp_xy = np.empty((xy.shape[0], 2), dtype=np.float64, order='C')
            self._temp_xy[:xy.shape[0]] = xy
            xy = self._temp_xy[:xy.shape[0]]
        
        if not rgba.flags['C_CONTIGUOUS'] or rgba.dtype != np.uint8:
            if rgba.ndim == 1:
                if self._temp_rgba is None or self._temp_rgba.shape[0] < 4:
                    self._temp_rgba = np.empty(4, dtype=np.uint8, order='C')
                self._temp_rgba[:4] = rgba
                rgba = self._temp_rgba[:4]
            else:
                if self._temp_rgba is None or self._temp_rgba.shape[0] < rgba.shape[0]:
                    self._temp_rgba = np.empty((rgba.shape[0], 4), dtype=np.uint8, order='C')
                self._temp_rgba[:rgba.shape[0]] = rgba
                rgba = self._temp_rgba[:rgba.shape[0]]
        
        # Clear buffer and render
        self.output_buffer.fill(0)
        
        _scatter_core.scatter_points_numpy_optimized_c(
            xy, rgba, self.output_buffer, 
            x_min, x_max, y_min, y_max, self.width, self.height
        )
        
        return self.output_buffer
    
    def get_copy(self):
        """Get a copy of the current buffer."""
        return self.output_buffer.copy()


class FastScatterPlot:
    """High-performance scatter plotting class with matplotlib-like interface."""
    
    def __init__(self, width=128, height=128, figsize=(8, 8), dpi=100, backend="hyper_fast", 
                 tick_interval=None, tick_format=None, tick_label_size=None):
        """Initialize FastScatterPlot with matplotlib-like interface.
        
        Args:
            width (int): Data binning resolution in x direction (like scattermore's out_size[1])
            height (int): Data binning resolution in y direction (like scattermore's out_size[2])
            figsize (tuple): Figure size in inches (width, height)
            dpi (int): Dots per inch for matplotlib figure
            backend (str): Rendering backend to use
            tick_interval (float, optional): Interval between ticks (e.g., 0.5, 1.0)
            tick_format (str, optional): Format string for tick labels (e.g., '%.1f', '%.2f')
            tick_label_size (float, optional): Size of tick labels in points
        """
        self.width = width
        self.height = height
        self.dpi = dpi
        self.backend = backend
        self.figsize = figsize
        self.fig = None
        self.ax = None
        self.output = np.zeros((height, width, 4), dtype=np.uint8)
        self.x = None
        self.y = None
        self.colors = None
        self.alpha = None
        
        # Store tick parameters to apply when plot is created
        self.tick_interval = tick_interval
        self.tick_format = tick_format
        self.tick_label_size = tick_label_size
    
    def scatter(self, x, y, colors=None, color='blue', interpolation='none', x_min=-0.5, x_max=4.5, y_min=-0.5, y_max=4.5, whiteness=1, gamma=None, return_raster=False):
        """
        Plot scatter points with matplotlib-like interface or return raster only.
        Args:
            x (array): X coordinates
            y (array): Y coordinates
            colors (array, optional): Color values for each point (RGBA backend only)
            color (str or tuple): Color for all points (matplotlib string or RGB tuple)
            whiteness (float): Whitening intensity (0-1, RGBWT backend only)
            gamma (float or None): Gamma for density scaling (None=log, RGBWT backend only)
            interpolation (str): Interpolation method for imshow (default 'none').
            x_min, x_max, y_min, y_max (float): Data bounds for binning (default -0.5, 4.5)
            return_raster (bool): If True, only return the raster (no axis/figure). Default False.
        Returns:
            self (default) or np.ndarray (if return_raster=True)
        """
        self.x = np.asarray(x, dtype=np.float64)
        self.y = np.asarray(y, dtype=np.float64)
        self.alpha = int(1 * 255)
        
        # Apply clipping to minimum bounds if specified
        if x_min is not None:
            self.x = np.maximum(self.x, x_min)
        if y_min is not None:
            self.y = np.maximum(self.y, y_min)
        # Parse color to RGBA and RGB tuple
        if colors is None:
            if isinstance(color, str):
                from matplotlib.colors import to_rgba
                r, g, b, a = to_rgba(color)
                rgba_color = np.array([int(r*255), int(g*255), int(b*255), self.alpha], dtype=np.uint8)
                rgb_color = (int(r*255), int(g*255), int(b*255))
            elif isinstance(color, (tuple, list, np.ndarray)) and len(color) in [3, 4]:
                rgb_color = tuple(int(c) for c in color[:3])
                if len(color) == 4:
                    rgba_color = np.array([color[0], color[1], color[2], color[3]], dtype=np.uint8)
                else:
                    rgba_color = np.array([color[0], color[1], color[2], self.alpha], dtype=np.uint8)
            else:
                rgb_color = (0, 0, 255)
                rgba_color = np.array([0, 0, 255, self.alpha], dtype=np.uint8)
            self.colors = rgba_color
        else:
            self.colors = np.asarray(colors, dtype=np.uint8)
            if self.colors.ndim == 2 and self.colors.shape[1] >= 3:
                rgb_color = tuple(int(self.colors[0, i]) for i in range(3))
            else:
                rgb_color = (0, 0, 255)
        self.output.fill(0)
        # Use provided min/max or compute from data if None
        x_min = np.min(self.x) if x_min is None else x_min
        x_max = np.max(self.x) if x_max is None else x_max
        y_min = np.min(self.y) if y_min is None else y_min
        y_max = np.max(self.y) if y_max is None else y_max
        if self.backend in ["hyper_fast", "hyper_fast_RGBWT"]:
            rgbwt_buffer = np.zeros((self.height, self.width, 5), dtype=np.float32)
            scatter_points_rgbwt_c(
                np.column_stack((self.x, self.y)),
                self.colors,
                rgbwt_buffer,
                x_min, x_max, y_min, y_max,
                self.width, self.height
            )
            rgbwt_buffer = scale_toward_white(rgbwt_buffer, base_color=rgb_color, whiteness=whiteness, gamma=gamma)
            rgbwt_to_rgba_c(rgbwt_buffer, self.output)
        elif self.backend == "hyper_fast_RGBA":
            scatter_points_direct_rgba_c(
                np.column_stack((self.x, self.y)),
                self.colors,
                self.output,
                x_min, x_max, y_min, y_max,
                self.width, self.height
            )
        elif self.backend == "ultra_optimized":
            scatter_points_numpy_optimized_c(
                np.column_stack((self.x, self.y)),
                self.colors,
                self.output,
                x_min, x_max, y_min, y_max,
                self.width, self.height
            )
        elif self.backend == "zero_copy":
            scatter_points_preallocated_c(
                np.column_stack((self.x, self.y)),
                self.colors,
                x_min, x_max, y_min, y_max,
                self.width, self.height,
                self.output
            )
        else:
            raise ValueError(f"Unknown backend: {self.backend}")
        if return_raster:
            return self.output
        if self.fig is None or self.ax is None:
            self.fig = plt.figure(figsize=self.figsize, dpi=self.dpi)
            self.ax = self.fig.add_subplot(111)
        self.ax.clear()
        self.ax.imshow(
            self.output,
            aspect='auto',
            origin='upper',
            extent=(x_min, x_max, y_min, y_max),
            interpolation=interpolation
        )
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)
        self.ax.axis('on')
        # Apply tick parameters if specified in constructor
        if self.tick_interval is not None:
            self.set_tick_interval(self.tick_interval, axis='both')
        else:
            self.set_tick_interval(1, axis='both')
        if self.tick_format is not None:
            self.set_tick_format(self.tick_format, axis='both')
        if self.tick_label_size is not None:
            self.set_tick_label_size(self.tick_label_size, axis='both', which='major')
        return self
    
    def set_title(self, title, **kwargs):
        """Set plot title with matplotlib-like interface."""
        self.ax.set_title(title, **kwargs)
        return self
    
    def set_xlabel(self, label, **kwargs):
        """Set x-axis label with matplotlib-like interface."""
        self.ax.set_xlabel(label, **kwargs)
        return self
    
    def set_ylabel(self, label, **kwargs):
        """Set y-axis label with matplotlib-like interface."""
        self.ax.set_ylabel(label, **kwargs)
        return self
    
    def grid(self, visible=True, **kwargs):
        """Show/hide grid with matplotlib-like interface."""
        self.ax.grid(visible, **kwargs)
        return self
    
    def axvline(self, x, **kwargs):
        """Add a vertical line to the plot.
        
        Parameters:
        -----------
        x : float
            x-position of the vertical line
        **kwargs : dict
            Additional arguments passed to matplotlib's axvline
            (color, linestyle, linewidth, alpha, label, etc.)
        """
        if not hasattr(self, 'ax'):
            # Create axes if they don't exist
            self.ax = self.figure.add_subplot(111)
        
        return self.ax.axvline(x, **kwargs)
    
    def axhline(self, y, **kwargs): 
        """Add a horizontal line to the plot.
        
        Parameters:
        -----------
        y : float
            y-position of the horizontal line
        **kwargs : dict
            Additional arguments passed to matplotlib's axhline
            (color, linestyle, linewidth, alpha, label, etc.)
        """
        if not hasattr(self, 'ax'):
            self.ax = self.figure.add_subplot(111)
        
        return self.ax.axhline(y, **kwargs)


    
    def set_tick_params(self, axis='both', which='major', **kwargs):
        """Set tick parameters with matplotlib-like interface.
        
        Args:
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
            **kwargs: Additional parameters to pass to tick_params
                - length (float): Length of tick marks in points
                - width (float): Width of tick marks in points
                - labelsize (float): Size of tick labels in points
                - labelcolor (str): Color of tick labels
                - direction (str): 'in', 'out', or 'inout'
                - pad (float): Distance between tick and label in points
                - color (str): Color of tick marks
                - bottom, top, left, right (bool): Show ticks on these sides
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        self.ax.tick_params(axis=axis, which=which, **kwargs)
        return self
    
    def set_tick_interval(self, interval, axis='both'):
        """Set tick interval using matplotlib's MultipleLocator.
        
        Args:
            interval (float): Interval between ticks (e.g., 0.5 for ticks at 0, 0.5, 1.0, etc.)
            axis (str): 'x', 'y', or 'both' - which axis to modify
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        
        from matplotlib.ticker import MultipleLocator
        
        if axis in ['x', 'both']:
            self.ax.xaxis.set_major_locator(MultipleLocator(interval))
        if axis in ['y', 'both']:
            self.ax.yaxis.set_major_locator(MultipleLocator(interval))
        
        return self
    
    def set_tick_format(self, format_str, axis='both'):
        """Set tick label format using matplotlib's FormatStrFormatter.
        
        Args:
            format_str (str): Format string (e.g., '%.1f' for 1 decimal place)
            axis (str): 'x', 'y', or 'both' - which axis to modify
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        
        import matplotlib.pyplot as plt
        from matplotlib.ticker import FormatStrFormatter
        
        formatter = FormatStrFormatter(format_str)
        
        if axis in ['x', 'both']:
            self.ax.xaxis.set_major_formatter(formatter)
        if axis in ['y', 'both']:
            self.ax.yaxis.set_major_formatter(formatter)
        
        return self
    
    def set_tick_length(self, length, axis='both', which='major'):
        """Set tick mark length.
        
        Args:
            length (float): Length of tick marks in points
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
        """
        return self.set_tick_params(axis=axis, which=which, length=length)
    
    def set_tick_width(self, width, axis='both', which='major'):
        """Set tick mark width.
        
        Args:
            width (float): Width of tick marks in points
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
        """
        return self.set_tick_params(axis=axis, which=which, width=width)
    
    def set_tick_label_size(self, size, axis='both', which='major'):
        """Set tick label size.
        
        Args:
            size (float): Size of tick labels in points
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
        """
        return self.set_tick_params(axis=axis, which=which, labelsize=size)
    
    def set_tick_direction(self, direction, axis='both', which='major'):
        """Set tick direction.
        
        Args:
            direction (str): 'in', 'out', or 'inout'
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
        """
        return self.set_tick_params(axis=axis, which=which, direction=direction)
    
    def set_tick_color(self, color, axis='both', which='major'):
        """Set tick mark color.
        
        Args:
            color (str): Color of tick marks
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
        """
        return self.set_tick_params(axis=axis, which=which, color=color)
    
    def set_tick_label_color(self, color, axis='both', which='major'):
        """Set tick label color.
        
        Args:
            color (str): Color of tick labels
            axis (str): 'x', 'y', or 'both' - which axis to modify
            which (str): 'major', 'minor', or 'both' - which ticks to modify
        """
        return self.set_tick_params(axis=axis, which=which, labelcolor=color)
    
    def set_xticks(self, ticks, labels=None, **kwargs):
        """Set x-axis tick positions and optionally custom labels.
        
        Args:
            ticks (array-like): Tick positions
            labels (array-like, optional): Custom labels for the ticks
            **kwargs: Additional parameters to pass to set_xticks
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        
        if labels is not None:
            self.ax.set_xticks(ticks, labels=labels, **kwargs)
        else:
            self.ax.set_xticks(ticks, **kwargs)
        
        return self
    
    def set_yticks(self, ticks, labels=None, **kwargs):
        """Set y-axis tick positions and optionally custom labels.
        
        Args:
            ticks (array-like): Tick positions
            labels (array-like, optional): Custom labels for the ticks
            **kwargs: Additional parameters to pass to set_yticks
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        
        if labels is not None:
            self.ax.set_yticks(ticks, labels=labels, **kwargs)
        else:
            self.ax.set_yticks(ticks, **kwargs)
        
        return self
    
    def set_xticklabels(self, labels, **kwargs):
        """Set custom x-axis tick labels.
        
        Args:
            labels (array-like): Custom labels for the ticks
            **kwargs: Additional parameters to pass to set_xticklabels
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        
        self.ax.set_xticklabels(labels, **kwargs)
        return self
    
    def set_yticklabels(self, labels, **kwargs):
        """Set custom y-axis tick labels.
        
        Args:
            labels (array-like): Custom labels for the ticks
            **kwargs: Additional parameters to pass to set_yticklabels
        """
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        
        self.ax.set_yticklabels(labels, **kwargs)
        return self
    
    def get_xticks(self):
        """Get current x-axis tick positions."""
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        return self.ax.get_xticks()
    
    def get_yticks(self):
        """Get current y-axis tick positions."""
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        return self.ax.get_yticks()
    
    def get_xticklabels(self):
        """Get current x-axis tick labels."""
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        return self.ax.get_xticklabels()
    
    def get_yticklabels(self):
        """Get current y-axis tick labels."""
        if self.ax is None:
            raise ValueError("No plot created yet. Call scatter() first.")
        return self.ax.get_yticklabels()
    
    def save(self, filename, dpi=None):
        """Save plot to file with matplotlib-like interface."""
        if dpi is None:
            dpi = self.dpi
        self.fig.savefig(filename, dpi=dpi, bbox_inches='tight', pad_inches=0)
        return self
    
    def get_image(self):
        """Get the current image buffer."""
        return self.output
    
    def show(self):
        """Display the plot using matplotlib."""
        plt.figure(self.fig)
        plt.show()
        return self

    def scatter_multi(self, x, y, labels, color_map=None, blend=True, interpolation='none', x_min=None, x_max=None, y_min=None, y_max=None, return_raster=False, whiteness=1, gamma=None):
        """
        Plot multiple populations using a label array and blend them.
        Args:
            x (array): X coordinates (1D)
            y (array): Y coordinates (1D)
            labels (array): Integer label for each point (1D, same length as x/y)
            color_map (dict or array): Mapping from label to RGB tuple or array of shape (n_labels, 3) or (n_labels, 4)
            blend (bool): Whether to blend populations (default True)
            interpolation (str): Interpolation for imshow
            x_min, x_max, y_min, y_max (float): Data bounds (optional)
            return_raster (bool): If True, return the raster only
            whiteness (float): Whitening intensity (0-1, RGBWT backend only)
            gamma (float or None): Gamma for density scaling (None=log, RGBWT backend only)
        Returns:
            self (default) or np.ndarray (if return_raster=True)
        """
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        labels = np.asarray(labels)
        assert x.shape == y.shape == labels.shape, "x, y, and labels must have the same shape"
        
        # Apply clipping to minimum bounds if specified
        if x_min is not None:
            x = np.maximum(x, x_min)
        if y_min is not None:
            y = np.maximum(y, y_min)
        unique_labels = np.unique(labels)
        n_pops = len(unique_labels)
        # Color map: dict or array
        if color_map is None:
            import matplotlib.pyplot as plt
            cmap = plt.get_cmap('tab10')
            color_map = {lab: tuple((np.array(cmap(i % 10)[:3]) * 1.0)) for i, lab in enumerate(unique_labels)}
        elif isinstance(color_map, dict):
            color_map = {k: tuple(np.array(v)[:3]) for k, v in color_map.items()}
        elif isinstance(color_map, np.ndarray):
            color_map = {lab: tuple(color_map[i][:3]) for i, lab in enumerate(unique_labels)}
        # Bounds
        x_min = np.min(x) if x_min is None else x_min
        x_max = np.max(x) if x_max is None else x_max
        y_min = np.min(y) if y_min is None else y_min
        y_max = np.max(y) if y_max is None else y_max
        H, W = self.height, self.width
        layers = np.zeros((n_pops, H, W, 4), dtype=np.float32)
        for i, lab in enumerate(unique_labels):
            mask = (labels == lab)
            x_pop = x[mask]
            y_pop = y[mask]
            color = np.array(color_map[lab], dtype=np.float32)
            rgba_color = np.array([int(color[0]*255), int(color[1]*255), int(color[2]*255), 255], dtype=np.uint8)  # always alpha=1.0
            if self.backend in ["hyper_fast", "hyper_fast_RGBWT"]:
                rgbwt_buffer = np.zeros((H, W, 5), dtype=np.float32)
                scatter_points_rgbwt_c(
                    np.column_stack((x_pop, y_pop)),
                    rgba_color,
                    rgbwt_buffer,
                    x_min, x_max, y_min, y_max,
                    W, H
                )
                rgbwt_buffer = scale_toward_white(rgbwt_buffer, base_color=(int(color[0]*255), int(color[1]*255), int(color[2]*255)), whiteness=whiteness, gamma=gamma)
                rgba_layer = np.zeros((H, W, 4), dtype=np.uint8)
                rgbwt_to_rgba_c(rgbwt_buffer, rgba_layer)
                layers[i] = rgba_layer.astype(np.float32) / 255.0
            elif self.backend == "hyper_fast_RGBA":
                rgba_layer = np.zeros((H, W, 4), dtype=np.uint8)
                scatter_points_direct_rgba_c(
                    np.column_stack((x_pop, y_pop)),
                    rgba_color,
                    rgba_layer,
                    x_min, x_max, y_min, y_max,
                    W, H
                )
                layers[i] = rgba_layer.astype(np.float32) / 255.0
            elif self.backend == "ultra_optimized":
                rgba_layer = np.zeros((H, W, 4), dtype=np.uint8)
                scatter_points_numpy_optimized_c(
                    np.column_stack((x_pop, y_pop)),
                    rgba_color,
                    rgba_layer,
                    x_min, x_max, y_min, y_max,
                    W, H
                )
                layers[i] = rgba_layer.astype(np.float32) / 255.0
            elif self.backend == "zero_copy":
                rgba_layer = np.zeros((H, W, 4), dtype=np.uint8)
                scatter_points_preallocated_c(
                    np.column_stack((x_pop, y_pop)),
                    rgba_color,
                    x_min, x_max, y_min, y_max,
                    W, H,
                    rgba_layer
                )
                layers[i] = rgba_layer.astype(np.float32) / 255.0
            else:
                raise ValueError(f"Unknown backend: {self.backend}")
        # Blend
        if blend:
            blended = blend_rgba_float4(layers)
        else:
            blended = np.sum(layers, axis=0)
            blended[..., 3] = np.clip(blended[..., 3], 0, 1)
        if return_raster:
            return blended
        if self.fig is None or self.ax is None:
            self.fig = plt.figure(figsize=self.figsize, dpi=self.dpi)
            self.ax = self.fig.add_subplot(111)
        self.ax.clear()
        self.ax.imshow(
            blended,
            aspect='auto',
            origin='upper',
            extent=(x_min, x_max, y_min, y_max),
            interpolation=interpolation
        )
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)
        self.ax.axis('on')
        # Apply tick parameters if specified in constructor
        if self.tick_interval is not None:
            self.set_tick_interval(self.tick_interval, axis='both')
        else:
            self.set_tick_interval(1, axis='both')
        if self.tick_format is not None:
            self.set_tick_format(self.tick_format, axis='both')
        if self.tick_label_size is not None:
            self.set_tick_label_size(self.tick_label_size, axis='both', which='major')
        return self

# Convenience function for quick plotting
def scatter(x, y, colors=None,  color='blue', width=800, height=600, 
           dpi=100, backend="hyper_fast", **kwargs):
    """Quick scatter plot function similar to matplotlib.pyplot.scatter."""
    plot = FastScatterPlot(width=width, height=height, dpi=dpi, backend=backend)
    plot.scatter(x, y, colors=colors, color=color)
    
    # Apply any additional matplotlib-style kwargs
    if 'title' in kwargs:
        plot.set_title(kwargs['title'])
    if 'xlabel' in kwargs:
        plot.set_xlabel(kwargs['xlabel'])
    if 'ylabel' in kwargs:
        plot.set_ylabel(kwargs['ylabel'])
    if 'grid' in kwargs:
        plot.grid(kwargs['grid'])
    
    # Apply tick parameters if provided
    if 'tick_length' in kwargs:
        plot.set_tick_length(kwargs['tick_length'])
    if 'tick_width' in kwargs:
        plot.set_tick_width(kwargs['tick_width'])
    if 'tick_label_size' in kwargs:
        plot.set_tick_label_size(kwargs['tick_label_size'])
    if 'tick_direction' in kwargs:
        plot.set_tick_direction(kwargs['tick_direction'])
    if 'tick_color' in kwargs:
        plot.set_tick_color(kwargs['tick_color'])
    if 'tick_label_color' in kwargs:
        plot.set_tick_label_color(kwargs['tick_label_color'])
    if 'tick_interval' in kwargs:
        plot.set_tick_interval(kwargs['tick_interval'])
    if 'tick_format' in kwargs:
        plot.set_tick_format(kwargs['tick_format'])
    
    # Apply custom tick positions and labels if provided
    if 'xticks' in kwargs:
        if 'xticklabels' in kwargs:
            plot.set_xticks(kwargs['xticks'], labels=kwargs['xticklabels'])
        else:
            plot.set_xticks(kwargs['xticks'])
    if 'yticks' in kwargs:
        if 'yticklabels' in kwargs:
            plot.set_yticks(kwargs['yticks'], labels=kwargs['yticklabels'])
        else:
            plot.set_yticks(kwargs['yticks'])
    
    return plot 

def scale_toward_white(rgbwt, base_color=(0, 0, 255), whiteness=1, gamma=None):
    """
    Scale RGB values in an RGBWT buffer toward white based on density (weight channel).
    Args:
        rgbwt: np.ndarray, shape (height, width, 5)
        base_color: tuple/list of 3 ints (0-255), the base RGB color
        whiteness: float, intensity of whitening (0-1)
        gamma: float or None, if None use log scaling, else use gamma correction
    Returns:
        np.ndarray, same shape as rgbwt, with RGB channels whitened
    """
    rgbwt = rgbwt.copy()
    white = np.array([255, 255, 255])
    whitened = np.round(base_color + whiteness * (white - base_color))
    white_color = np.clip(whitened, 0, 255)
    weight = rgbwt[:, :, 3]
    max_weight = np.max(weight)
    if max_weight == 0:
        density = np.zeros_like(weight)
    elif gamma is None:
        density = np.log1p(weight) / np.log1p(max_weight)
    else:
        density = (weight / max_weight) ** gamma
    for i in range(3):
        rgbwt[:, :, i] = np.clip(
            base_color[i] + density * (white_color[i] - base_color[i]), 0, 255
        )
    rgbwt[:, :, 3] = 255  # Set weight channel to max for display
    return rgbwt 

def blend_rgba_float3(layers, alpha=0.6):
    """
    Blend a list of RGBA float images (shape: (n_pops, H, W, 4)).
    For each pixel:
      - If only one population contributes, use its color and alpha=1.
      - If multiple populations contribute, blend using the user-specified alpha.
    Args:
        layers: np.ndarray, shape (n_pops, H, W, 4), float32, values in [0, 1]
        alpha: float, blending factor for overlapping populations
    Returns:
        out: np.ndarray, shape (H, W, 4), float32, values in [0, 1]
    """
    n_pops, H, W, _ = layers.shape
    out = np.zeros((H, W, 4), dtype=np.float32)
    # Count how many pops contribute to each pixel
    pop_mask = layers[..., 3] > 0
    pop_count = np.sum(pop_mask, axis=0)
    # For single-pop pixels: just copy the color from the contributing pop
    single_mask = pop_count == 1
    for i in range(n_pops):
        mask = (pop_mask[i] & single_mask)
        for c in range(3):
            out[..., c][mask] = layers[i, ..., c][mask]
        out[..., 3][mask] = 1.0
    # For multi-pop pixels: blend using user alpha
    multi_mask = pop_count > 1
    if np.any(multi_mask):
        color_acc = np.zeros((H, W, 3), dtype=np.float32)
        alpha_acc = np.zeros((H, W), dtype=np.float32)
        for i in range(n_pops):
            a = layers[i, ..., 3]
            mask = (a > 0) & multi_mask
            for c in range(3):
                color_acc[..., c][mask] += layers[i, ..., c][mask] * a[mask]
            alpha_acc[mask] += a[mask] * alpha
        for c in range(3):
            out[..., c][multi_mask] = color_acc[..., c][multi_mask] / (alpha_acc[multi_mask] + 1e-8)
        out[..., 3][multi_mask] = np.clip(alpha_acc[multi_mask], 0, 1)
    return out

if _HAS_NUMBA:
    @njit
    def blend_rgba_float3_numba(layers, alpha=0.6):
        n_pops, H, W, _ = layers.shape
        out = np.zeros((H, W, 4), dtype=np.float32)
        pop_mask = np.zeros((n_pops, H, W), dtype=np.bool_)
        for i in range(n_pops):
            for y in range(H):
                for x in range(W):
                    pop_mask[i, y, x] = layers[i, y, x, 3] > 0
        pop_count = np.zeros((H, W), dtype=np.int32)
        for y in range(H):
            for x in range(W):
                cnt = 0
                for i in range(n_pops):
                    if pop_mask[i, y, x]:
                        cnt += 1
                pop_count[y, x] = cnt
        # Single-pop pixels
        for i in range(n_pops):
            for y in range(H):
                for x in range(W):
                    if pop_mask[i, y, x] and pop_count[y, x] == 1:
                        for c in range(3):
                            out[y, x, c] = layers[i, y, x, c]
                        out[y, x, 3] = 1.0
        # Multi-pop pixels
        for y in range(H):
            for x in range(W):
                if pop_count[y, x] > 1:
                    color_acc = np.zeros(3, dtype=np.float32)
                    alpha_acc = 0.0
                    for i in range(n_pops):
                        a = layers[i, y, x, 3]
                        if a > 0:
                            for c in range(3):
                                color_acc[c] += layers[i, y, x, c] * a
                            alpha_acc += a * alpha
                    if alpha_acc > 0:
                        for c in range(3):
                            out[y, x, c] = color_acc[c] / (alpha_acc + 1e-8)
                    out[y, x, 3] = min(alpha_acc, 1.0)
        return out
else:
    blend_rgba_float3_numba = None 

def blend_rgba_float4(layers):
    """
    Fast blend: for each pixel, if any population contributes, output color is the average of the contributors, alpha=1.
    No transparency, no alpha weighting, just average the RGB of all contributors.
    Args:
        layers: np.ndarray, shape (n_pops, H, W, 4), float32, values in [0, 1]
    Returns:
        out: np.ndarray, shape (H, W, 4), float32, values in [0, 1]
    """
    n_pops, H, W, _ = layers.shape
    out = np.zeros((H, W, 4), dtype=np.float32)
    contrib_count = np.sum(layers[..., 3] > 0, axis=0)  # (H, W)
    for c in range(3):
        # Sum the color channel where alpha > 0
        color_sum = np.sum(layers[..., c] * (layers[..., 3] > 0), axis=0)
        # Avoid division by zero
        mask = contrib_count > 0
        out[..., c][mask] = color_sum[mask] / contrib_count[mask]
    out[..., 3][contrib_count > 0] = 1.0
    # All other pixels remain transparent
    np.clip(out, 0, 1, out=out)
    return out 