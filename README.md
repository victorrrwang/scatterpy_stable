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

This project is licensed under the GPL-3.0 License - see the LICENSE file for details.

## Acknowledgments

- Inspired by the R speedyflowplot package
- Uses numpy for efficient array operations
- Built with Python C API for maximum performance 