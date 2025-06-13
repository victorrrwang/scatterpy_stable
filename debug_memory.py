#!/usr/bin/env python3
"""
Debug script to identify memory allocation issues causing segmentation faults.
"""

import numpy as np
import sys
import traceback
from fastscatter import FastScatterPlot

def test_memory_allocation(n_points):
    """Test memory allocation for different point counts."""
    print(f"\nTesting {n_points:,} points...")
    
    try:
        # Generate data
        print("  Generating data...")
        x = np.random.randn(n_points) * 100
        y = np.random.randn(n_points) * 100
        print(f"  Data generated: {x.nbytes + y.nbytes:,} bytes")
        
        # Create plot
        print("  Creating FastScatterPlot...")
        plot = FastScatterPlot(width=1024, height=1024)
        
        # Calculate expected memory usage
        rgbwt_size = 1024 * 1024 * 5 * 4  # 5 channels, 4 bytes per float
        rgba_size = 1024 * 1024 * 4 * 1   # 4 channels, 1 byte per uint8
        print(f"  Expected RGBWT buffer: {rgbwt_size:,} bytes ({rgbwt_size/1024/1024:.1f} MB)")
        print(f"  Expected RGBA buffer: {rgba_size:,} bytes ({rgba_size/1024/1024:.1f} MB)")
        
        # Test scatter
        print("  Calling scatter...")
        plot.scatter(x, y, color='red', alpha=0.5)
        
        print("  Getting bitmap...")
        result = plot.get_bitmap()
        print(f"  ✅ Success! Result shape: {result.shape}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        print(f"  Exception type: {type(e).__name__}")
        traceback.print_exc()
        return False

def main():
    print("FastScatter Memory Debug")
    print("=" * 50)
    
    # Test progressively larger datasets
    test_sizes = [1000, 10000, 50000, 100000, 200000, 300000, 400000, 500000]
    
    max_successful = 0
    
    for n_points in test_sizes:
        success = test_memory_allocation(n_points)
        if success:
            max_successful = n_points
        else:
            print(f"\n💥 Failed at {n_points:,} points")
            print(f"Maximum successful size: {max_successful:,} points")
            break
    
    if max_successful == test_sizes[-1]:
        print(f"\n🎉 All tests passed! Maximum tested: {max_successful:,} points")

if __name__ == "__main__":
    main() 