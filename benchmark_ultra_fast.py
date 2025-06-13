#!/usr/bin/env python3
"""
Ultra-fast benchmark for FastScatter with RGBWT optimization.
Target: Sub-0.1 second rendering for 10 million points.
"""

import time
import numpy as np
import pandas as pd
from fastscatter import FastScatterPlot
from fastscatter.core import scatter_points_rgbwt, rgbwt_to_rgba, scatter_points_fast
import gc
import psutil
import os

def analyze_example_data():
    """Analyze the example data to create realistic synthetic data."""
    try:
        df = pd.read_csv('example_data/flowdata.test.csv')
        x_real = df.iloc[:, 0].values
        y_real = df.iloc[:, 1].values
        
        x_stats = {
            'mean': np.mean(x_real),
            'std': np.std(x_real),
            'min': np.min(x_real),
            'max': np.max(x_real),
        }
        
        y_stats = {
            'mean': np.mean(y_real),
            'std': np.std(y_real),
            'min': np.min(y_real),
            'max': np.max(y_real),
        }
        
        correlation = np.corrcoef(x_real, y_real)[0, 1]
        return x_stats, y_stats, correlation
        
    except FileNotFoundError:
        # Default parameters
        x_stats = {'mean': 1.6, 'std': 0.54, 'min': -0.86, 'max': 4.33}
        y_stats = {'mean': 2.5, 'std': 1.02, 'min': -0.78, 'max': 4.34}
        correlation = -0.52
        return x_stats, y_stats, correlation

def generate_synthetic_data(n_points, x_stats, y_stats, correlation):
    """Generate synthetic data with similar characteristics to the real data."""
    print(f"Generating {n_points:,} synthetic data points...")
    
    # Generate correlated normal data
    mean = [x_stats['mean'], y_stats['mean']]
    cov = [[x_stats['std']**2, correlation * x_stats['std'] * y_stats['std']],
           [correlation * x_stats['std'] * y_stats['std'], y_stats['std']**2]]
    
    data = np.random.multivariate_normal(mean, cov, n_points)
    x, y = data[:, 0], data[:, 1]
    
    # Clip to reasonable bounds
    x = np.clip(x, x_stats['min'] - 1, x_stats['max'] + 1)
    y = np.clip(y, y_stats['min'] - 1, y_stats['max'] + 1)
    
    return x, y

def benchmark_rgbwt_core(x, y, width=1024, height=1024):
    """Benchmark the core RGBWT functions directly."""
    print(f"\n{'='*60}")
    print("RGBWT CORE BENCHMARK")
    print(f"{'='*60}")
    
    # Prepare data
    xy = np.column_stack([x, y])
    rgba = np.array([64, 128, 255, 32], dtype=np.uint8)  # Blue with low alpha
    x_min, x_max = np.min(x), np.max(x)
    y_min, y_max = np.min(y), np.max(y)
    
    # Benchmark RGBWT rendering
    start_time = time.time()
    rgbwt = scatter_points_rgbwt(xy, rgba, x_min, x_max, y_min, y_max, width, height)
    rgbwt_time = time.time() - start_time
    
    # Benchmark RGBWT to RGBA conversion
    start_time = time.time()
    rgba_output = rgbwt_to_rgba(rgbwt)
    convert_time = time.time() - start_time
    
    total_time = rgbwt_time + convert_time
    
    print(f"RGBWT Core Results:")
    print(f"  RGBWT render:  {rgbwt_time:.6f}s")
    print(f"  RGBA convert:  {convert_time:.6f}s")
    print(f"  Total time:    {total_time:.6f}s")
    print(f"  Points/second: {len(x)/total_time:,.0f}")
    
    return {
        'rgbwt_time': rgbwt_time,
        'convert_time': convert_time,
        'total_time': total_time,
        'points_per_second': len(x)/total_time
    }

def benchmark_fastscatter_class(x, y, width=1024, height=1024):
    """Benchmark the FastScatterPlot class."""
    print(f"\n{'='*60}")
    print("FASTSCATTER CLASS BENCHMARK")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    # Create plot
    plot = FastScatterPlot(width=width, height=height)
    setup_time = time.time()
    
    # Render points
    plot.scatter(x, y, color='#4080FF', alpha=32)
    render_time = time.time()
    
    # Get bitmap
    bitmap = plot.get_bitmap()
    bitmap_time = time.time()
    
    total_time = bitmap_time - start_time
    setup_duration = setup_time - start_time
    render_duration = render_time - setup_time
    bitmap_duration = bitmap_time - render_time
    
    print(f"FastScatter Class Results:")
    print(f"  Setup time:    {setup_duration:.6f}s")
    print(f"  Render time:   {render_duration:.6f}s")
    print(f"  Bitmap time:   {bitmap_duration:.6f}s")
    print(f"  Total time:    {total_time:.6f}s")
    print(f"  Points/second: {len(x)/render_duration:,.0f}")
    
    return {
        'setup_time': setup_duration,
        'render_time': render_duration,
        'bitmap_time': bitmap_duration,
        'total_time': total_time,
        'points_per_second': len(x)/render_duration
    }

