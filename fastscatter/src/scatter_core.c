#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <Python.h>
#include <numpy/arrayobject.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>

// Safe RGBWT scatter plotting function
static PyObject* scatter_points_rgbwt_c(PyObject* self, PyObject* args) {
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
    float *output = (float*)PyArray_DATA(output_array);
    
    // Get dimensions
    npy_intp n_points = PyArray_DIM(xy_array, 0);
    int rgba_ndim = PyArray_NDIM(rgba_array);
    int is_single_color = (rgba_ndim == 1);  // 1D array means single color for all points
    
    // Calculate scaling factors
    double x_scale = (width - 1) / (x_max - x_min);
    double y_scale = (height - 1) / (y_max - y_min);
    
    // Initialize RGBWT buffer: R=0, G=0, B=0, W=0, T=1 (fully transparent)
    for (int i = 0; i < width * height * 5; i += 5) {
        output[i + 0] = 0.0f;  // R
        output[i + 1] = 0.0f;  // G
        output[i + 2] = 0.0f;  // B
        output[i + 3] = 0.0f;  // W (weight)
        output[i + 4] = 1.0f;  // T (transparency, 1 = fully transparent)
    }
    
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
        float r, g, b, alpha;
        if (is_single_color) {
            // Single color for all points
            r = rgba[0] / 255.0f;
            g = rgba[1] / 255.0f;
            b = rgba[2] / 255.0f;
            alpha = rgba[3] / 255.0f;
        } else {
            // Individual color for each point
            r = rgba[i * 4 + 0] / 255.0f;
            g = rgba[i * 4 + 1] / 255.0f;
            b = rgba[i * 4 + 2] / 255.0f;
            alpha = rgba[i * 4 + 3] / 255.0f;
        }
        
        // Calculate pixel offset
        int offset = (py * width + px) * 5;
        
        // RGBWT blending: 
        // - Add premultiplied RGB values weighted by alpha to RGBW
        // - Multiply T by (1-alpha) for transparency
        output[offset + 0] += r * alpha;  // R (premultiplied)
        output[offset + 1] += g * alpha;  // G (premultiplied)
        output[offset + 2] += b * alpha;  // B (premultiplied)
        output[offset + 3] += alpha;      // W (weight/total alpha)
        output[offset + 4] *= (1.0f - alpha);  // T (transparency)
    }
    
    Py_RETURN_NONE;
}

// Convert RGBWT to RGBA
static PyObject* rgbwt_to_rgba_c(PyObject* self, PyObject* args) {
    PyArrayObject *rgbwt_array, *rgba_array;
    
    if (!PyArg_ParseTuple(args, "O!O!", 
                         &PyArray_Type, &rgbwt_array,
                         &PyArray_Type, &rgba_array)) {
        return NULL;
    }
    
    // Get data pointers
    float *rgbwt = (float*)PyArray_DATA(rgbwt_array);
    unsigned char *rgba = (unsigned char*)PyArray_DATA(rgba_array);
    
    // Get dimensions
    int height = PyArray_DIM(rgbwt_array, 0);
    int width = PyArray_DIM(rgbwt_array, 1);
    int total_pixels = width * height;
    
    // Convert each pixel
    for (int i = 0; i < total_pixels; i++) {
        int rgbwt_offset = i * 5;
        int rgba_offset = i * 4;
        
        float r = rgbwt[rgbwt_offset + 0];
        float g = rgbwt[rgbwt_offset + 1];
        float b = rgbwt[rgbwt_offset + 2];
        float w = rgbwt[rgbwt_offset + 3];
        float t = rgbwt[rgbwt_offset + 4];
        
        // Convert back to RGBA
        float alpha = 1.0f - t;
        
        if (w > 0.0f) {
            // Divide premultiplied RGB by weight to get actual RGB
            rgba[rgba_offset + 0] = (unsigned char)(fminf(255.0f, (r / w) * 255.0f));
            rgba[rgba_offset + 1] = (unsigned char)(fminf(255.0f, (g / w) * 255.0f));
            rgba[rgba_offset + 2] = (unsigned char)(fminf(255.0f, (b / w) * 255.0f));
        } else {
            // No weight means no color
            rgba[rgba_offset + 0] = 0;
            rgba[rgba_offset + 1] = 0;
            rgba[rgba_offset + 2] = 0;
        }
        
        rgba[rgba_offset + 3] = (unsigned char)(alpha * 255.0f);
    }
    
    Py_RETURN_NONE;
}

