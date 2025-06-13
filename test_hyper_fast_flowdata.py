#!/usr/bin/env python3
"""
Test the hyper-optimized FastScatter implementation with real flow cytometry data.
Compare all three backends (hyper_fast, fast, accurate) with the example data.
"""

import numpy as np
import pandas as pd
import time
import matplotlib.pyplot as plt
from fastscatter import FastScatterPlot

def load_flowdata():
    """Load the flow cytometry test data."""
    try:
        data = pd.read_csv('example_data/flowdata.test.csv')
        print(f"Loaded {len(data):,} data points")
        print(f"Data shape: {data.shape}")
        
        # Get the first two columns as x, y coordinates
        x = data.iloc[:, 0].values
        y = data.iloc[:, 1].values
        
        print(f"\nData statistics:")
        print(f"X range: {x.min():.3f} to {x.max():.3f}")
        print(f"Y range: {y.min():.3f} to {y.max():.3f}")
        print(f"X mean: {x.mean():.3f}, std: {x.std():.3f}")
        print(f"Y mean: {y.mean():.3f}, std: {y.std():.3f}")
        
        return x, y
        
    except FileNotFoundError:
        print("Error: example_data/flowdata.test.csv not found")
        return None, None

def benchmark_backend_with_flowdata(backend, x, y, width=1024, height=1024, save_image=True):
    """Benchmark a specific backend with flow cytometry data."""
    print(f"\n=== Testing {backend.upper()} Backend with Flow Data ===")
    
    # Warmup run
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
    
    # Save visualization
    if save_image:
        filename = f'flowdata_{backend}.png'
        plot.save(filename, 
                 title=f'Flow Cytometry Data - {backend.upper()} Backend',
                 xlabel='Forward Scatter', ylabel='Side Scatter')
        print(f"Saved: {filename}")
    
    return render_time, points_per_second, plot

def test_different_colors_and_alphas(x, y):
    """Test different color and alpha settings with the hyper_fast backend."""
    print(f"\n🎨 COLOR AND ALPHA TESTING (Hyper-Fast Backend)")
    print("=" * 60)
    
    test_configs = [
        {'color': 'blue', 'alpha': 64, 'name': 'Blue Low Alpha'},
        {'color': 'red', 'alpha': 128, 'name': 'Red Medium Alpha'},
        {'color': 'green', 'alpha': 192, 'name': 'Green High Alpha'},
        {'color': '#FF6600', 'alpha': 128, 'name': 'Orange Hex'},
        {'color': (255, 0, 255), 'alpha': 96, 'name': 'Magenta RGB'},
    ]
    
    for i, config in enumerate(test_configs):
        print(f"\nTesting {config['name']}...")
        
        start_time = time.time()
        plot = FastScatterPlot(1024, 1024, backend='hyper_fast')
        plot.scatter(x, y, color=config['color'], alpha=config['alpha'])
        render_time = time.time() - start_time
        
        filename = f'flowdata_color_test_{i+1}.png'
        plot.save(filename, title=f"Flow Data - {config['name']}")
        
        print(f"  Time: {render_time:.3f}s, Saved: {filename}")
        del plot

def test_resolution_scaling_flowdata(x, y):
    """Test different resolutions with flow cytometry data."""
    print(f"\n🖼️  RESOLUTION SCALING TEST (Flow Data)")
    print(f"{'Resolution':<12} {'Time (s)':<10} {'MP/s':<8} {'Pixels/s':<12}")
    print("-" * 50)
    
    resolutions = [
        (512, 512),
        (1024, 1024),
        (1536, 1536),
        (2048, 2048),
        (3072, 3072),
    ]
    
    for width, height in resolutions:
        start_time = time.time()
        plot = FastScatterPlot(width, height, backend='hyper_fast')
        plot.scatter(x, y, color='blue', alpha=128)
        render_time = time.time() - start_time
        
        points_per_second = len(x) / render_time
        pixels_per_sec = (width * height) / render_time
        
        print(f"{width}x{height:<7} {render_time:<10.3f} {points_per_second/1e6:<8.1f} {pixels_per_sec/1e6:<12.1f}")
        
        # Save the highest resolution version
        if width == 3072:
            plot.save(f'flowdata_ultra_highres_{width}x{height}.png',
                     title=f'Flow Cytometry Data - Ultra High Resolution ({width}×{height})')
            print(f"  Saved ultra high-res version: flowdata_ultra_highres_{width}x{height}.png")
        
        del plot

