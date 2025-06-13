#!/usr/bin/env python3
"""
Incremental benchmark to safely test performance and find segfault threshold.
"""

import time
import numpy as np
import gc
from fastscatter.core import scatter_points_fast

def test_dataset_size(n_points, width=1024, height=1024):
    """Test a specific dataset size and measure performance."""
    print(f"\nTesting {n_points:,} points...")
    
    try:
        # Generate synthetic data
        start_time = time.time()
        xy = np.random.randn(n_points, 2).astype(np.float64)
        rgba = np.array([64, 128, 255, 32], dtype=np.uint8)  # Blue with low alpha
        data_time = time.time() - start_time
        
        # Calculate bounds
        x_min, x_max = np.min(xy[:, 0]), np.max(xy[:, 0])
        y_min, y_max = np.min(xy[:, 1]), np.max(xy[:, 1])
        
        # Test rendering
        start_time = time.time()
        result = scatter_points_fast(xy, rgba, x_min, x_max, y_min, y_max, width, height)
        render_time = time.time() - start_time
        
        # Calculate performance metrics
        points_per_second = n_points / render_time
        
        print(f"  ✅ Success!")
        print(f"  Data generation: {data_time:.6f}s")
        print(f"  Render time:     {render_time:.6f}s")
        print(f"  Points/second:   {points_per_second:,.0f}")
        print(f"  Result shape:    {result.shape}")
        
        # Clean up
        del xy, result
        gc.collect()
        
        return {
            'n_points': n_points,
            'data_time': data_time,
            'render_time': render_time,
            'points_per_second': points_per_second,
            'success': True
        }
        
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Clean up on failure
        gc.collect()
        
        return {
            'n_points': n_points,
            'error': str(e),
            'success': False
        }

def run_incremental_benchmark():
    """Run incremental benchmark with progressively larger datasets."""
    print("FastScatter Incremental Benchmark")
    print("=" * 50)
    print("Finding performance limits and segfault threshold")
    print()
    
    # Test progressively larger datasets
    test_sizes = [
        1_000,      # 1K
        10_000,     # 10K  
        100_000,    # 100K
        500_000,    # 500K
        1_000_000,  # 1M
        2_000_000,  # 2M
        5_000_000,  # 5M
        10_000_000, # 10M
        15_000_000, # 15M
        20_000_000, # 20M
    ]
    
    results = []
    max_successful_size = 0
    
    for n_points in test_sizes:
        result = test_dataset_size(n_points)
        results.append(result)
        
        if result['success']:
            max_successful_size = n_points
            
            # Check if we achieved sub-0.1s for 10M points
            if n_points == 10_000_000 and result['render_time'] < 0.1:
                print(f"\n🎉 TARGET ACHIEVED! 10M points in {result['render_time']:.6f}s (< 0.1s)")
        else:
            print(f"\n💥 Failed at {n_points:,} points - stopping benchmark")
            break
    
    return results, max_successful_size

def print_benchmark_summary(results, max_successful_size):
    """Print summary of benchmark results."""
    print(f"\n{'='*80}")
    print("INCREMENTAL BENCHMARK SUMMARY")
    print(f"{'='*80}")
    
    print(f"{'Points':<12} {'Render Time':<12} {'Points/sec':<15} {'Status':<10}")
    print("-" * 60)
    
    best_performance = 0
    best_size = 0
    
    for result in results:
        if result['success']:
            n_points = result['n_points']
            render_time = result['render_time']
            pps = result['points_per_second']
            status = "✅ OK"
            
            if pps > best_performance:
                best_performance = pps
                best_size = n_points
                
            print(f"{n_points:<12,} {render_time:<12.6f} {pps:<15,.0f} {status}")
        else:
            n_points = result['n_points']
            status = "❌ FAIL"
            print(f"{n_points:<12,} {'N/A':<12} {'N/A':<15} {status}")
    
    print(f"\nMax successful size: {max_successful_size:,} points")
    print(f"Best performance: {best_performance:,.0f} points/second at {best_size:,} points")
    
    # Check 10M point target
    for result in results:
        if result['success'] and result['n_points'] == 10_000_000:
            render_time = result['render_time']
            if render_time < 0.1:
                print(f"🎯 10M Point Target: ✅ ACHIEVED ({render_time:.6f}s < 0.1s)")
            else:
                print(f"🎯 10M Point Target: ❌ MISSED ({render_time:.6f}s >= 0.1s)")
            break

def main():
    """Main benchmark function."""
    results, max_size = run_incremental_benchmark()
    print_benchmark_summary(results, max_size)
    
    print(f"\nBenchmark completed!")

if __name__ == "__main__":
    main() 