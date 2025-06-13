#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <Python.h>
#include <numpy/arrayobject.h>
#include <math.h>
#include <string.h>

// Alpha blending function
static inline void alpha_blend_rgba(unsigned char *dest, unsigned char r, unsigned char g, unsigned char b, unsigned char a) {
    if (a == 0) return;
    
    double alpha = a / 255.0;
    double existing_alpha = dest[3] / 255.0;
    double result_alpha = existing_alpha + alpha * (1.0 - existing_alpha);
    
    if (result_alpha > 0) {
        dest[0] = (unsigned char)((dest[0] * existing_alpha + r * alpha * (1.0 - existing_alpha)) / result_alpha);
        dest[1] = (unsigned char)((dest[1] * existing_alpha + g * alpha * (1.0 - existing_alpha)) / result_alpha);
        dest[2] = (unsigned char)((dest[2] * existing_alpha + b * alpha * (1.0 - existing_alpha)) / result_alpha);
        dest[3] = (unsigned char)(result_alpha * 255.0);
    }
}

// Fast scatter plotting function
static PyObject* scatter_points_rgba_c(PyObject* self, PyObject* args) {
    PyArrayObject *xy_array, *rgba_array, *output_array;
    double x_min, x_max, y_min, y_max;
    int width, height;
    
    if (!PyArg_ParseTuple(args, "O!O!O!ddddii", 
                         &PyArray_Type, &xy_array,
                         &PyArray_Type, &rgba_array,
                         &PyArray_Type, &output_array,
                         &x_min, &x_max, &y_min, &y_max,
                         &width, &height)) {
        return NULL;
    }
    
    // Get data pointers
    double *xy = (double*)PyArray_DATA(xy_array);
    unsigned char *rgba = (unsigned char*)PyArray_DATA(rgba_array);
    unsigned char *output = (unsigned char*)PyArray_DATA(output_array);
    
    // Get dimensions
    npy_intp n_points = PyArray_DIM(xy_array, 0);
    npy_intp rgba_cols = PyArray_DIM(rgba_array, 1);
    
    // Calculate scaling factors
    double x_scale = (width - 1) / (x_max - x_min);
    double y_scale = (height - 1) / (y_max - y_min);
    
    // Initialize output to transparent
    memset(output, 0, width * height * 4);
    
    // Process each point
    for (npy_intp i = 0; i < n_points; i++) {
        // Get point coordinates
        double x = xy[i * 2];
        double y = xy[i * 2 + 1];
        
        // Convert to pixel coordinates
        int px = (int)((x - x_min) * x_scale);
        int py = (int)((y - y_min) * y_scale);
        
        // Skip if outside bounds
        if (px < 0 || px >= width || py < 0 || py >= height) continue;
        
        // Get color for this point
        unsigned char r, g, b, a;
        if (rgba_cols == 4) {
            // Single color for all points
            r = rgba[0];
            g = rgba[1];
            b = rgba[2];
            a = rgba[3];
        } else {
            // Individual color for each point
            r = rgba[i * 4 + 0];
            g = rgba[i * 4 + 1];
            b = rgba[i * 4 + 2];
            a = rgba[i * 4 + 3];
        }
        
        // Calculate pixel offset (no Y-flip since matplotlib will handle orientation)
        int offset = (py * width + px) * 4;
        
        // Alpha blend with existing pixel
        alpha_blend_rgba(&output[offset], r, g, b, a);
    }
    
    Py_RETURN_NONE;
}

// Gaussian kernel application
static PyObject* apply_gaussian_kernel_c(PyObject* self, PyObject* args) {
    PyArrayObject *input_array, *output_array;
    double sigma;
    int radius;
    
    if (!PyArg_ParseTuple(args, "O!O!di", 
                         &PyArray_Type, &input_array,
                         &PyArray_Type, &output_array,
                         &sigma, &radius)) {
        return NULL;
    }
    
    // Get data pointers
    unsigned char *input = (unsigned char*)PyArray_DATA(input_array);
    unsigned char *output = (unsigned char*)PyArray_DATA(output_array);
    
    // Get dimensions
    int height = PyArray_DIM(input_array, 0);
    int width = PyArray_DIM(input_array, 1);
    
    // Create Gaussian kernel
    int kernel_size = 2 * radius + 1;
    double *kernel = malloc(kernel_size * kernel_size * sizeof(double));
    double kernel_sum = 0.0;
    
    for (int ky = -radius; ky <= radius; ky++) {
        for (int kx = -radius; kx <= radius; kx++) {
            double dist_sq = kx * kx + ky * ky;
            double value = exp(-dist_sq / (2.0 * sigma * sigma));
            kernel[(ky + radius) * kernel_size + (kx + radius)] = value;
            kernel_sum += value;
        }
    }
    
    // Normalize kernel
    for (int i = 0; i < kernel_size * kernel_size; i++) {
        kernel[i] /= kernel_sum;
    }
    
    // Apply kernel
    for (int y = 0; y < height; y++) {
        for (int x = 0; x < width; x++) {
            double r_sum = 0, g_sum = 0, b_sum = 0, a_sum = 0;
            
            for (int ky = -radius; ky <= radius; ky++) {
                for (int kx = -radius; kx <= radius; kx++) {
                    int src_y = y + ky;
                    int src_x = x + kx;
                    
                    // Handle boundaries by clamping
                    if (src_y < 0) src_y = 0;
                    if (src_y >= height) src_y = height - 1;
                    if (src_x < 0) src_x = 0;
                    if (src_x >= width) src_x = width - 1;
                    
                    int src_offset = (src_y * width + src_x) * 4;
                    double weight = kernel[(ky + radius) * kernel_size + (kx + radius)];
                    
                    r_sum += input[src_offset + 0] * weight;
                    g_sum += input[src_offset + 1] * weight;
                    b_sum += input[src_offset + 2] * weight;
                    a_sum += input[src_offset + 3] * weight;
                }
            }
            
            int dst_offset = (y * width + x) * 4;
            output[dst_offset + 0] = (unsigned char)(r_sum + 0.5);
            output[dst_offset + 1] = (unsigned char)(g_sum + 0.5);
            output[dst_offset + 2] = (unsigned char)(b_sum + 0.5);
            output[dst_offset + 3] = (unsigned char)(a_sum + 0.5);
        }
    }
    
    free(kernel);
    Py_RETURN_NONE;
}

// Method definitions
static PyMethodDef scatter_methods[] = {
    {"scatter_points_rgba_c", scatter_points_rgba_c, METH_VARARGS, "Fast scatter plotting"},
    {"apply_gaussian_kernel_c", apply_gaussian_kernel_c, METH_VARARGS, "Apply Gaussian kernel"},
    {NULL, NULL, 0, NULL}
};

// Module definition
static struct PyModuleDef scatter_module = {
    PyModuleDef_HEAD_INIT,
    "_scatter_core",
    "High-performance scatter plotting core functions",
    -1,
    scatter_methods
};

// Module initialization
PyMODINIT_FUNC PyInit__scatter_core(void) {
    import_array();
    return PyModule_Create(&scatter_module);
} 