def benchmark_fast_function(x, y, width=1024, height=1024):
    """Benchmark the scatter_points_fast function."""
    print(f"\n{'='*60}")
    print("SCATTER_POINTS_FAST BENCHMARK")
    print(f"{'='*60}")
    
    # Prepare data
    xy = np.column_stack([x, y])
    rgba = np.array([64, 128, 255, 32], dtype=np.uint8)
    x_min, x_max = np.min(x), np.max(x)
    y_min, y_max = np.min(y), np.max(y)
    
    start_time = time.time()
    bitmap = scatter_points_fast(xy, rgba, x_min, x_max, y_min, y_max, width, height)
    total_time = time.time() - start_time
    
    print(f"scatter_points_fast Results:")
    print(f"  Total time:    {total_time:.6f}s")
    print(f"  Points/second: {len(x)/total_time:,.0f}")
    
    return {
        'total_time': total_time,
        'points_per_second': len(x)/total_time
    }

def run_ultra_fast_benchmark():
    """Run ultra-fast benchmarks with focus on 10M points."""
    print("FastScatter Ultra-Fast RGBWT Benchmark")
    print("=" * 50)
    print("Target: Sub-0.1 second rendering for 10M points")
    print()
    
    # System info
    print(f"System Info:")
    print(f"  CPU cores: {psutil.cpu_count()}")
    print(f"  Memory: {psutil.virtual_memory().total / (1024**3):.1f} GB")
    
    # Get data characteristics
    x_stats, y_stats, correlation = analyze_example_data()
    print(f"\nData characteristics:")
    print(f"  Correlation: {correlation:.3f}")
    
    # Test different point counts focusing on large datasets
    point_counts = [1_000_000, 5_000_000, 10_000_000, 20_000_000]
    results = []
    
    for n_points in point_counts:
        print(f"\n{'='*80}")
        print(f"BENCHMARKING {n_points:,} POINTS")
        print(f"{'='*80}")
        
        # Generate data
        x, y = generate_synthetic_data(n_points, x_stats, y_stats, correlation)
        
        # Test different approaches
        gc.collect()
        core_results = benchmark_rgbwt_core(x, y, width=1024, height=1024)
        
        gc.collect()
        class_results = benchmark_fastscatter_class(x, y, width=1024, height=1024)
        
        gc.collect()
        fast_results = benchmark_fast_function(x, y, width=1024, height=1024)
        
        results.append({
            'n_points': n_points,
            'core': core_results,
            'class': class_results,
            'fast': fast_results
        })
        
        # Check if we achieved sub-0.1s for 10M points
        if n_points == 10_000_000:
            best_time = min(core_results['total_time'], 
                           class_results['render_time'], 
                           fast_results['total_time'])
            if best_time < 0.1:
                print(f"\n🎉 SUCCESS! Achieved {best_time:.6f}s for 10M points (< 0.1s target)")
            else:
                print(f"\n⚠️  Target missed: {best_time:.6f}s for 10M points (target: < 0.1s)")
        
        # Clean up
        del x, y
        gc.collect()
    
    return results

def print_ultra_fast_summary(results):
    """Print summary of ultra-fast benchmark results."""
    print(f"\n{'='*100}")
    print("ULTRA-FAST BENCHMARK SUMMARY")
    print(f"{'='*100}")
    
    print(f"{'Points':<12} {'RGBWT Core':<12} {'Class Render':<12} {'Fast Func':<12} {'Best Pts/sec':<15}")
    print("-" * 95)
    
    for result in results:
        n_points = result['n_points']
        core_time = result['core']['total_time']
        class_time = result['class']['render_time']
        fast_time = result['fast']['total_time']
        
        best_time = min(core_time, class_time, fast_time)
        best_pps = n_points / best_time
        
        print(f"{n_points:<12,} {core_time:<12.6f} {class_time:<12.6f} {fast_time:<12.6f} {best_pps:<15,.0f}")
    
    # Highlight 10M point result
    for result in results:
        if result['n_points'] == 10_000_000:
            best_time = min(result['core']['total_time'], 
                           result['class']['render_time'], 
                           result['fast']['total_time'])
            print(f"\n🎯 10M Point Result: {best_time:.6f}s ({best_time*1000:.2f}ms)")
            if best_time < 0.1:
                print("✅ TARGET ACHIEVED: Sub-0.1 second rendering!")
            else:
                print("❌ Target missed - need further optimization")

def create_10m_visualization():
    """Create a final 10M point visualization."""
    print(f"\n{'='*60}")
    print("CREATING 10M POINT VISUALIZATION")
    print(f"{'='*60}")
    
    x_stats, y_stats, correlation = analyze_example_data()
    x, y = generate_synthetic_data(10_000_000, x_stats, y_stats, correlation)
    
    start_time = time.time()
    plot = FastScatterPlot(width=2048, height=2048, dpi=200)
    plot.scatter(x, y, color='#FF4444', alpha=16)
    plot.save('ultra_fast_10m.png',
              title='Ultra-Fast: 10 Million Points',
              xlabel='X Values',
              ylabel='Y Values',
              dpi=200)
    
    elapsed = time.time() - start_time
    print(f"10M point visualization completed in {elapsed:.3f}s")

def main():
    """Main benchmark function."""
    results = run_ultra_fast_benchmark()
    print_ultra_fast_summary(results)
    create_10m_visualization()
    
    print(f"\nBenchmark completed!")
    print(f"Generated: ultra_fast_10m.png")

if __name__ == "__main__":
    main() 