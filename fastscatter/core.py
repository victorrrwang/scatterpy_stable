"""
Core functions for high-performance scatter plotting.

This module provides the Python interface to the C extension functions
for fast scatter plotting and image processing operations.
"""

import numpy as np
from . import _scatter_core


def scatter_points_rgba(xy, rgba, x_lim, y_lim, width=1024, height=1024):
    """
    Render scatter points to an RGBA bitmap using optimized C code.
    
    Parameters:
    -----------
    xy : numpy.ndarray
        2D array of shape (n_points, 2) containing x, y coordinates
    rgba : numpy.ndarray
        Either a 1D array of shape (4,) for single color, or 2D array of 
        shape (n_points, 4) for individual point colors. Values should be 0-255.
    x_lim : tuple
        (x_min, x_max) limits for the x-axis
    y_lim : tuple  
        (y_min, y_max) limits for the y-axis
    width : int
        Width of output bitmap in pixels
    height : int
        Height of output bitmap in pixels
        
    Returns:
    --------
    numpy.ndarray
        RGBA bitmap of shape (height, width, 4) with dtype uint8
    """
    # Validate inputs
    xy = np.ascontiguousarray(xy, dtype=np.float64)
    if xy.ndim != 2 or xy.shape[1] != 2:
        raise ValueError("xy must be a 2D array with shape (n_points, 2)")
    
    rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
    if rgba.ndim == 1:
        if rgba.shape[0] != 4:
            raise ValueError("Single color rgba must have 4 elements")
        rgba = rgba.reshape(1, 4)
    elif rgba.ndim == 2:
        if rgba.shape[1] != 4:
            raise ValueError("Multi-color rgba must have shape (n_points, 4)")
        if rgba.shape[0] != xy.shape[0]:
            raise ValueError("Number of colors must match number of points")
    else:
        raise ValueError("rgba must be 1D or 2D array")
    
    # Create output array
    output = np.zeros((height, width, 4), dtype=np.uint8)
    
    # Call C function
    _scatter_core.scatter_points_rgba_c(
        xy, rgba, output,
        float(x_lim[0]), float(x_lim[1]),
        float(y_lim[0]), float(y_lim[1]),
        width, height
    )
    
    return output


def apply_gaussian_kernel(image, sigma=1.0, radius=None):
    """
    Apply a Gaussian blur kernel to an RGBA image using optimized C code.
    
    Parameters:
    -----------
    image : numpy.ndarray
        RGBA image of shape (height, width, 4) with dtype uint8
    sigma : float
        Standard deviation of the Gaussian kernel
    radius : int, optional
        Radius of the kernel. If None, calculated as ceil(3*sigma)
        
    Returns:
    --------
    numpy.ndarray
        Blurred RGBA image of same shape and dtype as input
    """
    # Validate input
    image = np.ascontiguousarray(image, dtype=np.uint8)
    if image.ndim != 3 or image.shape[2] != 4:
        raise ValueError("Image must be RGBA with shape (height, width, 4)")
    
    # Calculate radius if not provided
    if radius is None:
        radius = int(np.ceil(3 * sigma))
    
    # Create output array
    output = np.zeros_like(image)
    
    # Call C function
    _scatter_core.apply_gaussian_kernel_c(image, output, float(sigma), int(radius))
    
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