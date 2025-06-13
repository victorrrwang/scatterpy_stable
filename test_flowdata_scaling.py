#!/usr/bin/env python3
"""
Test FastScatter performance scaling with real flow cytometry data.
"""

import time
import numpy as np
import pandas as pd
from fastscatter.core import scatter_points_fast
import gc

def load_flowdata():
    """Load the flow cytometry data."""
    print("Loading flow cytometry data...")
    df = pd.read_csv('example_data/flowdata.test.csv')
    x = df.iloc[:, 0].values
    y = df.iloc[:, 1].values
    print(f"Loaded {len(x):,} data points")
    return x, y

def test_performance_scaling(x, y):
    """Test performance with different point counts."""
    print(f"\n{'='*70}")
    print("FASTSCATTER PERFORMANCE SCALING TEST")
    print(f"{'='*70}")
    
    # Test different point counts
    test_sizes = [1000, 5000, 10000, 25000, 50000, 75000, len(x)]
    results = []
    
    print(f"{'Points':<10} {'Time (s)':<12} {'Points/sec':<15} {'Efficiency':<12}")
    print("-" * 60)
    
    for n_points in test_sizes:
        if n_points > len(x):
            continue
            
        # Sample the data
        if n_points == len(x):
            x_test = x
            y_test = y
        else:
            indices = np.random.choice(len(x), n_points, replace=False)
            x_test = x[indices]
            y_test = y[indices]
        
        # Prepare data
        xy = np.column_stack([x_test, y_test])
        rgba = np.array([64, 128, 255, 32], dtype=np.uint8)
        x_min, x_max = np.min(x_test), np.max(x_test)
        y_min, y_max = np.min(y_test), np.max(y_test)
        
        # Benchmark
        start_time = time.time()
        bitmap = scatter_points_fast(xy, rgba, x_min, x_max, y_min, y_max, 1024, 1024)
        total_time = time.time() - start_time
        
        points_per_second = n_points / total_time
        
        # Calculate efficiency (points per second per 1000 points)
        efficiency = points_per_second / 1000
        
        print(f"{n_points:<10,} {total_time:<12.6f} {points_per_second:<15,.0f} {efficiency:<12.1f}")
        
        results.append({
            'n_points': n_points,
            'time': total_time,
            'points_per_second': points_per_second,
            'efficiency': efficiency
        })
        
        # Clean up
        del xy, bitmap
        gc.collect()
    
    return results

def analyze_scaling_results(results):
    """Analyze the scaling characteristics."""
    print(f"\n{'='*70}")
    print("SCALING ANALYSIS")
    print(f"{'='*70}")
    
    # Find best performance
    best_result = max(results, key=lambda r: r['points_per_second'])
    print(f"Best performance: {best_result['points_per_second']:,.0f} points/sec at {best_result['n_points']:,} points")
    
    # Check if performance scales linearly
    print(f"\nScaling characteristics:")
    for i in range(1, len(results)):
        prev = results[i-1]
        curr = results[i]
        
        size_ratio = curr['n_points'] / prev['n_points']
        time_ratio = curr['time'] / prev['time']
        
        if time_ratio > 0:
            scaling_efficiency = size_ratio / time_ratio
            print(f"  {prev['n_points']:,} → {curr['n_points']:,}: "
                  f"{size_ratio:.1f}x size, {time_ratio:.1f}x time, "
                  f"{scaling_efficiency:.2f} efficiency")
    
    # Estimate performance for larger datasets
    print(f"\nProjected performance for larger datasets:")
    avg_pps = np.mean([r['points_per_second'] for r in results[-3:]])  # Average of last 3 results
    
    for target_size in [500_000, 1_000_000, 5_000_000, 10_000_000]:
        estimated_time = target_size / avg_pps
        print(f"  {target_size:,} points: ~{estimated_time:.3f}s")
        
        if target_size == 10_000_000:
            if estimated_time < 0.1:
                print(f"    ✅ Would achieve sub-0.1s target!")
            else:
                print(f"    ❌ Would miss sub-0.1s target by {estimated_time - 0.1:.3f}s")

def test_different_resolutions(x, y, n_points=50000):
    """Test performance with different output resolutions."""
    print(f"\n{'='*70}")
    print("RESOLUTION SCALING TEST")
    print(f"{'='*70}")
    
    # Sample data
    indices = np.random.choice(len(x), n_points, replace=False)
    x_test = x[indices]
    y_test = y[indices]
    
    xy = np.column_stack([x_test, y_test])
    rgba = np.array([64, 128, 255, 32], dtype=np.uint8)
    x_min, x_max = np.min(x_test), np.max(x_test)
    y_min, y_max = np.min(y_test), np.max(y_test)
    
    resolutions = [
        (512, 512),
        (1024, 1024),
        (1536, 1536),
        (2048, 2048),
        (3072, 3072),
        (4096, 4096)
    ]
    
    print(f"Testing with {n_points:,} points")
    print(f"{'Resolution':<12} {'Pixels':<12} {'Time (s)':<12} {'Points/sec':<15} {'Pixels/sec':<15}")
    print("-" * 80)
    
    for width, height in resolutions:
        start_time = time.time()
        bitmap = scatter_points_fast(xy, rgba, x_min, x_max, y_min, y_max, width, height)
        total_time = time.time() - start_time
        
        total_pixels = width * height
        points_per_second = n_points / total_time
        pixels_per_second = total_pixels / total_time
        
        print(f"{width}x{height:<7} {total_pixels:<12,} {total_time:<12.6f} "
              f"{points_per_second:<15,.0f} {pixels_per_second:<15,.0f}")
        
        del bitmap
        gc.collect()

def main():
    """Main test function."""
    print("FastScatter Flow Cytometry Scaling Test")
    print("=" * 50)
    
    # Load data
    x, y = load_flowdata()
    
    # Test performance scaling
    results = test_performance_scaling(x, y)
    
    # Analyze results
    analyze_scaling_results(results)
    
    # Test different resolutions
    test_different_resolutions(x, y)
    
    print(f"\nScaling test completed!")

if __name__ == "__main__":
    main() 