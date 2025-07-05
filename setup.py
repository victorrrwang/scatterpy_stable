from setuptools import setup, Extension
import numpy as np

# Define the C extension
scatter_ext = Extension(
    'fastscatter._scatter_core',
    sources=['fastscatter/src/scatter_core.c'],
    include_dirs=[np.get_include()],
    extra_compile_args=['-O3', '-march=native', '-ffast-math'],
    extra_link_args=['-O3']
)

setup(
    name='fastscatter',
    version='0.1.0',
    description='High-performance scatter plotting for large datasets',
    author='Victor Wang',
    author_email='victorrwang@gmail.com',
    license='Proprietary',
    packages=['fastscatter'],
    ext_modules=[scatter_ext],
    install_requires=[
        'numpy>=1.20.0, <2',
        'matplotlib>=3.5.0',
        'pillow>=8.0.0'
    ],
    python_requires='>=3.8',
    zip_safe=False,
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Science/Research',
        'Intended Audience :: Developers',
        'Topic :: Scientific/Engineering :: Visualization',
        'License :: Other/Proprietary License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
) 