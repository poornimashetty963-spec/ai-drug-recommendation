"""
Module 10 - Personalized Recommendation Engine
Asks for patient details first, then recommends medicines
based on age, existing disease, allergy, and current medication.
"""

import pandas as pd
import os
import math
import re

# ---------- Load Dataset ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

df = pd.read_csv(DATA_PATH)

# ---------- Contraindication Knowledge Base ----------
CONDITION_RISK = {
    "high blood pressure": ["pseudoephedrine", "methylphenidate", "prednisone"],
    "diabetes":           ["prednisone", "hydrochlorothiazide"],
    "asthma":             ["aspirin", "ibuprofen", "naproxen", "propranolol"],
    "kidney disease":     ["ibuprofen", "naproxen", "aspirin"],
    "liver disease":      ["acetaminophen", "methotrexate"],
    "ulcer":              ["aspirin", "ibuprofen", "naproxen", "prednisone"],
    "pregnancy":          ["isotretinoin", "methotrexate", "warfarin"],
    "bleeding disorder":  ["warfarin", "aspirin", "ibuprofen", "naproxen"],
}

ALLERGY_RISK = {
    "sulfa":     ["sulfamethoxazole", "bactrim", "septra", "hydrochlorothiazide", "furosemide", "sulfa"],
    "penicillin": ["amoxicillin", "ampicillin", "penicillin", "augmentin", "amoxil"],
    "aspirin":   ["aspirin", "ibuprofen", "advil", "motrin", "naproxen", "aleve", "ketorolac"],
    "codeine":   ["codeine", "hydrocodone", "vicodin", "oxycodone", "percocet", "tramadol"],
}

DRUG_CLASS = {
    "pain":          ["ibuprofen", "naproxen", "aspirin", "acetaminophen", "tramadol"],
    "antidepressant": ["sertraline", "fluoxetine", "citalopram", "escitalopram", "bupropion"],
    "adhd":          ["methylphenidate", "amphetamine", "lisdexamfetamine", "atomoxetine"],
    "antibiotic":    ["amoxicillin", "azithromycin", "ciprofloxacin", "doxycycline"],
    "bp":            ["lisinopril", "amlodipine", "metoprolol", "losartan"],
    "diabetes":      ["metformin", "glipizide", "insulin", "liraglutide"],
    "asthma":        ["albuterol", "fluticasone", "montelukast", "salmeterol"],
    "allergy":       ["cetirizine", "loratadine", "fexofenadine", "diphenhydramine"],
}


def find_medicine(name):
    """Search for a drug in the dataset (case-insensitive)."""
    return df[df["drugName"].str.lower().str.strip() == name.lower().strip()]


def get_condition(name):
    """Get the medical condition for a drug."""
    m = find_medicine(name)
    return m.iloc[0]["condition"] if not m.empty else None


def get_alternatives(condition, exclude, top_n=5):
    """Find other drugs for the same condition, ranked by review count + rating."""
    cd = df[df["condition"].str.lower().str.strip() == condition.lower().strip()]
    if cd.empty:
        return pd.DataFrame()
    stats = cd.groupby("drugName").agg(
        rating=("rating", "mean"),
        reviews=("rating", "count")
    ).reset_index()
    stats = stats[stats["drugName"].str.lower().str.strip() != exclude.lower().strip()]
    if stats.empty:
        return pd.DataFrame()
    stats["score"] = round(stats["rating"] * (1 + stats["reviews"]).apply(lambda x: math.log(x)), 2)
    stats = stats.sort_values("score", ascending=False).head(top_n)
    stats["rating"] = stats["rating"].round(1)
    return stats[["drugName", "rating", "reviews", "score"]]


def allergy_warning(drug, allergy):
    """Check if a drug matches the patient's allergy."""
    if not allergy:
        return False
    al = allergy.lower().strip()
    if al in ALLERGY_RISK:
        if any(kw in drug.lower() for kw in ALLERGY_RISK[al]):
            return True
    return False


def condition_warning(drug, disease):
    """Check if a drug is risky for the patient's disease."""
    if not disease:
        return False
    dl = disease.lower().strip()
    for cond, drugs in CONDITION_RISK.items():
        if cond in dl or dl in cond:
            if any(kw in drug.lower() for kw in drugs):
                return True
    return False


def same_class_as_current(drug, current):
    """Check if drug is in the same class as the current medicine."""
    if not current:
        return False
    cl = current.lower().strip()
    for category, drugs in DRUG_CLASS.items():
        if any(kw in cl for kw in drugs):
            if any(kw in drug.lower() for kw in drugs):
                return True
    return False


