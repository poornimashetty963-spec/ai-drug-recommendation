"""
Module 2 -- Environment Setup Check
Verifies that all dependencies are properly installed.
"""

import importlib
import sys
import platform

REQUIRED = [
    ("pandas", "pd"),
    ("numpy", "np"),
    ("sklearn", "sklearn"),
    ("transformers", "transformers"),
    ("torch", "torch"),
    ("nltk", "nltk"),
    ("spacy", "spacy"),
    ("flask", "flask"),
    ("streamlit", "streamlit"),
    ("sqlalchemy", "sqlalchemy"),
    ("matplotlib", "matplotlib"),
    ("seaborn", "seaborn"),
    ("fastapi", "fastapi"),
    ("requests", "requests"),
    ("pytest", "pytest"),
]


def check_environment():
    print("=" * 60)
    print("  Module 2 -- Environment Setup Verification")
    print("=" * 60)
    print(f"  Python:       {sys.version.split()[0]}")
    print(f"  Platform:     {platform.system()} {platform.release()}")
    print(f"  Machine:      {platform.machine()}")
    print("-" * 60)

    missing = []
    for pkg_name, _ in REQUIRED:
        try:
            mod = importlib.import_module(pkg_name)
            ver = getattr(mod, "__version__", "unknown")
            status = f"v{ver}"
            print(f"  [OK] {pkg_name:20s} {status}")
        except ImportError:
            print(f"  [!!] {pkg_name:20s} NOT INSTALLED")
            missing.append(pkg_name)

    print("-" * 60)
    if not missing:
        print("  [OK] All dependencies are installed!")
    else:
        print(f"  [!!] Missing: {', '.join(missing)}")
        print("  Run: pip install -r requirements.txt")
    print("=" * 60)

    return len(missing) == 0


if __name__ == "__main__":
    check_environment()
