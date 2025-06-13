#!/usr/bin/env python3
"""
Benchmark script for the hyper-optimized FastScatter implementation.
Target: Match scattermore performance of 0.46 seconds for 10M points.
"""

import numpy as np
import time
import matplotlib.pyplot as plt
from fastscatter import FastScatterPlot

def generate_test_data(n_points):
    """Generate test data with some clustering."""
    np.random.seed(42)
    
    # Create clustered data similar to real scientific datasets
    n_clusters = 5
    points_per_cluster = n_points // n_clusters
    
    x_data = []
    y_data = []
    
    for i in range(n_clusters):
        # Random cluster center
        cx = np.random.uniform(-5, 5)
        cy = np.random.uniform(-5, 5)
        
        # Generate points around cluster center
        cluster_x = np.random.normal(cx, 1.0, points_per_cluster)
        cluster_y = np.random.normal(cy, 1.0, points_per_cluster)
        
        x_data.extend(cluster_x)
        y_data.extend(cluster_y)
    
    # Add remaining points if n_points not divisible by n_clusters
    remaining = n_points - len(x_data)
    if remaining > 0:
        x_data.extend(np.random.uniform(-10, 10, remaining))
        y_data.extend(np.random.uniform(-10, 10, remaining))
    
    return np.array(x_data), np.array(y_data)

def benchmark_backend(backend, x, y, width=1024, height=1024, warmup=True):
    """Benchmark a specific backend."""
    print(f"\n=== Testing {backend.upper()} Backend ===")
    
    # Warmup run
    if warmup:
        plot = FastScatterPlot(width, height, backend=backend)
        plot.scatter(x[:1000], y[:1000], color='blue', alpha=128)
        del plot
    
    # Actual benchmark
    start_time = time.time()
    
    plot = FastScatterPlot(width, height, backend=backend)
    plot.scatter(x, y, color='blue', alpha=128)
    
    end_time = time.time()
    render_time = end_time - start_time
    
    points_per_second = len(x) / render_time
    
    print(f"Points: {len(x):,}")
    print(f"Time: {render_time:.6f} seconds")
    print(f"Points/sec: {points_per_second:,.0f}")
    print(f"Megapoints/sec: {points_per_second/1e6:.2f}")
    
    return render_time, points_per_second, plot

def test_scaling():
    """Test performance scaling with different point counts."""
    print("=" * 60)
    print("FASTSCATTER HYPER-OPTIMIZATION BENCHMARK")
    print("Target: Match scattermore's 0.46s for 10M points")
    print("=" * 60)
    
    # Test different point counts
    test_sizes = [
        100_000,    # 100K
        500_000,    # 500K  
        1_000_000,  # 1M
        2_000_000,  # 2M
        5_000_000,  # 5M
        10_000_000, # 10M - The target!
    ]
    
    results = {}
    
    for n_points in test_sizes:
        print(f"\n{'='*20} {n_points:,} POINTS {'='*20}")
        
        # Generate test data
        print("Generating test data...")
        x, y = generate_test_data(n_points)
        
        # Test hyper_fast backend (our new optimized version)
        render_time, pps, plot = benchmark_backend('hyper_fast', x, y)
        results[n_points] = {
            'hyper_fast': {'time': render_time, 'pps': pps}
        }
        
        # Save output for the largest test
        if n_points == 10_000_000:
            print("Saving 10M point visualization...")
            plot.save(f'hyper_fast_10m.png', 
                     title=f'FastScatter Hyper-Fast: {n_points:,} points in {render_time:.3f}s',
                     xlabel='X Coordinate', ylabel='Y Coordinate')
        
        # Test other backends for comparison (only for smaller datasets)
        if n_points <= 1_000_000:
            render_time_fast, pps_fast, _ = benchmark_backend('fast', x, y)
            render_time_accurate, pps_accurate, _ = benchmark_backend('accurate', x, y)
            
            results[n_points]['fast'] = {'time': render_time_fast, 'pps': pps_fast}
            results[n_points]['accurate'] = {'time': render_time_accurate, 'pps': pps_accurate}
        
        del x, y, plot  # Free memory
    
    return results

def analyze_results(results):
    """Analyze and display benchmark results."""
    print("\n" + "="*60)
    print("PERFORMANCE ANALYSIS")
    print("="*60)
    
    # Find 10M point result
    if 10_000_000 in results:
        hyper_time = results[10_000_000]['hyper_fast']['time']
        hyper_pps = results[10_000_000]['hyper_fast']['pps']
        
        print(f"\n🎯 TARGET PERFORMANCE (10M points):")
        print(f"   Scattermore:     0.460 seconds")
        print(f"   FastScatter:     {hyper_time:.3f} seconds")
        
        if hyper_time <= 0.46:
            print(f"   ✅ SUCCESS! {0.46 - hyper_time:.3f}s faster than scattermore")
        else:
            print(f"   ❌ MISSED by {hyper_time - 0.46:.3f}s")
        
        print(f"   Performance:     {hyper_pps/1e6:.1f} million points/sec")
    
    # Performance scaling analysis
    print(f"\n📊 SCALING ANALYSIS:")
    print(f"{'Points':<12} {'Time (s)':<10} {'MP/s':<8} {'Efficiency':<12}")
    print("-" * 45)
    
    prev_time = None
    for n_points in sorted(results.keys()):
        if 'hyper_fast' in results[n_points]:
            time_val = results[n_points]['hyper_fast']['time']
            pps = results[n_points]['hyper_fast']['pps']
            
            if prev_time:
                efficiency = (prev_time * 2) / time_val  # Expect 2x time for 2x points
                eff_str = f"{efficiency:.2f}x"
            else:
                eff_str = "baseline"
            
            print(f"{n_points:<12,} {time_val:<10.3f} {pps/1e6:<8.1f} {eff_str:<12}")
            prev_time = time_val
    
    # Backend comparison for smaller datasets
    print(f"\n🔄 BACKEND COMPARISON (1M points):")
    if 1_000_000 in results and len(results[1_000_000]) > 1:
        for backend in ['hyper_fast', 'fast', 'accurate']:
            if backend in results[1_000_000]:
                time_val = results[1_000_000][backend]['time']
                pps = results[1_000_000][backend]['pps']
                print(f"   {backend:<12}: {time_val:.3f}s ({pps/1e6:.1f} MP/s)")

def test_different_resolutions():
    """Test performance with different output resolutions."""
    print(f"\n🖼️  RESOLUTION SCALING TEST (1M points):")
    print(f"{'Resolution':<12} {'Time (s)':<10} {'MP/s':<8} {'Pixels/s':<12}")
    print("-" * 50)
    
    # Generate 1M test points
    x, y = generate_test_data(1_000_000)
    
    resolutions = [
        (512, 512),
        (1024, 1024),
        (1536, 1536),
        (2048, 2048),
        (3072, 3072),
        (4096, 4096),
    ]
    
    for width, height in resolutions:
        render_time, pps, plot = benchmark_backend('hyper_fast', x, y, width, height, warmup=False)
        pixels_per_sec = (width * height) / render_time
        
        print(f"{width}x{height:<7} {render_time:<10.3f} {pps/1e6:<8.1f} {pixels_per_sec/1e6:<12.1f}")
        del plot

def main():
    """Main benchmark function."""
    # Run scaling test
    results = test_scaling()
    
    # Analyze results
    analyze_results(results)
    
    # Test different resolutions
    test_different_resolutions()
    
    print(f"\n🏁 BENCHMARK COMPLETE!")
    print(f"Output files generated: hyper_fast_10m.png")

if __name__ == "__main__":
    main() 