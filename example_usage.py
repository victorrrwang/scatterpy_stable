#!/usr/bin/env python3
"""
Simple example of using FastScatter with the example data.
"""

import pandas as pd
from fastscatter import FastScatterPlot

def main():
    print("FastScatter Example")
    print("=" * 20)
    
    # Load the example data
    print("Loading example data...")
    df = pd.read_csv('example_data/flowdata.test.csv')
    
    # Get the first two columns
    x = df.iloc[:, 0].values
    y = df.iloc[:, 1].values
    
    print(f"Loaded {len(x)} data points")
    print(f"X range: {x.min():.2f} to {x.max():.2f}")
    print(f"Y range: {y.min():.2f} to {y.max():.2f}")
    
    # Create a fast scatter plot
    print("\nCreating scatter plot...")
    
    plot = FastScatterPlot(width=1024, height=1024)
    plot.scatter(x, y, color='#4080FF', alpha=64, blur_sigma=1.0)
    
    # Save the plot
    plot.save('example_scatter.png', 
              title='Example Flow Data Scatter Plot',
              xlabel=df.columns[0], 
              ylabel=df.columns[1])
    
    print("Scatter plot saved as 'example_scatter.png'")
    
    # Show some statistics
    print(f"\nData statistics:")
    print(f"Column 1 ({df.columns[0]}): mean={x.mean():.2f}, std={x.std():.2f}")
    print(f"Column 2 ({df.columns[1]}): mean={y.mean():.2f}, std={y.std():.2f}")

if __name__ == "__main__":
    main() 