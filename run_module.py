"""
Run any module of the AI Drug Recommendation System.

Usage: python run_module.py <module_number>
Example: python run_module.py 5
"""

import sys
import os

MODULES = {
    2: ("Environment Setup Check", "src.module2_env_check", "check_environment"),
    3: ("Drug Dataset Collection", "load_dataset", "main"),
    4: ("Drug Data Processing", "clean_data", None),
     "4e": ("Enhanced Drug Data Processing", "models.module4_enhanced_processing", "main"),
    5: ("Medicine Search & NLP", "models.module5_nlp_search", "main"),
    6: ("Drug Recommendation Engine", "models.module6_recommendation_engine", "main"),
    7: ("Alternative Medicine Suggestion", "models.module7_alternative_suggestions", "main"),
    8: ("Side-Effect Prediction", None, None),
    9: ("Drug Interaction Checking", None, None),
    10: ("Personalized Recommendation", None, None),
    11: ("Dashboard Development", None, None),
     12: ("Database & Drug Storage", "module12_database_storage", "main"),
    13: ("API Integration", "api.app", "main"),
    14: ("Testing & Validation", None, None),
    15: ("Deployment", None, None),
    16: ("Final Mini Project", None, None),
}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_module.py <module_number>")
        print(f"Available: {sorted(MODULES.keys(), key=str)}")
        sys.exit(1)

    raw = sys.argv[1]
    try:
        mod_num = int(raw)
    except ValueError:
        mod_num = raw
    if mod_num not in MODULES:
        print(f"Module {raw} not defined. Available: {sorted(MODULES.keys(), key=str)}")
        sys.exit(1)

    name, module_path, func_name = MODULES[mod_num]
    print(f"\n{'='*55}")
    print(f"  MODULE {mod_num} - {name}")
    print(f"{'='*55}")

    if module_path is None:
        print(f"\n  Module {mod_num} not yet implemented. Coming soon!")
        sys.exit(0)

    sys.path.insert(0, os.path.dirname(__file__))

    import importlib
    mod = importlib.import_module(module_path)

    if func_name:
        getattr(mod, func_name)()