// Optimized scatter function that combines RGBWT rendering and RGBA conversion
static PyObject* scatter_points_ultra_fast_c(PyObject* self, PyObject* args) {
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
    unsigned char *rgba_input = (unsigned char*)PyArray_DATA(rgba_array);
    unsigned char *rgba_output = (unsigned char*)PyArray_DATA(output_array);
    
    // Get dimensions
    npy_intp n_points = PyArray_DIM(xy_array, 0);
    int rgba_ndim = PyArray_NDIM(rgba_array);
    int is_single_color = (rgba_ndim == 1);  // 1D array means single color for all points
    
    // Calculate constants
    double x_scale = (width - 1) / (x_max - x_min);
    double y_scale = (height - 1) / (y_max - y_min);
    int total_pixels = width * height;
    
    // Allocate temporary RGBWT buffer
    float *rgbwt_buffer = (float*)calloc(total_pixels * 5, sizeof(float));
    if (!rgbwt_buffer) {
        PyErr_SetString(PyExc_MemoryError, "Cannot allocate RGBWT buffer");
        return NULL;
    }
    
    // Initialize T=1 for all pixels (calloc already set R,G,B,W to 0)
    for (int i = 0; i < total_pixels; i++) {
        rgbwt_buffer[i * 5 + 4] = 1.0f;  // T channel
    }
    
    // Process each point
    for (npy_intp i = 0; i < n_points; i++) {
        double x = xy[i * 2];
        double y = xy[i * 2 + 1];
        
        int px = (int)((x - x_min) * x_scale);
        int py = (int)((y - y_min) * y_scale);
        
        if (px < 0 || px >= width || py < 0 || py >= height) continue;
        
        float r, g, b, alpha;
        if (is_single_color) {
            r = rgba_input[0] / 255.0f;
            g = rgba_input[1] / 255.0f;
            b = rgba_input[2] / 255.0f;
            alpha = rgba_input[3] / 255.0f;
        } else {
            r = rgba_input[i * 4 + 0] / 255.0f;
            g = rgba_input[i * 4 + 1] / 255.0f;
            b = rgba_input[i * 4 + 2] / 255.0f;
            alpha = rgba_input[i * 4 + 3] / 255.0f;
        }
        
        int offset = (py * width + px) * 5;
        rgbwt_buffer[offset + 0] += r * alpha;
        rgbwt_buffer[offset + 1] += g * alpha;
        rgbwt_buffer[offset + 2] += b * alpha;
        rgbwt_buffer[offset + 3] += alpha;
        rgbwt_buffer[offset + 4] *= (1.0f - alpha);
    }
    
    // Convert RGBWT to RGBA
    for (int i = 0; i < total_pixels; i++) {
        int rgbwt_offset = i * 5;
        int rgba_offset = i * 4;
        
        float r = rgbwt_buffer[rgbwt_offset + 0];
        float g = rgbwt_buffer[rgbwt_offset + 1];
        float b = rgbwt_buffer[rgbwt_offset + 2];
        float w = rgbwt_buffer[rgbwt_offset + 3];
        float t = rgbwt_buffer[rgbwt_offset + 4];
        
        float alpha = 1.0f - t;
        
        if (w > 0.0f) {
            rgba_output[rgba_offset + 0] = (unsigned char)(fminf(255.0f, (r / w) * 255.0f));
            rgba_output[rgba_offset + 1] = (unsigned char)(fminf(255.0f, (g / w) * 255.0f));
            rgba_output[rgba_offset + 2] = (unsigned char)(fminf(255.0f, (b / w) * 255.0f));
        } else {
            rgba_output[rgba_offset + 0] = 0;
            rgba_output[rgba_offset + 1] = 0;
            rgba_output[rgba_offset + 2] = 0;
        }
        rgba_output[rgba_offset + 3] = (unsigned char)(alpha * 255.0f);
    }
    
    // Clean up
    free(rgbwt_buffer);
    
    Py_RETURN_NONE;
}

// Legacy function for backward compatibility
static PyObject* scatter_points_rgba_c(PyObject* self, PyObject* args) {
    // Just call the ultra-fast version
    return scatter_points_ultra_fast_c(self, args);
}

// Gaussian kernel application (kept for compatibility)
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
    {"scatter_points_rgba_c", scatter_points_rgba_c, METH_VARARGS, "Ultra-fast scatter plotting"},
    {"scatter_points_rgbwt_c", scatter_points_rgbwt_c, METH_VARARGS, "RGBWT scatter plotting"},
    {"rgbwt_to_rgba_c", rgbwt_to_rgba_c, METH_VARARGS, "RGBWT to RGBA conversion"},
    {"scatter_points_ultra_fast_c", scatter_points_ultra_fast_c, METH_VARARGS, "Optimized scatter plotting"},
    {"apply_gaussian_kernel_c", apply_gaussian_kernel_c, METH_VARARGS, "Apply Gaussian kernel"},
    {NULL, NULL, 0, NULL}
};

// Module definition
static struct PyModuleDef scatter_module = {
    PyModuleDef_HEAD_INIT,
    "_scatter_core",
    "High-performance scatter plotting with RGBWT optimization",
    -1,
    scatter_methods
};

// Module initialization
PyMODINIT_FUNC PyInit__scatter_core(void) {
    import_array();
    return PyModule_Create(&scatter_module);
} 