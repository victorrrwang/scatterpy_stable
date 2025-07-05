#!/usr/bin/env python3
"""
Test script to demonstrate data clipping functionality.
"""

import numpy as np
from fastscatter import FastScatterPlot
from fastscatter.core import scatter

def test_data_clipping():
    """Test data clipping to minimum bounds."""
    print("Testing FastScatter data clipping functionality...")
    
    # Generate test data with some negative values
    np.random.seed(42)
    x = np.random.randn(1000) * 2  # Range roughly -4 to 4
    y = np.random.randn(1000) * 2
    
    print(f"Original data range: X=[{np.min(x):.2f}, {np.max(x):.2f}], Y=[{np.min(y):.2f}, {np.max(y):.2f}]")
    
    # Test 1: No clipping (original behavior)
    print("Test 1: No clipping")
    plot1 = FastScatterPlot(width=800, height=600)
    plot1.scatter(x, y, color='blue')
    plot1.set_title('Test 1: No Clipping (Original Data)')
    plot1.set_xlabel('X Values')
    plot1.set_ylabel('Y Values')
    
    plot1.save('test1_no_clipping.png')
    print("✓ Test 1 completed - saved as test1_no_clipping.png")
    
    # Test 2: Clip X values to minimum of 0
    print("Test 2: Clip X values to minimum of 0")
    plot2 = FastScatterPlot(width=800, height=600)
    plot2.scatter(x, y, color='green', x_min=0)  # This will clip x values to 0
    plot2.set_title('Test 2: X Clipped to Minimum 0')
    plot2.set_xlabel('X Values (clipped)')
    plot2.set_ylabel('Y Values')
    
    # Check the clipped data
    clipped_x = np.maximum(x, 0)
    print(f"After X clipping: X=[{np.min(clipped_x):.2f}, {np.max(clipped_x):.2f}], Y=[{np.min(y):.2f}, {np.max(y):.2f}]")
    
    plot2.save('test2_x_clipping.png')
    print("✓ Test 2 completed - saved as test2_x_clipping.png")
    
    # Test 3: Clip Y values to minimum of -1
    print("Test 3: Clip Y values to minimum of -1")
    plot3 = FastScatterPlot(width=800, height=600)
    plot3.scatter(x, y, color='red', y_min=-1)  # This will clip y values to -1
    plot3.set_title('Test 3: Y Clipped to Minimum -1')
    plot3.set_xlabel('X Values')
    plot3.set_ylabel('Y Values (clipped)')
    
    # Check the clipped data
    clipped_y = np.maximum(y, -1)
    print(f"After Y clipping: X=[{np.min(x):.2f}, {np.max(x):.2f}], Y=[{np.min(clipped_y):.2f}, {np.max(clipped_y):.2f}]")
    
    plot3.save('test3_y_clipping.png')
    print("✓ Test 3 completed - saved as test3_y_clipping.png")
    
    # Test 4: Clip both X and Y values
    print("Test 4: Clip both X and Y values")
    plot4 = FastScatterPlot(width=800, height=600)
    plot4.scatter(x, y, color='purple', x_min=0, y_min=-1)  # Clip both axes
    plot4.set_title('Test 4: Both X and Y Clipped')
    plot4.set_xlabel('X Values (clipped to 0)')
    plot4.set_ylabel('Y Values (clipped to -1)')
    
    # Check the clipped data
    clipped_x_both = np.maximum(x, 0)
    clipped_y_both = np.maximum(y, -1)
    print(f"After both clipping: X=[{np.min(clipped_x_both):.2f}, {np.max(clipped_x_both):.2f}], Y=[{np.min(clipped_y_both):.2f}, {np.max(clipped_y_both):.2f}]")
    
    plot4.save('test4_both_clipping.png')
    print("✓ Test 4 completed - saved as test4_both_clipping.png")
    
    # Test 5: Using convenience function with clipping
    print("Test 5: Using convenience function with clipping")
    plot5 = scatter(
        x, y, 
        color='orange',
        width=800, 
        height=600,
        title='Test 5: Convenience Function with Clipping',
        xlabel='X Values (clipped to 0.5)',
        ylabel='Y Values (clipped to -0.5)',
        x_min=0.5,  # This will be passed to scatter method
        y_min=-0.5  # This will be passed to scatter method
    )
    
    # Check the clipped data
    clipped_x_conv = np.maximum(x, 0.5)
    clipped_y_conv = np.maximum(y, -0.5)
    print(f"After convenience clipping: X=[{np.min(clipped_x_conv):.2f}, {np.max(clipped_x_conv):.2f}], Y=[{np.min(clipped_y_conv):.2f}, {np.max(clipped_y_conv):.2f}]")
    
    plot5.save('test5_convenience_clipping.png')
    print("✓ Test 5 completed - saved as test5_convenience_clipping.png")
    
    # Test 6: Multi-population clipping
    print("Test 6: Multi-population clipping")
    # Create labels for multiple populations
    labels = np.random.randint(0, 3, len(x))
    
    plot6 = FastScatterPlot(width=800, height=600)
    plot6.scatter_multi(x, y, labels, x_min=0, y_min=-1)
    plot6.set_title('Test 6: Multi-Population with Clipping')
    plot6.set_xlabel('X Values (clipped to 0)')
    plot6.set_ylabel('Y Values (clipped to -1)')
    
    plot6.save('test6_multi_clipping.png')
    print("✓ Test 6 completed - saved as test6_multi_clipping.png")
    
    print("\nAll tests completed!")
    print("Check the generated PNG files to verify data clipping functionality.")
    print("You should see that points below the minimum bounds are clipped to those bounds.")

if __name__ == "__main__":
    test_data_clipping() 