def confidence_score(alt_drug, disease, allergy, current):
    """
    Calculate recommendation confidence (0-100%).
    Deductions: disease conflict (-20), allergy match (-30),
    same class as current (-10), no reviews (-15).
    """
    score = 95

    if condition_warning(alt_drug, disease):
        score -= 20
    if allergy_warning(alt_drug, allergy):
        score -= 30
    if same_class_as_current(alt_drug, current):
        score -= 10

    m = find_medicine(alt_drug)
    if not m.empty:
        row = m.iloc[0]
        if pd.isna(row.get("review")) or len(str(row.get("review", ""))) < 20:
            score -= 15

    return max(score, 10)


def main():
    print("=" * 53)
    print("  MODULE 10 - PERSONALIZED RECOMMENDATION ENGINE")
    print("=" * 53)
    print("\n  Step 1: Enter patient details")
    print("  Step 2: Get personalized medicine recommendations\n")

    # ---------- Collect Patient Info ----------
    print("-" * 45)
    print("  PATIENT DETAILS")
    print("-" * 45)

    # Age
    age = ""
    while True:
        inp = input("  Age: ").strip()
        if inp == "":
            age = 30
            break
        if inp.isdigit() and 0 < int(inp) < 150:
            age = int(inp)
            break
        print("  Please enter a valid age (number between 1-149).")

    # Existing disease
    disease = ""
    inp = input("  Existing disease (or press Enter for none): ").strip()
    if inp:
        disease = inp

    # Allergy
    allergy = ""
    inp = input("  Allergy (or press Enter for none): ").strip()
    if inp:
        allergy = inp

    # Current medicine
    current = ""
    inp = input("  Current medicine (or press Enter for none): ").strip()
    if inp:
        current = inp

    # ---------- Summary ----------
    print("\n" + "-" * 45)
    print("  PATIENT PROFILE SUMMARY")
    print("-" * 45)
    print(f"  Age              : {age}")
    print(f"  Existing disease : {disease if disease else 'None'}")
    print(f"  Allergy          : {allergy if allergy else 'None'}")
    print(f"  Current medicine : {current if current else 'None'}")
    print("-" * 45)

    # ---------- Recommend ----------
    print("\n  Now enter a medicine name to get personalized recommendations.\n")

    while True:
        print("-" * 45)
        print("  Enter a medicine name (or 'exit' to quit)")
        med = input("  > ").strip()

        if med.lower() == "exit":
            print("  Goodbye!")
            break
        if not med:
            continue

        # Validate medicine exists
        match = find_medicine(med)
        if match.empty:
            print(f"\n  Medicine '{med}' not found in dataset.\n")
            continue

        condition = get_condition(med)
        print(f"\n  Medicine  : {med}")
        print(f"  Condition : {condition}")

        # Check immediate warnings for the requested drug
        print()
        if allergy_warning(med, allergy):
            print(f"  [!] ALERT: {med} may cause allergic reaction in patients with '{allergy}' allergy.")

        if condition_warning(med, disease):
            print(f"  [!] CAUTION: {med} may not be suitable for '{disease}'.")

        # Get alternatives
        alts = get_alternatives(condition, med)

        if alts.empty:
            print("\n  No alternative medicines found for this condition.\n")
            continue

        print(f"\n  Top {len(alts)} Personalized Recommendations:\n")

        h = f"{'#':<4} {'Medicine Name':<32} {'Rating':<8} {'Reviews':<10} {'Confidence'}"
        print("  " + h)
        print("  " + "-" * len(h) + "  ---")

        for i, (_, row) in enumerate(alts.iterrows(), 1):
            name = row["drugName"]
            if len(name) > 29:
                name = name[:29] + "..."

            conf = confidence_score(row["drugName"], disease, allergy, current)

            # Flags
            flags = []
            if allergy_warning(row["drugName"], allergy):
                flags.append("ALLERGY")
            if condition_warning(row["drugName"], disease):
                flags.append("CAUTION")
            if same_class_as_current(row["drugName"], current):
                flags.append("SAME CLASS")
            flag_str = f"  [{', '.join(flags)}]" if flags else ""

            print(f"  {i:<4} {name:<32} {row['rating']:<8} {row['reviews']:<10} {conf}%{flag_str}")

        print()


if __name__ == "__main__":
    main()
