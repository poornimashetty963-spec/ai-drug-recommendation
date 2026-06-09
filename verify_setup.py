"""
Module 2 -- Environment Verification Script
Run: python verify_setup.py
"""

import importlib
import sys

REQUIRED_PACKAGES = [
    "pandas",
    "numpy",
    "sklearn",
    "transformers",
    "torch",
    "nltk",
    "spacy",
    "flask",
    "fastapi",
    "streamlit",
    "sqlalchemy",
    "matplotlib",
    "seaborn",
    "requests",
    "pytest",
]

print("=" * 55)
print("  AI Drug Recommendation System -- Setup Verification")
print("=" * 55)

all_ok = True
for pkg in REQUIRED_PACKAGES:
    try:
        mod = importlib.import_module(pkg)
        ver = getattr(mod, "__version__", "unknown")
        print(f"  [OK] {pkg:20s}  v{ver}")
    except ImportError:
        print(f"  [!!] {pkg:20s}  NOT INSTALLED")
        all_ok = False

print("=" * 55)
if all_ok:
    print("  [OK] All dependencies installed successfully!")
else:
    print("  [!!] Some packages are missing. Run: pip install -r requirements.txt")
print("=" * 55)
