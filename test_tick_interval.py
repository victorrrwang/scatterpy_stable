#!/usr/bin/env python3
"""
Test script to demonstrate setting tick interval to 0.5.
"""

import numpy as np
from fastscatter import FastScatterPlot
from fastscatter.core import scatter

def test_tick_interval():
    """Test setting tick interval to 0.5."""
    print("Testing FastScatter tick interval functionality...")
    
    # Generate test data
    np.random.seed(42)
    x = np.random.randn(1000) * 2  # Range roughly -4 to 4
    y = np.random.randn(1000) * 2
    
    # Test 1: Using FastScatterPlot class directly
    print("Test 1: Using FastScatterPlot class")
    plot1 = FastScatterPlot(width=800, height=600)
    plot1.scatter(x, y, color='blue')
    plot1.set_title('Test 1: Tick Interval = 0.5')
    plot1.set_xlabel('X Values')
    plot1.set_ylabel('Y Values')
    
    # Set tick interval to 0.5
    plot1.set_tick_interval(0.5, axis='both')
    plot1.set_tick_format('%.1f', axis='both')  # Format to 1 decimal place
    plot1.set_tick_label_size(10, axis='both', which='major')
    
    plot1.save('test1_tick_interval_0.5.png')
    print("✓ Test 1 completed - saved as test1_tick_interval_0.5.png")
    
    # Test 2: Different intervals for x and y axes
    print("Test 2: Different intervals for x and y axes")
    plot2 = FastScatterPlot(width=800, height=600)
    plot2.scatter(x, y, color='green')
    plot2.set_title('Test 2: X=0.5, Y=1.0 intervals')
    plot2.set_xlabel('X Values')
    plot2.set_ylabel('Y Values')
    
    # Different intervals
    plot2.set_tick_interval(0.5, axis='x')  # X-axis: 0.5 interval
    plot2.set_tick_interval(1.0, axis='y')  # Y-axis: 1.0 interval
    plot2.set_tick_format('%.1f', axis='both')
    plot2.set_tick_label_size(10, axis='both', which='major')
    
    plot2.save('test2_different_intervals.png')
    print("✓ Test 2 completed - saved as test2_different_intervals.png")
    
    # Test 3: Using convenience function
    print("Test 3: Using convenience function")
    plot3 = scatter(
        x, y, 
        color='red',
        width=800, 
        height=600,
        title='Test 3: Convenience Function with 0.5 Interval',
        xlabel='X Values',
        ylabel='Y Values',
        tick_interval=0.5,
        tick_format='%.1f',
        tick_label_size=12
    )
    
    plot3.save('test3_convenience_interval.png')
    print("✓ Test 3 completed - saved as test3_convenience_interval.png")
    
    # Test 4: Show the exact tick positions
    print("Test 4: Verify tick positions")
    plot4 = FastScatterPlot(width=800, height=600)
    plot4.scatter(x, y, color='purple')
    plot4.set_title('Test 4: Tick Positions at 0.5 intervals')
    plot4.set_xlabel('X Values')
    plot4.set_ylabel('Y Values')
    
    # Set interval and get tick positions
    plot4.set_tick_interval(0.5, axis='both')
    plot4.set_tick_format('%.1f', axis='both')
    
    # Get tick positions to verify
    x_ticks = plot4.ax.get_xticks()
    y_ticks = plot4.ax.get_yticks()
    
    print(f"X-axis tick positions: {x_ticks}")
    print(f"Y-axis tick positions: {y_ticks}")
    
    plot4.save('test4_verify_positions.png')
    print("✓ Test 4 completed - saved as test4_verify_positions.png")
    
    print("\nAll tests completed!")
    print("Check the generated PNG files to verify tick intervals of 0.5.")
    print("You should see ticks at positions like: -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, etc.")

if __name__ == "__main__":
    test_tick_interval() 