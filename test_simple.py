#!/usr/bin/env python3
"""
Simple test to isolate segmentation fault issues.
"""

import numpy as np
from fastscatter import FastScatterPlot

def test_basic():
    """Test basic functionality with small dataset."""
    print("Testing basic functionality...")
    
    # Create small test data
    n_points = 1000
    x = np.random.randn(n_points)
    y = np.random.randn(n_points)
    
    print(f"Generated {n_points} test points")
    
    try:
        # Test FastScatterPlot class
        plot = FastScatterPlot(width=256, height=256)
        print("Created FastScatterPlot instance")
        
        plot.scatter(x, y, color='red', alpha=128)
        print("Added scatter points")
        
        bitmap = plot.get_bitmap()
        print(f"Got bitmap: {bitmap.shape}")
        
        print("✅ Basic test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Basic test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_core_functions():
    """Test core functions directly."""
    print("\nTesting core functions...")
    
    try:
        from fastscatter.core import scatter_points_fast
        
        # Create small test data
        n_points = 1000
        xy = np.random.randn(n_points, 2).astype(np.float64)
        rgba = np.array([255, 0, 0, 128], dtype=np.uint8)  # Red with alpha
        
        print(f"Testing scatter_points_fast with {n_points} points")
        
        result = scatter_points_fast(
            xy, rgba, 
            x_min=-3, x_max=3, y_min=-3, y_max=3,
            width=256, height=256
        )
        
        print(f"Got result: {result.shape}")
        print("✅ Core function test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Core function test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("FastScatter Simple Test")
    print("=" * 30)
    
    success = True
    success &= test_basic()
    success &= test_core_functions()
    
    if success:
        print("\n🎉 All tests passed!")
    else:
        print("\n💥 Some tests failed!")
    
    return success

if __name__ == "__main__":
    main() 