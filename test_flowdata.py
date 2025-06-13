#!/usr/bin/env python3
"""
Test script for plotting real flow cytometry data using FastScatter.
"""

import time
import numpy as np
import pandas as pd
from fastscatter import FastScatterPlot
from fastscatter.core import scatter_points_fast
import matplotlib.pyplot as plt

def load_flowdata():
    """Load the flow cytometry data."""
    print("Loading flow cytometry data...")
    start_time = time.time()
    
    df = pd.read_csv('example_data/flowdata.test.csv')
    load_time = time.time() - start_time
    
    print(f"Data loaded in {load_time:.3f}s")
    print(f"Data shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    
    # Get the first two columns (typically FSC-A and SSC-A)
    x = df.iloc[:, 0].values
    y = df.iloc[:, 1].values
    
    print(f"X range: {np.min(x):.2f} to {np.max(x):.2f}")
    print(f"Y range: {np.min(y):.2f} to {np.max(y):.2f}")
    print(f"Number of points: {len(x):,}")
    
    return x, y, df

def test_fastscatter_class(x, y):
    """Test using the FastScatterPlot class."""
    print(f"\n{'='*60}")
    print("TESTING FASTSCATTER CLASS")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    # Create plot with high resolution
    plot = FastScatterPlot(width=2048, height=2048, dpi=150)
    setup_time = time.time()
    
    # Add scatter points with semi-transparent blue
    plot.scatter(x, y, color='#4080FF', alpha=32)
    render_time = time.time()
    
    # Get bitmap
    bitmap = plot.get_bitmap()
    bitmap_time = time.time()
    
    # Save the plot
    plot.save('flowdata_fastscatter.png',
              title='Flow Cytometry Data - FastScatter',
              xlabel='FSC-A (Forward Scatter)',
              ylabel='SSC-A (Side Scatter)',
              dpi=150)
    save_time = time.time()
    
    # Calculate timings
    setup_duration = setup_time - start_time
    render_duration = render_time - setup_time
    bitmap_duration = bitmap_time - render_time
    save_duration = save_time - bitmap_time
    total_time = save_time - start_time
    
    print(f"FastScatter Class Results:")
    print(f"  Setup time:    {setup_duration:.6f}s")
    print(f"  Render time:   {render_duration:.6f}s")
    print(f"  Bitmap time:   {bitmap_duration:.6f}s")
    print(f"  Save time:     {save_duration:.6f}s")
    print(f"  Total time:    {total_time:.6f}s")
    print(f"  Points/second: {len(x)/render_duration:,.0f}")
    print(f"  Bitmap shape:  {bitmap.shape}")
    print(f"  Output saved:  flowdata_fastscatter.png")
    
    return {
        'setup_time': setup_duration,
        'render_time': render_duration,
        'bitmap_time': bitmap_duration,
        'save_time': save_duration,
        'total_time': total_time,
        'points_per_second': len(x)/render_duration
    }

def test_core_function(x, y):
    """Test using the core scatter_points_fast function directly."""
    print(f"\n{'='*60}")
    print("TESTING CORE FUNCTION")
    print(f"{'='*60}")
    
    # Prepare data
    xy = np.column_stack([x, y])
    rgba = np.array([64, 128, 255, 32], dtype=np.uint8)  # Blue with low alpha
    x_min, x_max = np.min(x), np.max(x)
    y_min, y_max = np.min(y), np.max(y)
    
    start_time = time.time()
    bitmap = scatter_points_fast(xy, rgba, x_min, x_max, y_min, y_max, 2048, 2048)
    total_time = time.time() - start_time
    
    print(f"Core Function Results:")
    print(f"  Total time:    {total_time:.6f}s")
    print(f"  Points/second: {len(x)/total_time:,.0f}")
    print(f"  Bitmap shape:  {bitmap.shape}")
    
    # Save the bitmap using matplotlib
    plt.figure(figsize=(10, 10), dpi=150)
    plt.imshow(bitmap, extent=[x_min, x_max, y_min, y_max], 
               origin='lower', aspect='auto')
    plt.title('Flow Cytometry Data - Core Function')
    plt.xlabel('FSC-A (Forward Scatter)')
    plt.ylabel('SSC-A (Side Scatter)')
    plt.tight_layout()
    plt.savefig('flowdata_core.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"  Output saved:  flowdata_core.png")
    
    return {
        'total_time': total_time,
        'points_per_second': len(x)/total_time
    }

def compare_with_matplotlib(x, y, sample_size=50000):
    """Compare performance with matplotlib scatter plot."""
    print(f"\n{'='*60}")
    print("COMPARING WITH MATPLOTLIB")
    print(f"{'='*60}")
    
    # Sample data for matplotlib (it's too slow for full dataset)
    if len(x) > sample_size:
        indices = np.random.choice(len(x), sample_size, replace=False)
        x_sample = x[indices]
        y_sample = y[indices]
        print(f"Using {sample_size:,} random samples for matplotlib comparison")
    else:
        x_sample = x
        y_sample = y
        print(f"Using all {len(x):,} points for matplotlib")
    
    start_time = time.time()
    plt.figure(figsize=(10, 10), dpi=150)
    plt.scatter(x_sample, y_sample, c='blue', alpha=0.1, s=1)
    plt.title('Flow Cytometry Data - Matplotlib')
    plt.xlabel('FSC-A (Forward Scatter)')
    plt.ylabel('SSC-A (Side Scatter)')
    plt.tight_layout()
    plt.savefig('flowdata_matplotlib.png', dpi=150, bbox_inches='tight')
    plt.close()
    total_time = time.time() - start_time
    
    print(f"Matplotlib Results:")
    print(f"  Total time:    {total_time:.6f}s")
    print(f"  Points/second: {len(x_sample)/total_time:,.0f}")
    print(f"  Points used:   {len(x_sample):,}")
    print(f"  Output saved:  flowdata_matplotlib.png")
    
    return {
        'total_time': total_time,
        'points_per_second': len(x_sample)/total_time,
        'points_used': len(x_sample)
    }

def analyze_data_characteristics(x, y):
    """Analyze the characteristics of the flow cytometry data."""
    print(f"\n{'='*60}")
    print("DATA ANALYSIS")
    print(f"{'='*60}")
    
    print(f"Dataset Statistics:")
    print(f"  Total points:     {len(x):,}")
    print(f"  X (FSC-A) range:  {np.min(x):.1f} to {np.max(x):.1f}")
    print(f"  Y (SSC-A) range:  {np.min(y):.1f} to {np.max(y):.1f}")
    print(f"  X mean ± std:     {np.mean(x):.1f} ± {np.std(x):.1f}")
    print(f"  Y mean ± std:     {np.mean(y):.1f} ± {np.std(y):.1f}")
    print(f"  Correlation:      {np.corrcoef(x, y)[0, 1]:.3f}")
    
    # Check for typical flow cytometry ranges
    if np.max(x) > 100000:
        print(f"  Data appears to be linear scale")
    else:
        print(f"  Data appears to be log scale or normalized")

def main():
    """Main test function."""
    print("FastScatter Flow Cytometry Data Test")
    print("=" * 50)
    
    # Load the data
    x, y, df = load_flowdata()
    
    # Analyze data characteristics
    analyze_data_characteristics(x, y)
    
    # Test FastScatter class
    class_results = test_fastscatter_class(x, y)
    
    # Test core function
    core_results = test_core_function(x, y)
    
    # Compare with matplotlib
    matplotlib_results = compare_with_matplotlib(x, y)
    
    # Print summary
    print(f"\n{'='*80}")
    print("PERFORMANCE SUMMARY")
    print(f"{'='*80}")
    
    print(f"Dataset: {len(x):,} flow cytometry data points")
    print(f"")
    print(f"FastScatter Class:")
    print(f"  Render time:   {class_results['render_time']:.6f}s")
    print(f"  Points/second: {class_results['points_per_second']:,.0f}")
    print(f"")
    print(f"Core Function:")
    print(f"  Total time:    {core_results['total_time']:.6f}s")
    print(f"  Points/second: {core_results['points_per_second']:,.0f}")
    print(f"")
    print(f"Matplotlib (sample):")
    print(f"  Total time:    {matplotlib_results['total_time']:.6f}s")
    print(f"  Points/second: {matplotlib_results['points_per_second']:,.0f}")
    print(f"  Points used:   {matplotlib_results['points_used']:,}")
    
    # Calculate speedup
    best_fastscatter = min(class_results['render_time'], core_results['total_time'])
    if matplotlib_results['points_used'] == len(x):
        speedup = matplotlib_results['total_time'] / best_fastscatter
        print(f"")
        print(f"FastScatter speedup: {speedup:.1f}x faster than matplotlib")
    
    print(f"")
    print(f"Generated files:")
    print(f"  - flowdata_fastscatter.png (FastScatter class)")
    print(f"  - flowdata_core.png (Core function)")
    print(f"  - flowdata_matplotlib.png (Matplotlib comparison)")

if __name__ == "__main__":
    main() 