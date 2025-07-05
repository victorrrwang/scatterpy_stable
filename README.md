# FastScatter

A high-performance Python package for scatter plotting large datasets using C extensions and numpy optimization.

## Overview

FastScatter is inspired by the R speedyflowplot package and provides significant performance improvements over matplotlib for large scatter plots by:

- **C Extension Implementation**: Core rendering functions written in optimized C code
- **Direct Bitmap Rendering**: Points are rasterized directly to RGBA bitmaps
- **Alpha Blending**: Proper alpha compositing for overlapping points
- **Gaussian Blur**: Optional post-processing for smooth density visualization
- **Memory Efficient**: Minimal data copying between Python and C

## Performance

FastScatter can be **1.5-3x faster** than matplotlib for large datasets (100K+ points), with the performance gap increasing for larger datasets.

## Installation

### From Source

```bash
# Clone the repository
git clone <repository-url>
cd fastscatter

# Install dependencies
pip install -r requirements.txt

# Build the C extension
python setup.py build_ext --inplace

# Or install the package
pip install .
```

### Requirements

- Python >= 3.8
- numpy >= 1.20.0
- matplotlib >= 3.5.0
- pillow >= 8.0.0
- C compiler (gcc, clang, or MSVC)

## Quick Start

```python
import pandas as pd
from fastscatter import FastScatterPlot

# Load your data
df = pd.read_csv('your_data.csv')
x, y = df['x_column'].values, df['y_column'].values

# Create a fast scatter plot
plot = FastScatterPlot(width=1024, height=1024)
plot.scatter(x, y, color='#4080FF', alpha=64, blur_sigma=1.0)

# Save the plot
plot.save('scatter_plot.png', title='My Scatter Plot')
```

## API Reference

### FastScatterPlot Class

#### Constructor
```python
FastScatterPlot(width=1024, height=1024, dpi=100)
```

- `width`, `height`: Plot dimensions in pixels
- `dpi`: Dots per inch for display

#### Methods

##### scatter(x, y, color=None, alpha=128, blur_sigma=0.0)
Render scatter points to bitmap.

- `x`, `y`: Point coordinates (array-like)
- `color`: Color specification (hex string, RGB tuple, or array of colors)
- `alpha`: Transparency (0-255)
- `blur_sigma`: Gaussian blur standard deviation (0 = no blur)

##### set_xlim(x_min, x_max) / set_ylim(y_min, y_max)
Set axis limits.

##### show(title=None, xlabel=None, ylabel=None, figsize=None)
Display the plot using matplotlib.

##### save(filename, title=None, xlabel=None, ylabel=None, figsize=None, dpi=None)
Save the plot to file.

##### get_bitmap()
Get the raw RGBA bitmap data as numpy array.

##### Axis Labels and Titles
```python
set_title(title, **kwargs)           # Set plot title
set_xlabel(label, **kwargs)          # Set x-axis label
set_ylabel(label, **kwargs)          # Set y-axis label
grid(visible=True, **kwargs)         # Show/hide grid
```

##### Tick Control
```python
# Tick intervals and formatting
set_tick_interval(interval, axis='both')     # Set tick spacing (e.g., 0.5)
set_tick_format(format_str, axis='both')     # Set tick format (e.g., '%.1f')

# Tick appearance
set_tick_length(length, axis='both')         # Set tick mark length
set_tick_width(width, axis='both')           # Set tick mark width
set_tick_label_size(size, axis='both')       # Set tick label size
set_tick_direction(direction, axis='both')   # Set tick direction ('in', 'out', 'inout')
set_tick_color(color, axis='both')           # Set tick mark color
set_tick_label_color(color, axis='both')     # Set tick label color

# Custom tick positions and labels
set_xticks(ticks, labels=None, **kwargs)     # Set x-axis tick positions and optional labels
set_yticks(ticks, labels=None, **kwargs)     # Set y-axis tick positions and optional labels
set_xticklabels(labels, **kwargs)            # Set custom x-axis tick labels
set_yticklabels(labels, **kwargs)            # Set custom y-axis tick labels

# Get current tick information
get_xticks()                                 # Get current x-axis tick positions
get_yticks()                                 # Get current y-axis tick positions
get_xticklabels()                           # Get current x-axis tick labels
get_yticklabels()                           # Get current y-axis tick labels
```

##### Data Clipping
```python
# Clip data to minimum bounds
scatter(x, y, x_min=0, y_min=-1)            # Clip x ≥ 0, y ≥ -1
scatter_multi(x, y, labels, x_min=0)        # Clip x ≥ 0 for multi-population plots
```

### Core Functions

#### scatter_points_rgba(xy, rgba, x_lim, y_lim, width=1024, height=1024)
Low-level function for rendering points to RGBA bitmap.

#### apply_gaussian_kernel(image, sigma=1.0, radius=None)
Apply Gaussian blur to RGBA image.

#### create_color_array(n_points, color=None, alpha=128)
Create color arrays for scatter plotting.

## Examples

