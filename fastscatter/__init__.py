"""
FastScatter - Ultra-fast scatter plotting for Python

This package provides optimized scatter plotting capabilities using C extensions
and numpy for handling millions of points efficiently.
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .core import scatter_points_hyper_fast, scatter_points_fast, scatter_points_rgbwt, apply_gaussian_kernel


class FastScatterPlot:
    """
    Ultra-fast scatter plot renderer optimized for millions of points.
    
    This class provides high-performance scatter plotting using optimized C extensions
    with multiple rendering backends for different use cases:
    - hyper_fast: Scattermore-style simplified blending (~0.4s for 10M points)
    - fast: RGBWT with combined rendering (~0.6s for 10M points)  
    - accurate: Full RGBWT with proper alpha blending (~1.0s for 10M points)
    """
    
    def __init__(self, width=1024, height=1024, dpi=100, backend='hyper_fast'):
        """
        Initialize FastScatterPlot.
        
        Parameters:
        -----------
        width, height : int
            Canvas dimensions in pixels
        dpi : int
            Dots per inch for output
        backend : str, default='hyper_fast'
            Rendering backend: 'hyper_fast', 'fast', or 'accurate'
        """
        self.width = width
        self.height = height
        self.dpi = dpi
        self.backend = backend
        self.canvas = np.zeros((height, width, 4), dtype=np.uint8)
        self.x_min = self.x_max = self.y_min = self.y_max = None
        
    def set_limits(self, x_min, x_max, y_min, y_max):
        """Set the data coordinate limits."""
        self.x_min = x_min
        self.x_max = x_max
        self.y_min = y_min
        self.y_max = y_max
        
    def scatter(self, x, y, color='blue', alpha=128, size=1):
        """
        Add scatter points to the plot.
        
        Parameters:
        -----------
        x, y : array-like
            Point coordinates
        color : str or tuple
            Color specification
        alpha : int
            Alpha value (0-255)
        size : int
            Point size (currently ignored, all points are 1 pixel)
        """
        # Convert inputs to numpy arrays
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        
        # Auto-set limits if not specified
        if self.x_min is None:
            self.set_limits(np.min(x), np.max(x), np.min(y), np.max(y))
        
        # Parse color
        if isinstance(color, str):
            color_map = {
                'red': (255, 0, 0),
                'green': (0, 255, 0),
                'blue': (0, 0, 255),
                'black': (0, 0, 0),
                'white': (255, 255, 255),
                'cyan': (0, 255, 255),
                'magenta': (255, 0, 255),
                'yellow': (255, 255, 0),
            }
            if color.startswith('#'):
                # Parse hex color
                hex_color = color[1:]
                if len(hex_color) == 6:
                    r = int(hex_color[0:2], 16)
                    g = int(hex_color[2:4], 16)
                    b = int(hex_color[4:6], 16)
                    color = (r, g, b)
                else:
                    color = (128, 128, 128)  # Default gray
            else:
                color = color_map.get(color, (128, 128, 128))
        
        # Create RGBA array
        rgba = np.array([color[0], color[1], color[2], alpha], dtype=np.uint8)
        
        # Prepare coordinate array
        xy = np.column_stack([x, y])
        
        # Choose rendering function based on backend
        if self.backend == 'hyper_fast':
            # Scattermore-style simplified blending
            result = scatter_points_hyper_fast(
                xy, rgba, self.x_min, self.x_max, self.y_min, self.y_max, 
                self.width, self.height
            )
        elif self.backend == 'fast':
            # Combined RGBWT + RGBA conversion
            result = scatter_points_fast(
                xy, rgba, self.x_min, self.x_max, self.y_min, self.y_max, 
                self.width, self.height
            )
        else:  # 'accurate'
            # Full RGBWT with proper alpha blending
            result = scatter_points_rgbwt(
                xy, rgba, self.x_min, self.x_max, self.y_min, self.y_max, 
                self.width, self.height
            )
        
        # Blend with existing canvas using alpha compositing
        alpha_factor = result[:, :, 3:4] / 255.0
        inv_alpha = 1.0 - alpha_factor
        
        self.canvas = (result * alpha_factor + 
                      self.canvas.astype(np.float32) * inv_alpha).astype(np.uint8)
        
    def get_bitmap(self):
        """Get the current canvas as a numpy array."""
        return self.canvas.copy()
        
    def clear(self):
        """Clear the canvas."""
        self.canvas.fill(0)
        
    def save(self, filename, title=None, xlabel=None, ylabel=None, dpi=None):
        """
        Save the plot to a file with optional labels.
        
        Parameters:
        -----------
        filename : str
            Output filename
        title, xlabel, ylabel : str, optional
            Plot labels
        dpi : int, optional
            Output DPI (defaults to instance DPI)
        """
        if dpi is None:
            dpi = self.dpi
            
        # Convert to PIL Image
        # Flip vertically to match standard plot orientation
        image_data = np.flipud(self.canvas)
        image = Image.fromarray(image_data, 'RGBA')
        
        # Add labels if requested
        if title or xlabel or ylabel:
            # Create a larger image with space for labels
            label_height = 60 if title else 0
            label_height += 40 if xlabel else 0
            label_height += 40 if ylabel else 0
            
            new_height = self.height + label_height
            new_width = self.width + (60 if ylabel else 0)
            
            labeled_image = Image.new('RGBA', (new_width, new_height), (255, 255, 255, 255))
            
            # Paste the plot
            y_offset = 40 if title else 0
            x_offset = 60 if ylabel else 0
            labeled_image.paste(image, (x_offset, y_offset))
            
            # Add text labels
            draw = ImageDraw.Draw(labeled_image)
            try:
                font = ImageFont.truetype("arial.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            if title:
                bbox = draw.textbbox((0, 0), title, font=font)
                text_width = bbox[2] - bbox[0]
                draw.text(((new_width - text_width) // 2, 10), title, fill=(0, 0, 0, 255), font=font)
            
            if xlabel:
                bbox = draw.textbbox((0, 0), xlabel, font=font)
                text_width = bbox[2] - bbox[0]
                y_pos = new_height - 25
                draw.text(((new_width - text_width) // 2, y_pos), xlabel, fill=(0, 0, 0, 255), font=font)
            
            if ylabel:
                # Rotate text for y-label (simplified - just place vertically)
                draw.text((10, new_height // 2), ylabel, fill=(0, 0, 0, 255), font=font)
            
            image = labeled_image
        
        # Save with specified DPI
        image.save(filename, dpi=(dpi, dpi))


# Convenience function for quick plotting
def scatter_plot(x, y, color='blue', alpha=128, width=1024, height=1024, 
                filename=None, title=None, xlabel=None, ylabel=None, 
                backend='hyper_fast', dpi=100):
    """
    Quick scatter plot function.
    
    Parameters:
    -----------
    x, y : array-like
        Point coordinates
    color : str or tuple
        Point color
    alpha : int
        Alpha transparency (0-255)
    width, height : int
        Image dimensions
    filename : str, optional
        Save to file if provided
    title, xlabel, ylabel : str, optional
        Plot labels
    backend : str
        Rendering backend: 'hyper_fast', 'fast', or 'accurate'
    dpi : int
        Output resolution
        
    Returns:
    --------
    FastScatterPlot
        The plot object
    """
    plot = FastScatterPlot(width, height, dpi, backend)
    plot.scatter(x, y, color, alpha)
    
    if filename:
        plot.save(filename, title, xlabel, ylabel, dpi)
    
    return plot


__version__ = "0.2.0"
__all__ = ['FastScatterPlot', 'scatter_plot'] 