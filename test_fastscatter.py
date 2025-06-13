#!/usr/bin/env python3
"""
Test script for the FastScatter package using the example flow data.
"""

import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from fastscatter import FastScatterPlot, quick_scatter

def load_sample_data(filename, max_points=None):
    """Load and sample the flow data."""
    print(f"Loading data from {filename}...")
    df = pd.read_csv(filename)
    
    if max_points and len(df) > max_points:
        # Sample the data for faster testing
        df = df.sample(n=max_points, random_state=42)
        print(f"Sampled {max_points} points from {len(df)} total points")
    
    print(f"Data shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    
    return df

def benchmark_comparison(x, y, title="Benchmark Comparison"):
    """Compare FastScatter vs matplotlib performance."""
    print(f"\n{title}")
    print("=" * 50)
    
    # Test FastScatter
    print("Testing FastScatter...")
    start_time = time.time()
    
    fast_plot = FastScatterPlot(width=1024, height=1024)
    fast_plot.scatter(x, y, color='#4080FF', alpha=64, blur_sigma=0.5)
    
    fastscatter_time = time.time() - start_time
    print(f"FastScatter time: {fastscatter_time:.3f} seconds")
    
    # Test matplotlib
    print("Testing matplotlib...")
    start_time = time.time()
    
    plt.figure(figsize=(10, 10))
    plt.scatter(x, y, alpha=0.25, s=1, c='#4080FF')
    plt.close()
    
    matplotlib_time = time.time() - start_time
    print(f"Matplotlib time: {matplotlib_time:.3f} seconds")
    
    speedup = matplotlib_time / fastscatter_time
    print(f"Speedup: {speedup:.1f}x faster")
    
    return fast_plot, fastscatter_time, matplotlib_time

def main():
    """Main test function."""
    print("FastScatter Performance Test")
    print("=" * 40)
    
    # Load the example data
    try:
        df = load_sample_data('example_data/flowdata.test.csv', max_points=100000)
    except FileNotFoundError:
        print("Example data not found. Generating synthetic data...")
        # Generate synthetic data similar to flow cytometry
        np.random.seed(42)
        n_points = 100000
        x = np.random.lognormal(mean=3, sigma=0.5, size=n_points)
        y = np.random.lognormal(mean=3, sigma=0.5, size=n_points)
        df = pd.DataFrame({'x': x, 'y': y})
    
    # Use first two columns for plotting
    x = df.iloc[:, 0].values
    y = df.iloc[:, 1].values
    
    print(f"Plotting {len(x)} points...")
    
    # Benchmark comparison
    fast_plot, fast_time, mpl_time = benchmark_comparison(x, y)
    
    # Create and save a high-quality plot
    print("\nCreating high-quality plot...")
    
    # Create a beautiful plot with the FastScatter package
    plot = FastScatterPlot(width=2048, height=2048, dpi=150)
    plot.scatter(x, y, color='#2E86AB', alpha=48, blur_sigma=1.0)
    
    # Save the plot
    plot.save('fastscatter_demo.png', 
              title='High-Performance Scatter Plot Demo',
              xlabel='X Values', 
              ylabel='Y Values',
              dpi=150)
    
    print("Saved high-quality plot as 'fastscatter_demo.png'")
    
    # Test different visualization styles
    print("\nTesting different visualization styles...")
    
    # Style 1: Dense points with blur
    plot1 = FastScatterPlot(width=1024, height=1024)
    plot1.scatter(x, y, color='#FF6B35', alpha=32, blur_sigma=1.5)
    plot1.save('style1_dense_blur.png', title='Dense Points with Blur')
    
    # Style 2: Sharp points, higher alpha
    plot2 = FastScatterPlot(width=1024, height=1024)
    plot2.scatter(x, y, color='#004E89', alpha=128, blur_sigma=0.0)
    plot2.save('style2_sharp_points.png', title='Sharp Points')
    
    # Style 3: Multi-color based on density
    # Create color array based on position
    colors = np.zeros((len(x), 4), dtype=np.uint8)
    # Map x values to red channel
    x_norm = (x - x.min()) / (x.max() - x.min())
    colors[:, 0] = (x_norm * 255).astype(np.uint8)
    # Map y values to blue channel  
    y_norm = (y - y.min()) / (y.max() - y.min())
    colors[:, 2] = (y_norm * 255).astype(np.uint8)
    # Set alpha
    colors[:, 3] = 64
    
    plot3 = FastScatterPlot(width=1024, height=1024)
    plot3.scatter(x, y, color=colors, blur_sigma=0.8)
    plot3.save('style3_multicolor.png', title='Multi-color Visualization')
    
    print("Created visualization styles:")
    print("- style1_dense_blur.png")
    print("- style2_sharp_points.png") 
    print("- style3_multicolor.png")
    
    # Performance summary
    print(f"\nPerformance Summary:")
    print(f"Points plotted: {len(x):,}")
    print(f"FastScatter: {fast_time:.3f}s")
    print(f"Matplotlib: {mpl_time:.3f}s")
    print(f"Speedup: {mpl_time/fast_time:.1f}x")
    
    print("\nTest completed successfully!")

if __name__ == "__main__":
    main() 