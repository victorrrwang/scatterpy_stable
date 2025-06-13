#!/usr/bin/env python3
"""
Benchmark FastScatter vs matplotlib with 10 million synthetic data points.
"""

import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from fastscatter import FastScatterPlot
import gc
import psutil
import os

def analyze_example_data():
    """Analyze the example data to create realistic synthetic data."""
    print("Analyzing example data characteristics...")
    
    try:
        df = pd.read_csv('example_data/flowdata.test.csv')
        x_real = df.iloc[:, 0].values
        y_real = df.iloc[:, 1].values
        
        # Calculate statistics
        x_stats = {
            'mean': np.mean(x_real),
            'std': np.std(x_real),
            'min': np.min(x_real),
            'max': np.max(x_real),
            'skew': float(np.mean(((x_real - np.mean(x_real)) / np.std(x_real)) ** 3))
        }
        
        y_stats = {
            'mean': np.mean(y_real),
            'std': np.std(y_real),
            'min': np.min(y_real),
            'max': np.max(y_real),
            'skew': float(np.mean(((y_real - np.mean(y_real)) / np.std(y_real)) ** 3))
        }
        
        # Calculate correlation
        correlation = np.corrcoef(x_real, y_real)[0, 1]
        
        print(f"Real data analysis:")
        print(f"  X: mean={x_stats['mean']:.3f}, std={x_stats['std']:.3f}, skew={x_stats['skew']:.3f}")
        print(f"  Y: mean={y_stats['mean']:.3f}, std={y_stats['std']:.3f}, skew={y_stats['skew']:.3f}")
        print(f"  Correlation: {correlation:.3f}")
        
        return x_stats, y_stats, correlation
        
    except FileNotFoundError:
        print("Example data not found, using default flow cytometry-like parameters")
        # Default parameters based on typical flow cytometry data
        x_stats = {'mean': 1.6, 'std': 0.54, 'min': -0.86, 'max': 4.33, 'skew': 0.5}
        y_stats = {'mean': 2.5, 'std': 1.02, 'min': -0.78, 'max': 4.34, 'skew': -0.2}
        correlation = 0.15
        return x_stats, y_stats, correlation

def generate_synthetic_data(n_points, x_stats, y_stats, correlation):
    """Generate synthetic data with similar characteristics to the real data."""
    print(f"Generating {n_points:,} synthetic data points...")
    
    # Generate correlated normal data
    mean = [x_stats['mean'], y_stats['mean']]
    cov = [[x_stats['std']**2, correlation * x_stats['std'] * y_stats['std']],
           [correlation * x_stats['std'] * y_stats['std'], y_stats['std']**2]]
    
    # Generate base data
    data = np.random.multivariate_normal(mean, cov, n_points)
    x, y = data[:, 0], data[:, 1]
    
    # Add some skewness to match real data characteristics
    if x_stats['skew'] != 0:
        x_skew_factor = np.random.exponential(1, n_points) - 1
        x += x_skew_factor * x_stats['skew'] * x_stats['std'] * 0.1
    
    if y_stats['skew'] != 0:
        y_skew_factor = np.random.exponential(1, n_points) - 1
        y += y_skew_factor * y_stats['skew'] * y_stats['std'] * 0.1
    
    # Clip to reasonable bounds
    x = np.clip(x, x_stats['min'] - 1, x_stats['max'] + 1)
    y = np.clip(y, y_stats['min'] - 1, y_stats['max'] + 1)
    
    print(f"Generated data statistics:")
    print(f"  X: mean={np.mean(x):.3f}, std={np.std(x):.3f}")
    print(f"  Y: mean={np.mean(y):.3f}, std={np.std(y):.3f}")
    print(f"  Correlation: {np.corrcoef(x, y)[0, 1]:.3f}")
    
    return x, y

def get_memory_usage():
    """Get current memory usage in MB."""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024

