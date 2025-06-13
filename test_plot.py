import numpy as np
from fastscatter import FastScatterPlot
import matplotlib.pyplot as plt

# Load data
xy = np.genfromtxt('example_data/flowdata.test.csv', delimiter=',', skip_header=1)

# Create plot with appropriate dimensions
plot = FastScatterPlot(width=800, height=600)  # Larger dimensions

# Plot with corrected alpha value (between 0 and 1)
plot.scatter(xy[:,0], xy[:,1], color='blue', alpha=0.5)  # alpha between 0 and 1

# Add title and labels
plot.set_title('Flow Cytometry Data')
plot.set_xlabel('X')
plot.set_ylabel('Y')

# Get the matplotlib figure and show it
plt.figure(plot.fig)
plt.show()

# Save the plot
plot.save('flow_data_plot.png') 