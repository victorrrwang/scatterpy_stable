#!/usr/bin/env python3
"""
Simple example of using FastScatter with the example data.
"""

import pandas as pd
import numpy as np
from fastscatter import FastScatterPlot

def main():
    print("FastScatter Example")
    print("=" * 20)
    
    # Generate sample data
    print("Generating sample data...")
    np.random.seed(42)
    x = np.random.randn(10000)
    y = np.random.randn(10000)
    
    print(f"Generated {len(x)} data points")
    print(f"X range: {x.min():.2f} to {x.max():.2f}")
    print(f"Y range: {y.min():.2f} to {y.max():.2f}")
    
    # Create a fast scatter plot
    print("\nCreating scatter plot...")
    
    plot = FastScatterPlot(width=1024, height=1024)
    plot.scatter(x, y, color='#4080FF')
    plot.set_title('Example Scatter Plot')
    plot.set_xlabel('X Values')
    plot.set_ylabel('Y Values')
    
    # Save the plot
    plot.save('example_scatter.png')
    
    print("Scatter plot saved as 'example_scatter.png'")
    
    # Show some statistics
    print(f"\nData statistics:")
    print(f"X: mean={x.mean():.2f}, std={x.std():.2f}")
    print(f"Y: mean={y.mean():.2f}, std={y.std():.2f}")

if __name__ == "__main__":
    main() 