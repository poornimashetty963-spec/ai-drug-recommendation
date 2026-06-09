"""
Module 9 - Drug Interaction Checking System
Detects potentially harmful drug combinations using a knowledge base
and flags overlapping side-effect risks.
"""

import pandas as pd
import os

# ---------- Load Dataset ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

df = pd.read_csv(DATA_PATH)

# ---------- Known Drug-Drug Interactions ----------
# Format: (drug_1, drug_2, risk, description)
KNOWN_INTERACTIONS = [
    # Blood thinners
    ("Warfarin", "Aspirin", "HIGH", "Increased bleeding risk. Avoid combination unless prescribed."),
    ("Warfarin", "Ibuprofen", "HIGH", "Increased bleeding risk. NSAIDs reduce Warfarin metabolism."),
    ("Warfarin", "Naproxen", "HIGH", "Increased bleeding risk. Monitor INR closely."),
    ("Aspirin", "Ibuprofen", "MEDIUM", "Increased risk of gastrointestinal bleeding."),
    ("Aspirin", "Naproxen", "MEDIUM", "Increased risk of gastrointestinal bleeding."),
    ("Heparin", "Aspirin", "HIGH", "Increased bleeding risk."),
    ("Clopidogrel", "Aspirin", "MEDIUM", "Increased bleeding risk. Often prescribed together but requires monitoring."),
    ("Clopidogrel", "Omeprazole", "MEDIUM", "Reduced Clopidogrel effectiveness."),

    # SSRIs / Antidepressants
    ("Sertraline", "Ibuprofen", "MEDIUM", "Increased risk of bleeding."),
    ("Fluoxetine", "Ibuprofen", "MEDIUM", "Increased risk of bleeding."),
    ("Sertraline", "Aspirin", "MEDIUM", "Increased risk of bleeding."),
    ("Fluoxetine", "Aspirin", "MEDIUM", "Increased risk of bleeding."),
    ("Sertraline", "Warfarin", "HIGH", "Increased bleeding risk. Monitor INR."),
    ("Sertraline", "Citalopram", "HIGH", "Serotonin syndrome risk. Do not combine SSRIs."),
    ("Fluoxetine", "Citalopram", "HIGH", "Serotonin syndrome risk. Do not combine SSRIs."),
    ("Sertraline", "Fluoxetine", "HIGH", "Serotonin syndrome risk. Do not combine SSRIs."),
    ("Sertraline", "Mirtazapine", "MEDIUM", "Increased risk of serotonin syndrome."),
    ("Fluoxetine", "Mirtazapine", "MEDIUM", "Increased risk of serotonin syndrome."),

    # MAOIs
    ("Phenelzine", "Sertraline", "HIGH", "Life-threatening serotonin syndrome. Do not combine."),
    ("Phenelzine", "Fluoxetine", "HIGH", "Life-threatening serotonin syndrome. Do not combine."),
    ("Phenelzine", "Citalopram", "HIGH", "Life-threatening serotonin syndrome. Do not combine."),
    ("Phenelzine", "Mirtazapine", "HIGH", "Life-threatening serotonin syndrome. Do not combine."),

    # ADHD medications
    ("Methylphenidate", "Amphetamine", "HIGH", "Increased risk of stimulant overdose and cardiac events."),
    ("Methylphenidate", "Phenelzine", "HIGH", "Hypertensive crisis. Do not combine."),
    ("Amphetamine", "Phenelzine", "HIGH", "Hypertensive crisis. Do not combine."),
    ("Methylphenidate", "Bupropion", "MEDIUM", "Increased risk of seizures and anxiety."),

    # Blood pressure medications
    ("Lisinopril", "Spironolactone", "MEDIUM", "Risk of hyperkalemia (high potassium). Monitor levels."),
    ("Lisinopril", "Ibuprofen", "MEDIUM", "Reduced blood pressure control. Increased kidney risk."),
    ("Lisinopril", "Naproxen", "MEDIUM", "Reduced blood pressure control. Increased kidney risk."),
    ("Metoprolol", "Ibuprofen", "LOW", "Reduced effectiveness of Metoprolol."),
    ("Atenolol", "Ibuprofen", "LOW", "Reduced effectiveness of Atenolol."),
    ("Amlodipine", "Simvastatin", "MEDIUM", "Increased risk of muscle damage. Limit Simvastatin dose."),

    # Asthma / Allergy
    ("Albuterol", "Propranolol", "MEDIUM", "Propranolol may block Albuterol effectiveness."),
    ("Albuterol", "Atenolol", "LOW", "Reduced bronchodilator effect."),

    # Diabetes
    ("Metformin", "Prednisone", "MEDIUM", "Reduced blood sugar control. May need dose adjustment."),
    ("Metformin", "Ibuprofen", "LOW", "Increased risk of lactic acidosis in kidney patients."),
    ("Insulin", "Prednisone", "MEDIUM", "Reduced insulin effectiveness. Monitor blood sugar."),

    # Thyroid
    ("Levothyroxine", "Calcium", "MEDIUM", "Reduced Levothyroxine absorption. Separate by 4 hours."),
    ("Levothyroxine", "Iron", "MEDIUM", "Reduced Levothyroxine absorption. Separate by 4 hours."),

    # Antibiotics
    ("Amoxicillin", "Methotrexate", "HIGH", "Increased Methotrexate toxicity."),
    ("Ciprofloxacin", "Ibuprofen", "MEDIUM", "Increased risk of CNS effects and seizures."),
    ("Ciprofloxacin", "Warfarin", "HIGH", "Increased bleeding risk. Monitor INR."),
    ("Doxycycline", "Warfarin", "MEDIUM", "Increased bleeding risk."),

    # Antifungals
    ("Fluconazole", "Warfarin", "HIGH", "Increased bleeding risk. Monitor INR."),
    ("Fluconazole", "Simvastatin", "MEDIUM", "Increased risk of muscle damage."),

    # Cholesterol
    ("Simvastatin", "Amiodarone", "HIGH", "Increased risk of muscle damage and rhabdomyolysis."),
    ("Simvastatin", "Warfarin", "MEDIUM", "Increased bleeding risk."),
    ("Atorvastatin", "Warfarin", "LOW", "Minor increase in bleeding risk."),
    ("Simvastatin", "Clarithromycin", "HIGH", "Increased risk of muscle damage."),

    # Seizure / Mood stabilizers
    ("Lamotrigine", "Valproate", "MEDIUM", "Increased Lamotrigine levels. Risk of rash."),
    ("Lamotrigine", "Carbamazepine", "MEDIUM", "Reduced Lamotrigine effectiveness."),
    ("Lamotrigine", "Sertraline", "LOW", "Increased risk of side effects."),

    # Pain medications
    ("Tramadol", "Sertraline", "MEDIUM", "Increased risk of serotonin syndrome."),
    ("Tramadol", "Fluoxetine", "MEDIUM", "Increased risk of serotonin syndrome."),
    ("Tramadol", "Ibuprofen", "LOW", "Increased risk of side effects."),
    ("Methadone", "Diazepam", "HIGH", "Respiratory depression risk. Avoid combination."),
    ("Methadone", "Alprazolam", "HIGH", "Respiratory depression risk. Avoid combination."),

    # Alcohol + common drugs
    ("Alcohol", "Metronidazole", "HIGH", "Severe reaction: nausea, vomiting, headache. Avoid alcohol."),
    ("Alcohol", "Disulfiram", "HIGH", "Severe reaction. Avoid all alcohol."),
    ("Alcohol", "Methotrexate", "MEDIUM", "Increased liver toxicity."),
    ("Alcohol", "Acetaminophen", "MEDIUM", "Increased liver toxicity. Limit Acetaminophen dose."),
]


