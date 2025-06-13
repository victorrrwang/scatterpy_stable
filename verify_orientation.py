#!/usr/bin/env python3
"""
Verify that the plot orientation is correct by creating a simple test pattern.
"""

import numpy as np
from fastscatter import FastScatterPlot

def main():
    print("Verifying plot orientation...")
    
    # Create a simple test pattern - a diagonal line from bottom-left to top-right
    n_points = 1000
    x = np.linspace(0, 10, n_points)
    y = x  # Diagonal line y = x
    
    # Add some noise to make it more visible
    x += np.random.normal(0, 0.1, n_points)
    y += np.random.normal(0, 0.1, n_points)
    
    # Create the plot
    plot = FastScatterPlot(width=512, height=512)
    plot.set_xlim(0, 10)
    plot.set_ylim(0, 10)
    plot.scatter(x, y, color='#FF4444', alpha=128, blur_sigma=0.5)
    
    # Save the verification plot
    plot.save('orientation_test.png', 
              title='Orientation Test: Diagonal Line (y=x)',
              xlabel='X Values (0 to 10)', 
              ylabel='Y Values (0 to 10)')
    
    print("Saved orientation test as 'orientation_test.png'")
    print("The diagonal line should go from bottom-left to top-right")
    print("If it goes from top-left to bottom-right, the orientation is still wrong")
    
    # Create another test with clear quadrants
    print("\nCreating quadrant test...")
    
    # Create points in each quadrant with different colors
    n_per_quad = 500
    
    # Quadrant 1 (top-right): x > 0, y > 0 - Red
    x1 = np.random.uniform(5, 10, n_per_quad)
    y1 = np.random.uniform(5, 10, n_per_quad)
    
    # Quadrant 2 (top-left): x < 0, y > 0 - Green  
    x2 = np.random.uniform(0, 5, n_per_quad)
    y2 = np.random.uniform(5, 10, n_per_quad)
    
    # Quadrant 3 (bottom-left): x < 0, y < 0 - Blue
    x3 = np.random.uniform(0, 5, n_per_quad)
    y3 = np.random.uniform(0, 5, n_per_quad)
    
    # Quadrant 4 (bottom-right): x > 0, y < 0 - Yellow
    x4 = np.random.uniform(5, 10, n_per_quad)
    y4 = np.random.uniform(0, 5, n_per_quad)
    
    # Combine all points
    x_all = np.concatenate([x1, x2, x3, x4])
    y_all = np.concatenate([y1, y2, y3, y4])
    
    # Create color array
    colors = np.zeros((len(x_all), 4), dtype=np.uint8)
    colors[:n_per_quad] = [255, 0, 0, 128]      # Red - top-right
    colors[n_per_quad:2*n_per_quad] = [0, 255, 0, 128]  # Green - top-left
    colors[2*n_per_quad:3*n_per_quad] = [0, 0, 255, 128]  # Blue - bottom-left
    colors[3*n_per_quad:] = [255, 255, 0, 128]  # Yellow - bottom-right
    
    # Create quadrant plot
    quad_plot = FastScatterPlot(width=512, height=512)
    quad_plot.set_xlim(0, 10)
    quad_plot.set_ylim(0, 10)
    quad_plot.scatter(x_all, y_all, color=colors, blur_sigma=0.8)
    
    quad_plot.save('quadrant_test.png',
                   title='Quadrant Test: Red=TR, Green=TL, Blue=BL, Yellow=BR',
                   xlabel='X Values',
                   ylabel='Y Values')
    
    print("Saved quadrant test as 'quadrant_test.png'")
    print("Colors should be: Red=top-right, Green=top-left, Blue=bottom-left, Yellow=bottom-right")

if __name__ == "__main__":
    main() 