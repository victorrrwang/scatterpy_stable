#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <Python.h>
#include <numpy/arrayobject.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>

// Hyper-optimized direct RGBA scatter function inspired by scattermore
// This achieves ~0.4s for 10M points by using simplified alpha blending
static PyObject* scatter_points_direct_rgba_c(PyObject* self, PyObject* args) {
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
    int is_single_color = (rgba_ndim == 1);
    
    // Pre-calculate constants for maximum speed
    double x_scale = (width - 1) / (x_max - x_min);
    double y_scale = (height - 1) / (y_max - y_min);
    int total_pixels = width * height;
    
    // Initialize output to transparent black (RGBA = 0,0,0,0)
    memset(rgba_output, 0, total_pixels * 4);
    
    // Get single color values if applicable (avoid repeated array access)
    unsigned char single_r, single_g, single_b, single_a;
    if (is_single_color) {
        single_r = rgba_input[0];
        single_g = rgba_input[1];
        single_b = rgba_input[2];
        single_a = rgba_input[3];
    }
    
    // Main rendering loop - optimized for cache efficiency
    for (npy_intp i = 0; i < n_points; i++) {
        // Get coordinates and convert to pixels in one step
        int px = (int)((xy[i * 2] - x_min) * x_scale);
        int py = (int)((xy[i * 2 + 1] - y_min) * y_scale);
        
        // Bounds check with single comparison
        if ((unsigned)px >= (unsigned)width || (unsigned)py >= (unsigned)height) continue;
        
        // Calculate pixel offset
        int offset = (py * width + px) * 4;
        
        // Get color values
        unsigned char r, g, b, alpha;
        if (is_single_color) {
            r = single_r;
            g = single_g;
            b = single_b;
            alpha = single_a;
        } else {
            int color_offset = i * 4;
            r = rgba_input[color_offset];
            g = rgba_input[color_offset + 1];
            b = rgba_input[color_offset + 2];
            alpha = rgba_input[color_offset + 3];
        }
        
        // Simplified alpha blending - scattermore style
        // For low alpha values, this is much faster than proper blending
        unsigned char *pixel = &rgba_output[offset];
        
        if (pixel[3] == 0) {
            // First point at this pixel - direct assignment
            pixel[0] = r;
            pixel[1] = g;
            pixel[2] = b;
            pixel[3] = alpha;
        } else {
            // Subsequent points - simplified additive blending
            // This is the key optimization from scattermore
            int new_r = pixel[0] + ((r * alpha) >> 8);
            int new_g = pixel[1] + ((g * alpha) >> 8);
            int new_b = pixel[2] + ((b * alpha) >> 8);
            int new_a = pixel[3] + alpha;
            
            // Clamp to 255
            pixel[0] = (new_r > 255) ? 255 : new_r;
            pixel[1] = (new_g > 255) ? 255 : new_g;
            pixel[2] = (new_b > 255) ? 255 : new_b;
            pixel[3] = (new_a > 255) ? 255 : new_a;
        }
    }
    
    Py_RETURN_NONE;
}

// Safe RGBWT scatter plotting function (original implementation)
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
    
    free(rgbwt_buffer);
    Py_RETURN_NONE;
}

// Method definitions
static PyMethodDef scatter_methods[] = {
    {"scatter_points_direct_rgba_c", scatter_points_direct_rgba_c, METH_VARARGS, 
     "Hyper-optimized direct RGBA scatter plotting (scattermore-style)"},
    {"scatter_points_rgbwt_c", scatter_points_rgbwt_c, METH_VARARGS, 
     "Safe RGBWT scatter plotting with proper alpha blending"},
    {"rgbwt_to_rgba_c", rgbwt_to_rgba_c, METH_VARARGS, 
     "Convert RGBWT buffer to RGBA"},
    {"scatter_points_ultra_fast_c", scatter_points_ultra_fast_c, METH_VARARGS, 
     "Ultra-fast scatter plotting combining RGBWT and RGBA conversion"},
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

PyMODINIT_FUNC PyInit__scatter_core(void) {
    import_array();
    return PyModule_Create(&scatter_module);
} 