def find_medicine(drug_name):
    """Check if a drug exists in the dataset (case-insensitive)."""
    match = df[df["drugName"].str.lower().str.strip() == drug_name.lower().strip()]
    return match


def check_interactions(drugs):
    """
    Check for known interactions between a list of drugs.
    Returns list of (drug1, drug2, risk, description, source).
    """
    drug_lower = [d.lower().strip() for d in drugs]
    results = []

    # Check all pairs
    for i in range(len(drugs)):
        for j in range(i + 1, len(drugs)):
            d1, d2 = drugs[i], drugs[j]

            # Check both orderings in the knowledge base
            for a, b, risk, desc in KNOWN_INTERACTIONS:
                if (d1.lower().strip() == a.lower() and d2.lower().strip() == b.lower()) or \
                   (d1.lower().strip() == b.lower() and d2.lower().strip() == a.lower()):
                    results.append((a, b, risk, desc, "knowledge base"))
                    break

    return results


def check_condition_overlap(drugs):
    """
    Flag drugs used for different conditions that may have
    overlapping side-effect risks.
    """
    drug_lower = [d.lower().strip() for d in drugs]
    conditions = {}
    found_drugs = []

    for d in drugs:
        match = find_medicine(d)
        if not match.empty:
            cond = match.iloc[0]["condition"]
            conditions[d] = cond
            found_drugs.append(d)

    warnings = []
    # If multiple conditions, flag potential polypharmacy risk
    unique_conditions = set(conditions.values())
    if len(unique_conditions) > 1:
        warnings.append(
            ("Multiple conditions", "LOW",
             f"Taking medicines for different conditions: {', '.join(unique_conditions)}. "
             "Consult a doctor about potential interactions.")
        )

    return warnings