def benchmark_fastscatter(x, y, width=2048, height=2048):
    """Benchmark FastScatter performance."""
    print(f"\n{'='*60}")
    print("FASTSCATTER BENCHMARK")
    print(f"{'='*60}")
    
    mem_before = get_memory_usage()
    start_time = time.time()
    
    # Create plot
    plot = FastScatterPlot(width=width, height=height)
    
    setup_time = time.time()
    
    # Render points
    plot.scatter(x, y, color='#4080FF', alpha=32, blur_sigma=0.0)
    
    render_time = time.time()
    
    # Save plot
    plot.save('benchmark_fastscatter_10m.png', 
              title=f'FastScatter: {len(x):,} Points',
              xlabel='X Values', 
              ylabel='Y Values',
              dpi=150)
    
    save_time = time.time()
    mem_after = get_memory_usage()
    
    # Calculate times
    total_time = save_time - start_time
    setup_duration = setup_time - start_time
    render_duration = render_time - setup_time
    save_duration = save_time - render_time
    
    print(f"FastScatter Results:")
    print(f"  Setup time:    {setup_duration:.3f}s")
    print(f"  Render time:   {render_duration:.3f}s")
    print(f"  Save time:     {save_duration:.3f}s")
    print(f"  Total time:    {total_time:.3f}s")
    print(f"  Memory usage:  {mem_after - mem_before:.1f} MB")
    print(f"  Points/second: {len(x)/render_duration:,.0f}")
    
    return {
        'total_time': total_time,
        'render_time': render_duration,
        'setup_time': setup_duration,
        'save_time': save_duration,
        'memory_usage': mem_after - mem_before,
        'points_per_second': len(x)/render_duration
    }

