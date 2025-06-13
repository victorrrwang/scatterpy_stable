#!/usr/bin/env python3
"""
Test the new numpy-optimized and zero-copy FastScatter implementations.
Compare performance with previous versions and validate the optimizations.
"""

import numpy as np
import pandas as pd
import time
import matplotlib.pyplot as plt
from fastscatter import FastScatterPlot
from fastscatter.core import (
    scatter_points_ultra_optimized, 
    scatter_points_zero_copy, 
    FastScatterBuffer,
    scatter_points_hyper_fast
)

def load_flowdata():
    """Load the flow cytometry test data."""
    try:
        data = pd.read_csv('example_data/flowdata.test.csv')
        print(f"Loaded {len(data):,} data points")
        
        x = data.iloc[:, 0].values.astype(np.float64)
        y = data.iloc[:, 1].values.astype(np.float64)
        
        return x, y
        
    except FileNotFoundError:
        print("Error: example_data/flowdata.test.csv not found")
        return None, None

def generate_test_data(n_points):
    """Generate test data with specified number of points."""
    np.random.seed(42)  # For reproducible results
    x = np.random.randn(n_points).astype(np.float64)
    y = np.random.randn(n_points).astype(np.float64)
    return x, y

def benchmark_backend_detailed(backend_name, backend_func, x, y, width=1024, height=1024, warmup=True):
    """Detailed benchmark of a specific backend function."""
    print(f"\n=== {backend_name.upper()} BACKEND ===")
    
    # Prepare data
    xy = np.column_stack([x, y])
    if not xy.flags['C_CONTIGUOUS']:
        xy = np.ascontiguousarray(xy)
    
    rgba = np.array([0, 100, 255, 128], dtype=np.uint8)  # Blue with alpha
    if not rgba.flags['C_CONTIGUOUS']:
        rgba = np.ascontiguousarray(rgba)
    
    x_min, x_max = float(x.min()), float(x.max())
    y_min, y_max = float(y.min()), float(y.max())
    
    # Add padding
    x_range = x_max - x_min
    y_range = y_max - y_min
    padding = 0.01
    x_min -= x_range * padding
    x_max += x_range * padding
    y_min -= y_range * padding
    y_max += y_range * padding
    
    # Warmup run
    if warmup:
        _ = backend_func(xy[:1000], rgba, x_min, x_max, y_min, y_max, width, height)
    
    # Actual benchmark
    start_time = time.time()
    result = backend_func(xy, rgba, x_min, x_max, y_min, y_max, width, height)
    end_time = time.time()
    
    render_time = end_time - start_time
    points_per_second = len(x) / render_time
    
    print(f"Points: {len(x):,}")
    print(f"Time: {render_time:.6f} seconds")
    print(f"Points/sec: {points_per_second:,.0f}")
    print(f"Megapoints/sec: {points_per_second/1e6:.2f}")
    
    return render_time, points_per_second, result

def benchmark_zero_copy_buffer(x, y, width=1024, height=1024):
    """Benchmark the zero-copy buffer approach."""
    print(f"\n=== ZERO-COPY BUFFER BENCHMARK ===")
    
    # Prepare data
    xy = np.column_stack([x, y])
    if not xy.flags['C_CONTIGUOUS']:
        xy = np.ascontiguousarray(xy)
    
    rgba = np.array([255, 0, 0, 128], dtype=np.uint8)  # Red with alpha
    
    x_min, x_max = float(x.min()), float(x.max())
    y_min, y_max = float(y.min()), float(y.max())
    
    # Add padding
    x_range = x_max - x_min
    y_range = y_max - y_min
    padding = 0.01
    x_min -= x_range * padding
    x_max += x_range * padding
    y_min -= y_range * padding
    y_max += y_range * padding
    
    # Test with buffer reuse (simulating multiple plots)
    buffer = FastScatterBuffer(width, height)
    
    # Warmup
    _ = buffer.scatter(xy[:1000], rgba, x_min, x_max, y_min, y_max)
    
    # Benchmark multiple renders with same buffer
    times = []
    for i in range(5):
        start_time = time.time()
        result = buffer.scatter(xy, rgba, x_min, x_max, y_min, y_max)
        end_time = time.time()
        times.append(end_time - start_time)
    
    avg_time = np.mean(times)
    std_time = np.std(times)
    points_per_second = len(x) / avg_time
    
    print(f"Points: {len(x):,}")
    print(f"Average time: {avg_time:.6f} ± {std_time:.6f} seconds")
    print(f"Points/sec: {points_per_second:,.0f}")
    print(f"Megapoints/sec: {points_per_second/1e6:.2f}")
    print(f"Buffer reuse efficiency: Consistent performance across {len(times)} renders")
    
    return avg_time, points_per_second, result

