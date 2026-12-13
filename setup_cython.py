"""Compilation Cython des noyaux numériques.

Usage :
    python setup_cython.py build_ext --inplace
"""

from setuptools import Extension, setup

try:
    from Cython.Build import cythonize
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Cython est requis : pip install cython") from exc


extensions = [
    Extension(
        "traffic_simulator.performance.kernels_cython",
        ["src/traffic_simulator/performance/kernels_cython.pyx"],
    ),
]

setup(
    name="traffic-simulator-cython",
    ext_modules=cythonize(extensions, language_level=3),
)