def display_results(drugs, interactions, warnings):
    """Display interaction check results."""
    print(f"\n  Drugs checked: {', '.join(drugs)}\n")

    if not interactions and not warnings:
        print("  No known interactions found between these medicines.")
        print("  (Always consult a pharmacist or doctor before combining medications.)\n")
        return

    if interactions:
        print("  Drug-Drug Interactions:\n")
        header = f"{'Drug 1':<25} {'Drug 2':<25} {'Risk':<8} {'Description'}"
        print("  " + header)
        print("  " + "-" * len(header))

        for d1, d2, risk, desc, source in interactions:
            d1_display = d1[:23]
            d2_display = d2[:23]
            risk_display = risk[:7]
            print(f"  {d1_display:<25} {d2_display:<25} {risk_display:<8} {desc}")

        print()

    if warnings:
        print("  Additional Warnings:\n")
        for title, risk, desc in warnings:
            print(f"  [{risk}] {title}: {desc}")
        print()


def main():
    print("=" * 51)
    print("  MODULE 9 - DRUG INTERACTION CHECKING SYSTEM")
    print("=" * 51)
    print("\n  Checks known drug-drug interactions")
    print("  Enter medicine names separated by commas\n")

    while True:
        print("-" * 51)
        print("Enter medicine names (e.g., Warfarin, Aspirin)")
        print("Type 'exit' to quit")
        inp = input("> ").strip()

        if inp.lower() == "exit":
            print("  Goodbye!")
            break
        if not inp:
            continue

        # Parse comma-separated drug names
        drugs = [d.strip() for d in inp.split(",") if d.strip()]

        if len(drugs) < 2:
            print("\n  Please enter at least 2 medicine names separated by commas.\n")
            continue

        # Check if drugs exist in dataset
        missing = [d for d in drugs if find_medicine(d).empty]
        if missing:
            print(f"\n  Medicine(s) not found in dataset: {', '.join(missing)}")
            print("  (Interaction check will still run on known drugs)\n")

        # Run checks
        interactions = check_interactions(drugs)
        warnings = check_condition_overlap(drugs)

        display_results(drugs, interactions, warnings)


if __name__ == "__main__":
    main()