### Basic Usage
```python
from fastscatter import FastScatterPlot
import numpy as np

# Generate sample data
x = np.random.randn(100000)
y = np.random.randn(100000)

# Create plot
plot = FastScatterPlot()
plot.scatter(x, y, color='blue', alpha=64)
plot.show(title='Random Data')
```

### Multi-color Visualization
```python
# Create color array based on data
colors = np.zeros((len(x), 4), dtype=np.uint8)
colors[:, 0] = (np.abs(x) * 255 / np.max(np.abs(x))).astype(np.uint8)  # Red channel
colors[:, 2] = (np.abs(y) * 255 / np.max(np.abs(y))).astype(np.uint8)  # Blue channel
colors[:, 3] = 64  # Alpha

plot = FastScatterPlot()
plot.scatter(x, y, color=colors, blur_sigma=1.0)
plot.save('multicolor_plot.png')
```

### Performance Comparison
```python
import time
import matplotlib.pyplot as plt

# Time FastScatter
start = time.time()
plot = FastScatterPlot()
plot.scatter(x, y, color='blue', alpha=64)
fast_time = time.time() - start

# Time matplotlib
start = time.time()
plt.figure(figsize=(10, 10))
plt.scatter(x, y, alpha=0.25, s=1)
plt.close()
mpl_time = time.time() - start

print(f"FastScatter: {fast_time:.3f}s")
print(f"Matplotlib: {mpl_time:.3f}s")
print(f"Speedup: {mpl_time/fast_time:.1f}x")
```

### Advanced Tick Control
```python
from fastscatter import FastScatterPlot
import numpy as np

# Generate data
x = np.random.randn(10000)
y = np.random.randn(10000)

# Create plot with custom ticks
plot = (FastScatterPlot(width=800, height=600)
        .scatter(x, y, color='blue')
        .set_title('Custom Tick Example')
        .set_xlabel('X Values')
        .set_ylabel('Y Values')
        .set_xticks([-3, -1, 0, 1, 3], labels=['Very Low', 'Low', 'Zero', 'High', 'Very High'])
        .set_yticks([-2, 0, 2], labels=['Bottom', 'Middle', 'Top'])
        .set_tick_interval(0.5, axis='both')
        .set_tick_format('%.1f', axis='both')
        .set_tick_label_size(12)
        .grid(True))

plot.save('custom_ticks.png')
```

### Data Clipping
```python
# Generate data with negative values
x = np.random.randn(10000) * 2
y = np.random.randn(10000) * 2

# Clip data to minimum bounds
plot = FastScatterPlot(width=800, height=600)
plot.scatter(x, y, color='red', x_min=0, y_min=-1)  # Clip x ≥ 0, y ≥ -1
plot.set_title('Data Clipping Example')
plot.set_xlabel('X Values (clipped to ≥ 0)')
plot.set_ylabel('Y Values (clipped to ≥ -1)')
plot.save('data_clipping.png')
```

### Convenience Function with All Features
```python
from fastscatter import scatter

# Use convenience function with all new features
plot = scatter(
    x, y, 
    color='green',
    width=800, 
    height=600,
    title='Convenience Function Example',
    xlabel='X Values',
    ylabel='Y Values',
    x_min=0,                    # Data clipping
    y_min=-1,                   # Data clipping
    xticks=[0, 1, 2, 3],       # Custom tick positions
    xticklabels=['Start', 'Low', 'High', 'End'],  # Custom labels
    yticks=[-1, 0, 1],         # Custom tick positions
    yticklabels=['Bottom', 'Middle', 'Top'],      # Custom labels
    tick_interval=0.5,          # Tick spacing
    tick_format='%.1f',         # Tick format
    tick_label_size=12,         # Label size
    grid=True                   # Show grid
)

plot.save('convenience_example.png')
```

## Architecture

FastScatter follows the same approach as the R speedyflowplot package:

1. **Point Coordinates**: Convert to pixel coordinates based on plot limits
2. **C Rasterization**: Use optimized C code to render points to RGBA bitmap
3. **Alpha Blending**: Proper compositing for overlapping points
4. **Post-processing**: Optional Gaussian blur for density visualization
5. **Display**: Convert bitmap to image format for matplotlib display

### Key Optimizations

- **Contiguous Memory**: All arrays are made contiguous for C access
- **SIMD-friendly**: Code structure allows compiler auto-vectorization
- **Minimal Copying**: Direct manipulation of bitmap data
- **Efficient Blending**: Optimized alpha compositing algorithm

## Comparison with R Package

| Feature | R speedyflowplot | Python FastScatter |
|---------|------------------|-------------------|
| Core Language | C++ | C |
| Interface | R | Python |
| Memory Management | R GC | Python/numpy |
| Dependencies | R, Rcpp | numpy, matplotlib |
| Performance | Baseline | Similar or better |

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## License

This project is licensed under a Proprietary License - see the LICENSE file for details.

**Copyright (c) 2024 Victor Wang. All rights reserved.**

The FastScatter software is proprietary and confidential. Commercial use requires a separate license agreement. For licensing inquiries, please contact: victorrwang@gmail.com

## Acknowledgments

- Inspired by the R speedyflowplot package
- Uses numpy for efficient array operations
- Built with Python C API for maximum performance 