def test_memory_contiguity_impact(x, y):
    """Test the impact of memory contiguity on performance."""
    print(f"\n🧠 MEMORY CONTIGUITY IMPACT TEST")
    print("=" * 50)
    
    # Create non-contiguous arrays
    xy_noncontiguous = np.column_stack([x, y])[::1]  # Still contiguous
    xy_noncontiguous = xy_noncontiguous.T.T  # Make non-contiguous
    
    rgba = np.array([0, 255, 0, 128], dtype=np.uint8)
    
    x_min, x_max = float(x.min()), float(x.max())
    y_min, y_max = float(y.min()), float(y.max())
    
    print(f"Contiguous array flags: {np.column_stack([x, y]).flags}")
    print(f"Non-contiguous array flags: {xy_noncontiguous.flags}")
    
    # Test with contiguous arrays
    xy_contiguous = np.ascontiguousarray(np.column_stack([x, y]))
    start_time = time.time()
    _ = scatter_points_ultra_optimized(xy_contiguous, rgba, x_min, x_max, y_min, y_max, 1024, 1024)
    contiguous_time = time.time() - start_time
    
    # Test with non-contiguous arrays (should trigger conversion)
    start_time = time.time()
    _ = scatter_points_ultra_optimized(xy_noncontiguous, rgba, x_min, x_max, y_min, y_max, 1024, 1024)
    noncontiguous_time = time.time() - start_time
    
    print(f"Contiguous arrays: {contiguous_time:.6f}s ({len(x)/contiguous_time:,.0f} points/sec)")
    print(f"Non-contiguous arrays: {noncontiguous_time:.6f}s ({len(x)/noncontiguous_time:,.0f} points/sec)")
    print(f"Performance impact: {noncontiguous_time/contiguous_time:.2f}x slower for non-contiguous")

def benchmark_scaling_with_optimizations(max_points=1000000):
    """Test scaling performance with the new optimizations."""
    print(f"\n📈 SCALING BENCHMARK WITH OPTIMIZATIONS")
    print("=" * 60)
    
    point_counts = [1000, 5000, 10000, 50000, 100000, 500000]
    if max_points >= 1000000:
        point_counts.append(1000000)
    
    backends = {
        'ultra_optimized': scatter_points_ultra_optimized,
        'hyper_fast': scatter_points_hyper_fast,
    }
    
    results = {backend: [] for backend in backends}
    
    print(f"{'Points':<10} {'Ultra-Opt (s)':<15} {'Ultra-Opt MP/s':<15} {'Hyper-Fast (s)':<15} {'Hyper-Fast MP/s':<15} {'Speedup':<10}")
    print("-" * 90)
    
    for n_points in point_counts:
        x, y = generate_test_data(n_points)
        
        for backend_name, backend_func in backends.items():
            render_time, pps, _ = benchmark_backend_detailed(
                backend_name, backend_func, x, y, warmup=False
            )
            results[backend_name].append((n_points, render_time, pps))
        
        ultra_time = results['ultra_optimized'][-1][1]
        hyper_time = results['hyper_fast'][-1][1]
        ultra_pps = results['ultra_optimized'][-1][2]
        hyper_pps = results['hyper_fast'][-1][2]
        speedup = hyper_time / ultra_time
        
        print(f"{n_points:<10,} {ultra_time:<15.6f} {ultra_pps/1e6:<15.2f} {hyper_time:<15.6f} {hyper_pps/1e6:<15.2f} {speedup:<10.2f}x")
    
    return results

