#!/usr/bin/env python3
"""
Test script to demonstrate custom tick positions and labels functionality.
"""

import numpy as np
from fastscatter import FastScatterPlot
from fastscatter.core import scatter

def test_custom_ticks():
    """Test custom tick positions and labels."""
    print("Testing FastScatter custom tick functionality...")
    
    # Generate test data
    np.random.seed(42)
    x = np.random.randn(1000) * 2  # Range roughly -4 to 4
    y = np.random.randn(1000) * 2
    
    # Test 1: Custom tick positions only
    print("Test 1: Custom tick positions")
    plot1 = FastScatterPlot(width=800, height=600)
    plot1.scatter(x, y, color='blue')
    plot1.set_title('Test 1: Custom Tick Positions')
    plot1.set_xlabel('X Values')
    plot1.set_ylabel('Y Values')
    
    # Set custom tick positions
    plot1.set_xticks([-3, -1, 0, 1, 3])
    plot1.set_yticks([-2, 0, 2])
    
    plot1.save('test1_custom_positions.png')
    print("✓ Test 1 completed - saved as test1_custom_positions.png")
    
    # Test 2: Custom tick positions with custom labels
    print("Test 2: Custom tick positions with custom labels")
    plot2 = FastScatterPlot(width=800, height=600)
    plot2.scatter(x, y, color='green')
    plot2.set_title('Test 2: Custom Tick Positions and Labels')
    plot2.set_xlabel('X Values')
    plot2.set_ylabel('Y Values')
    
    # Set custom tick positions with labels
    plot2.set_xticks([-3, -1, 0, 1, 3], labels=['Low', 'Below', 'Zero', 'Above', 'High'])
    plot2.set_yticks([-2, 0, 2], labels=['Bottom', 'Middle', 'Top'])
    
    plot2.save('test2_custom_positions_labels.png')
    print("✓ Test 2 completed - saved as test2_custom_positions_labels.png")
    
    # Test 3: Using convenience function with custom ticks
    print("Test 3: Using convenience function with custom ticks")
    plot3 = scatter(
        x, y, 
        color='red',
        width=800, 
        height=600,
        title='Test 3: Convenience Function with Custom Ticks',
        xlabel='X Values',
        ylabel='Y Values',
        xticks=[-2, 0, 2],
        xticklabels=['Negative', 'Zero', 'Positive'],
        yticks=[-1, 0, 1],
        yticklabels=['Down', 'Center', 'Up']
    )
    
    plot3.save('test3_convenience_custom_ticks.png')
    print("✓ Test 3 completed - saved as test3_convenience_custom_ticks.png")
    
    # Test 4: Get current tick positions and labels
    print("Test 4: Get current tick positions and labels")
    plot4 = FastScatterPlot(width=800, height=600)
    plot4.scatter(x, y, color='purple')
    plot4.set_title('Test 4: Get Tick Information')
    plot4.set_xlabel('X Values')
    plot4.set_ylabel('Y Values')
    
    # Set custom ticks
    plot4.set_xticks([-2, 0, 2], labels=['A', 'B', 'C'])
    plot4.set_yticks([-1, 0, 1], labels=['X', 'Y', 'Z'])
    
    # Get tick information
    x_ticks = plot4.get_xticks()
    y_ticks = plot4.get_yticks()
    x_labels = [label.get_text() for label in plot4.get_xticklabels()]
    y_labels = [label.get_text() for label in plot4.get_yticklabels()]
    
    print(f"X-axis tick positions: {x_ticks}")
    print(f"Y-axis tick positions: {y_ticks}")
    print(f"X-axis tick labels: {x_labels}")
    print(f"Y-axis tick labels: {y_labels}")
    
    plot4.save('test4_get_ticks.png')
    print("✓ Test 4 completed - saved as test4_get_ticks.png")
    
    # Test 5: Chaining methods
    print("Test 5: Method chaining")
    plot5 = (FastScatterPlot(width=800, height=600)
             .scatter(x, y, color='orange')
             .set_title('Test 5: Method Chaining')
             .set_xlabel('X Values')
             .set_ylabel('Y Values')
             .set_xticks([-3, 0, 3], labels=['Start', 'Middle', 'End'])
             .set_yticks([-2, 0, 2], labels=['Bottom', 'Center', 'Top'])
             .set_tick_label_size(12)
             .grid(True))
    
    plot5.save('test5_method_chaining.png')
    print("✓ Test 5 completed - saved as test5_method_chaining.png")
    
    print("\nAll tests completed!")
    print("Check the generated PNG files to verify custom tick functionality.")
    print("You should see custom tick positions and labels as specified in each test.")

if __name__ == "__main__":
    test_custom_ticks() 