def compare_with_matplotlib(x, y, sample_size=50000):
    """Compare with matplotlib performance using a sample of the data."""
    print(f"\n📊 MATPLOTLIB COMPARISON")
    print("=" * 40)
    
    # Sample the data for matplotlib (it's too slow for full dataset)
    if len(x) > sample_size:
        indices = np.random.choice(len(x), sample_size, replace=False)
        x_sample = x[indices]
        y_sample = y[indices]
        print(f"Using {sample_size:,} point sample for matplotlib")
    else:
        x_sample = x
        y_sample = y
        print(f"Using full dataset ({len(x):,} points) for matplotlib")
    
    # Matplotlib benchmark
    start_time = time.time()
    plt.figure(figsize=(10, 10))
    plt.scatter(x_sample, y_sample, alpha=0.5, s=1)
    plt.title('Flow Cytometry Data - Matplotlib')
    plt.xlabel('Forward Scatter')
    plt.ylabel('Side Scatter')
    plt.savefig('flowdata_matplotlib_comparison.png', dpi=100)
    plt.close()
    matplotlib_time = time.time() - start_time
    
    matplotlib_pps = len(x_sample) / matplotlib_time
    
    # FastScatter benchmark with same sample
    start_time = time.time()
    plot = FastScatterPlot(1024, 1024, backend='hyper_fast')
    plot.scatter(x_sample, y_sample, color='blue', alpha=128)
    plot.save('flowdata_fastscatter_comparison.png',
             title='Flow Cytometry Data - FastScatter Hyper-Fast')
    fastscatter_time = time.time() - start_time
    
    fastscatter_pps = len(x_sample) / fastscatter_time
    
    print(f"\nPerformance Comparison ({len(x_sample):,} points):")
    print(f"  Matplotlib:   {matplotlib_time:.3f}s ({matplotlib_pps:,.0f} points/sec)")
    print(f"  FastScatter:  {fastscatter_time:.3f}s ({fastscatter_pps:,.0f} points/sec)")
    print(f"  Speedup:      {matplotlib_time/fastscatter_time:.1f}x faster")
    
    del plot

def test_memory_efficiency(x, y):
    """Test memory usage and efficiency."""
    print(f"\n💾 MEMORY EFFICIENCY TEST")
    print("=" * 40)
    
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    
    # Baseline memory
    baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
    print(f"Baseline memory: {baseline_memory:.1f} MB")
    
    # Test multiple plots in sequence
    for i in range(5):
        plot = FastScatterPlot(1024, 1024, backend='hyper_fast')
        plot.scatter(x, y, color='blue', alpha=128)
        
        current_memory = process.memory_info().rss / 1024 / 1024
        memory_increase = current_memory - baseline_memory
        
        print(f"Plot {i+1}: {current_memory:.1f} MB (+{memory_increase:.1f} MB)")
        
        del plot
    
    # Final memory check
    final_memory = process.memory_info().rss / 1024 / 1024
    print(f"Final memory: {final_memory:.1f} MB")
    print(f"Memory efficiency: {'✅ Good' if final_memory - baseline_memory < 50 else '⚠️  Check for leaks'}")

def main():
    """Main test function."""
    print("=" * 60)
    print("FASTSCATTER HYPER-OPTIMIZATION TEST WITH FLOW CYTOMETRY DATA")
    print("=" * 60)
    
    # Load flow cytometry data
    x, y = load_flowdata()
    if x is None or y is None:
        print("Failed to load data. Exiting.")
        return
    
    # Test all backends
    results = {}
    backends = ['hyper_fast', 'fast', 'accurate']
    
    for backend in backends:
        render_time, pps, plot = benchmark_backend_with_flowdata(backend, x, y)
        results[backend] = {'time': render_time, 'pps': pps}
        del plot
    
    # Performance analysis
    print(f"\n🏆 BACKEND PERFORMANCE SUMMARY")
    print("=" * 50)
    print(f"{'Backend':<12} {'Time (s)':<10} {'MP/s':<8} {'Speedup':<10}")
    print("-" * 45)
    
    baseline_time = results['accurate']['time']  # Use accurate as baseline
    for backend in backends:
        time_val = results[backend]['time']
        pps = results[backend]['pps']
        speedup = baseline_time / time_val
        print(f"{backend:<12} {time_val:<10.3f} {pps/1e6:<8.1f} {speedup:<10.1f}x")
    
    # Additional tests
    test_different_colors_and_alphas(x, y)
    test_resolution_scaling_flowdata(x, y)
    compare_with_matplotlib(x, y)
    test_memory_efficiency(x, y)
    
    print(f"\n🏁 FLOW CYTOMETRY DATA TEST COMPLETE!")
    print(f"Generated files:")
    print(f"  - flowdata_hyper_fast.png")
    print(f"  - flowdata_fast.png") 
    print(f"  - flowdata_accurate.png")
    print(f"  - flowdata_color_test_*.png (5 files)")
    print(f"  - flowdata_ultra_highres_3072x3072.png")
    print(f"  - flowdata_matplotlib_comparison.png")
    print(f"  - flowdata_fastscatter_comparison.png")

if __name__ == "__main__":
    main() 