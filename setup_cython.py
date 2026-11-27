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
    Extension("performance.kernels_cython", ["performance/kernels_cython.pyx"]),
]

setup(
    name="simulateur-trafic-cython",
    ext_modules=cythonize(extensions, language_level=3),
)