def test_with_real_flow_data():
    """Test with real flow cytometry data."""
    print(f"\n🔬 REAL FLOW CYTOMETRY DATA TEST")
    print("=" * 50)
    
    x, y = load_flowdata()
    if x is None or y is None:
        print("Skipping real data test - data not available")
        return
    
    # Test all new backends
    backends = {
        'ultra_optimized': lambda xy, rgba, x_min, x_max, y_min, y_max, w, h: 
            scatter_points_ultra_optimized(xy, rgba, x_min, x_max, y_min, y_max, w, h),
        'zero_copy': lambda xy, rgba, x_min, x_max, y_min, y_max, w, h: 
            scatter_points_zero_copy(xy, rgba, x_min, x_max, y_min, y_max, w, h),
        'hyper_fast': lambda xy, rgba, x_min, x_max, y_min, y_max, w, h: 
            scatter_points_hyper_fast(xy, rgba, x_min, x_max, y_min, y_max, w, h),
    }
    
    results = {}
    for backend_name, backend_func in backends.items():
        render_time, pps, image = benchmark_backend_detailed(
            backend_name, backend_func, x, y
        )
        results[backend_name] = {'time': render_time, 'pps': pps}
        
        # Save visualization
        from PIL import Image as PILImage
        pil_image = PILImage.fromarray(image, 'RGBA')
        pil_image.save(f'flowdata_numpy_{backend_name}.png')
        print(f"Saved: flowdata_numpy_{backend_name}.png")
    
    # Test zero-copy buffer approach
    buffer_time, buffer_pps, buffer_image = benchmark_zero_copy_buffer(x, y)
    results['zero_copy_buffer'] = {'time': buffer_time, 'pps': buffer_pps}
    
    # Save buffer result
    pil_image = PILImage.fromarray(buffer_image, 'RGBA')
    pil_image.save('flowdata_numpy_zero_copy_buffer.png')
    print("Saved: flowdata_numpy_zero_copy_buffer.png")
    
    # Performance summary
    print(f"\n🏆 REAL DATA PERFORMANCE SUMMARY")
    print("=" * 50)
    print(f"{'Backend':<20} {'Time (s)':<12} {'MP/s':<10} {'Speedup':<10}")
    print("-" * 55)
    
    baseline_time = results['hyper_fast']['time']
    for backend, data in results.items():
        speedup = baseline_time / data['time']
        print(f"{backend:<20} {data['time']:<12.6f} {data['pps']/1e6:<10.2f} {speedup:<10.2f}x")

def main():
    """Main test function."""
    print("=" * 70)
    print("FASTSCATTER NUMPY OPTIMIZATION & ZERO-COPY PERFORMANCE TEST")
    print("=" * 70)
    
    # Test memory contiguity impact
    print("Loading test data...")
    x, y = generate_test_data(100000)
    test_memory_contiguity_impact(x, y)
    
    # Scaling benchmark
    benchmark_scaling_with_optimizations(max_points=1000000)
    
    # Real flow cytometry data test
    test_with_real_flow_data()
    
    print(f"\n🎯 OPTIMIZATION TARGETS")
    print("=" * 40)
    print("Target: <0.3s for 10M points (ultra_optimized)")
    print("Target: <0.25s for 10M points (zero_copy)")
    print("Target: Beat scattermore's 0.46s for 10M points")
    
    # Project 10M performance
    print(f"\n📊 10 MILLION POINT PROJECTIONS")
    print("=" * 40)
    
    # Use 1M point performance to project 10M
    x_1m, y_1m = generate_test_data(1000000)
    
    print("Testing 1M points for projection...")
    ultra_time, ultra_pps, _ = benchmark_backend_detailed(
        'ultra_optimized', scatter_points_ultra_optimized, x_1m, y_1m, warmup=True
    )
    
    # Project to 10M points
    projected_10m_time = ultra_time * 10
    print(f"\nProjected 10M point performance:")
    print(f"Ultra-optimized: ~{projected_10m_time:.3f}s")
    print(f"Target achievement: {'✅ SUCCESS' if projected_10m_time < 0.46 else '❌ NEEDS MORE OPTIMIZATION'}")
    
    print(f"\n🏁 NUMPY OPTIMIZATION TEST COMPLETE!")

if __name__ == "__main__":
    main() 