import numpy as np
from fastscatter import FastScatterPlot
import matplotlib.pyplot as plt
from IPython.display import display

# Load and verify data
xy = np.genfromtxt('example_data/flowdata.test.csv', delimiter=',', skip_header=1)
print("Data shape:", xy.shape)
print("X range:", np.min(xy[:,0]), "to", np.max(xy[:,0]))
print("Y range:", np.min(xy[:,1]), "to", np.max(xy[:,1]))

# Create plot with larger dimensions
plot = FastScatterPlot(width=800, height=600, backend="hyper_fast")

# Plot the data
plot.scatter(xy[:,0], xy[:,1], color='blue', alpha=0.2)

# Try multiple display methods
print("\nTrying to display plot...")

# Method 1: Direct matplotlib display
plt.figure(plot.fig)
plt.show()

# Method 2: Save to file to verify plot is created
plot.save('test_plot.png')
print("Plot saved to test_plot.png")

# Method 3: Try to get the image data
img = plot.get_image()
if img is not None:
    print("Successfully got image data")
    # Save using PIL
    from PIL import Image
    Image.fromarray(img).save('test_plot_pil.png')
    print("Plot saved to test_plot_pil.png")
else:
    print("Could not get image data") 