def benchmark_matplotlib(x, y, width=2048, height=2048):
    """Benchmark matplotlib performance."""
    print(f"\n{'='*60}")
    print("MATPLOTLIB BENCHMARK")
    print(f"{'='*60}")
    
    mem_before = get_memory_usage()
    start_time = time.time()
    
    # Create figure
    fig_width = width / 150  # 150 DPI
    fig_height = height / 150
    fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=150)
    
    setup_time = time.time()
    
    # Render points
    ax.scatter(x, y, alpha=0.125, s=0.1, c='#4080FF', rasterized=True)
    ax.set_xlabel('X Values')
    ax.set_ylabel('Y Values')
    ax.set_title(f'Matplotlib: {len(x):,} Points')
    
    render_time = time.time()
    
    # Save plot
    plt.tight_layout()
    plt.savefig('benchmark_matplotlib_10m.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    save_time = time.time()
    mem_after = get_memory_usage()
    
    # Calculate times
    total_time = save_time - start_time
    setup_duration = setup_time - start_time
    render_duration = render_time - setup_time
    save_duration = save_time - render_time
    
    print(f"Matplotlib Results:")
    print(f"  Setup time:    {setup_duration:.3f}s")
    print(f"  Render time:   {render_duration:.3f}s")
    print(f"  Save time:     {save_duration:.3f}s")
    print(f"  Total time:    {total_time:.3f}s")
    print(f"  Memory usage:  {mem_after - mem_before:.1f} MB")
    print(f"  Points/second: {len(x)/render_duration:,.0f}")
    
    return {
        'total_time': total_time,
        'render_time': render_duration,
        'setup_time': setup_duration,
        'save_time': save_duration,
        'memory_usage': mem_after - mem_before,
        'points_per_second': len(x)/render_duration
    }

def run_progressive_benchmark():
    """Run benchmarks with increasing point counts."""
    print(f"\n{'='*60}")
    print("PROGRESSIVE BENCHMARK")
    print(f"{'='*60}")
    
    # Get data characteristics
    x_stats, y_stats, correlation = analyze_example_data()
    
    point_counts = [100_000, 500_000, 1_000_000, 2_500_000, 5_000_000, 10_000_000]
    results = []
    
    for n_points in point_counts:
        print(f"\n--- Benchmarking {n_points:,} points ---")
        
        # Generate data
        x, y = generate_synthetic_data(n_points, x_stats, y_stats, correlation)
        
        # Benchmark FastScatter
        gc.collect()  # Clean up memory
        fast_results = benchmark_fastscatter(x, y, width=1024, height=1024)
        
        # Benchmark matplotlib (skip for very large datasets to avoid crashes)
        if n_points <= 2_500_000:
            gc.collect()  # Clean up memory
            mpl_results = benchmark_matplotlib(x, y, width=1024, height=1024)
            speedup = mpl_results['render_time'] / fast_results['render_time']
        else:
            print("\nSkipping matplotlib for large dataset (would be too slow/memory intensive)")
            mpl_results = None
            speedup = None
        
        results.append({
            'n_points': n_points,
            'fastscatter': fast_results,
            'matplotlib': mpl_results,
            'speedup': speedup
        })
        
        # Print comparison
        if speedup:
            print(f"\nComparison for {n_points:,} points:")
            print(f"  FastScatter render: {fast_results['render_time']:.3f}s")
            print(f"  Matplotlib render:  {mpl_results['render_time']:.3f}s")
            print(f"  Speedup: {speedup:.1f}x faster")
        
        # Clean up
        del x, y
        gc.collect()
    
    return results

def print_final_summary(results):
    """Print a final summary of all benchmark results."""
    print(f"\n{'='*80}")
    print("FINAL BENCHMARK SUMMARY")
    print(f"{'='*80}")
    
    print(f"{'Points':<12} {'FastScatter':<12} {'Matplotlib':<12} {'Speedup':<10} {'FS Pts/sec':<12}")
    print("-" * 70)
    
    for result in results:
        n_points = result['n_points']
        fs_time = result['fastscatter']['render_time']
        fs_pps = result['fastscatter']['points_per_second']
        
        if result['matplotlib']:
            mpl_time = result['matplotlib']['render_time']
            speedup = result['speedup']
            print(f"{n_points:<12,} {fs_time:<12.3f} {mpl_time:<12.3f} {speedup:<10.1f} {fs_pps:<12,.0f}")
        else:
            print(f"{n_points:<12,} {fs_time:<12.3f} {'N/A':<12} {'N/A':<10} {fs_pps:<12,.0f}")

def main():
    """Main benchmark function."""
    print("FastScatter 10M Point Benchmark")
    print("=" * 40)
    
    # Check system info
    print(f"System Info:")
    print(f"  CPU cores: {psutil.cpu_count()}")
    print(f"  Memory: {psutil.virtual_memory().total / (1024**3):.1f} GB")
    print(f"  Available memory: {psutil.virtual_memory().available / (1024**3):.1f} GB")
    
    # Run progressive benchmark
    results = run_progressive_benchmark()
    
    # Print final summary
    print_final_summary(results)
    
    # Create a final high-quality 10M point plot
    print(f"\n{'='*60}")
    print("CREATING FINAL HIGH-QUALITY 10M POINT VISUALIZATION")
    print(f"{'='*60}")
    
    x_stats, y_stats, correlation = analyze_example_data()
    x, y = generate_synthetic_data(10_000_000, x_stats, y_stats, correlation)
    
    # Create multiple visualization styles
    styles = [
        {'name': 'Dense', 'alpha': 16, 'blur': 0.0, 'color': '#FF4444'},
        {'name': 'Smooth', 'alpha': 32, 'blur': 1.0, 'color': '#4444FF'},
        {'name': 'Artistic', 'alpha': 24, 'blur': 1.5, 'color': '#44FF44'}
    ]
    
    for style in styles:
        print(f"Creating {style['name']} style visualization...")
        start_time = time.time()
        
        plot = FastScatterPlot(width=2048, height=2048, dpi=200)
        plot.scatter(x, y, color=style['color'], alpha=style['alpha'], blur_sigma=style['blur'])
        plot.save(f'10m_points_{style["name"].lower()}.png',
                  title=f'10 Million Points - {style["name"]} Style',
                  xlabel='X Values',
                  ylabel='Y Values',
                  dpi=200)
        
        elapsed = time.time() - start_time
        print(f"  Completed in {elapsed:.2f}s")
    
    print(f"\nBenchmark completed! Generated files:")
    print(f"  - benchmark_fastscatter_10m.png")
    print(f"  - benchmark_matplotlib_10m.png (if created)")
    print(f"  - 10m_points_dense.png")
    print(f"  - 10m_points_smooth.png")
    print(f"  - 10m_points_artistic.png")

if __name__ == "__main__":
    main() 