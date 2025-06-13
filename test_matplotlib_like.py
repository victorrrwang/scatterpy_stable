import numpy as np
from fastscatter import FastScatterPlot, scatter
import matplotlib.pyplot as plt

# Load data
xy = np.genfromtxt('example_data/flowdata.test.csv', delimiter=',', skip_header=1)

# Method 1: Using FastScatterPlot class (matplotlib-like)
plot = FastScatterPlot(width=800, height=600, backend="hyper_fast")
plot.scatter(xy[:,0], xy[:,1], color='blue', alpha=0.2)
plot.set_title('Flow Cytometry Data')
plot.set_xlabel('X')
plot.set_ylabel('Y')
plot.grid(True, linestyle='--', alpha=0.3)
plot.show()  # This will display the plot using matplotlib

# Method 2: Using convenience function (even more matplotlib-like)
scatter(xy[:,0], xy[:,1], 
        color='red', 
        alpha=0.2,
        title='Flow Cytometry Data (Convenience Function)',
        xlabel='X',
        ylabel='Y',
        grid=True).show()

# Method 3: Direct matplotlib integration
plt.figure(figsize=(10, 8))
plot = FastScatterPlot(width=800, height=600, backend="hyper_fast")
plot.scatter(xy[:,0], xy[:,1], color='green', alpha=0.2)
plt.title('Flow Cytometry Data (Direct Matplotlib)')
plt.xlabel('X')
plt.ylabel('Y')
plt.grid(True, linestyle='--', alpha=0.3)
plt.show() 