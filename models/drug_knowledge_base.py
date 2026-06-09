"""
Drug Knowledge Base - Side effects, alternatives, interactions, and categories.
Used by Modules 6-10 for recommendations and predictions.
"""

DRUG_CATEGORIES = {
    "Pain Reliever": ["ibuprofen", "acetaminophen", "aspirin", "naproxen",
                      "diclofenac", "tramadol", "paracetamol"],
    "Antibiotic": ["amoxicillin", "azithromycin", "ciprofloxacin",
                   "doxycycline", "metronidazole", "penicillin"],
    "Antidepressant": ["escitalopram", "sertraline", "fluoxetine",
                       "venlafaxine", "bupropion", "duloxetine",
                       "citalopram", "paroxetine"],
    "Antihistamine": ["cetirizine", "loratadine", "fexofenadine",
                      "diphenhydramine", "levocetirizine"],
    "Antidiabetic": ["metformin", "glipizide", "insulin",
                     "liraglutide", "sitagliptin"],
    "Anti-anxiety": ["clonazepam", "diazepam", "alprazolam",
                     "buspirone", "lorazepam"],
    "Birth Control": ["etonogestrel", "levonorgestrel", "drospirenone"],
    "Blood Pressure": ["lisinopril", "amlodipine", "losartan",
                       "metoprolol", "valsartan"],
    "Antipsychotic": ["quetiapine", "olanzapine", "risperidone",
                      "aripiprazole"],
}

DRUG_SIDE_EFFECTS = {
    "ibuprofen": ["Stomach upset", "Heartburn", "Drowsiness",
                  "Nausea", "Dizziness"],
    "acetaminophen": ["Nausea", "Stomach pain", "Loss of appetite",
                      "Headache"],
    "aspirin": ["Heartburn", "Stomach upset", "Nausea",
                "Bleeding risk", "Ringing in ears"],
    "cetirizine": ["Drowsiness", "Dry mouth", "Fatigue",
                   "Headache", "Dizziness"],
    "loratadine": ["Headache", "Dry mouth", "Fatigue",
                   "Drowsiness (mild)"],
    "fexofenadine": ["Headache", "Dizziness", "Nausea",
                     "Back pain"],
    "diphenhydramine": ["Severe drowsiness", "Dry mouth",
                        "Blurred vision", "Constipation"],
    "levocetirizine": ["Drowsiness", "Dry mouth", "Fatigue",
                       "Sore throat"],
    "escitalopram": ["Nausea", "Insomnia", "Fatigue",
                     "Drowsiness", "Weight changes"],
    "sertraline": ["Nausea", "Diarrhea", "Insomnia",
                   "Dizziness", "Fatigue"],
    "fluoxetine": ["Nausea", "Headache", "Insomnia",
                   "Anxiety", "Weight loss"],
    "venlafaxine": ["Nausea", "Drowsiness", "Dizziness",
                    "Constipation", "Weight changes"],
    "bupropion": ["Insomnia", "Dry mouth", "Headache",
                  "Nausea", "Anxiety"],
    "duloxetine": ["Nausea", "Dry mouth", "Fatigue",
                   "Constipation", "Dizziness"],
    "amoxicillin": ["Nausea", "Diarrhea", "Rash",
                    "Vaginal yeast infection"],
    "azithromycin": ["Nausea", "Diarrhea", "Stomach pain",
                     "Headache"],
    "ciprofloxacin": ["Nausea", "Diarrhea", "Dizziness",
                      "Tendon rupture risk"],
    "doxycycline": ["Nausea", "Sensitivity to sun",
                    "Diarrhea", "Esophageal irritation"],
    "metronidazole": ["Nausea", "Metallic taste",
                      "Loss of appetite", "Headache"],
    "clonazepam": ["Drowsiness", "Dizziness", "Fatigue",
                   "Memory problems", "Dependency risk"],
    "diazepam": ["Drowsiness", "Fatigue", "Muscle weakness",
                 "Dependency risk", "Confusion"],
    "metformin": ["Nausea", "Diarrhea", "Stomach upset",
                  "Metallic taste", "Vitamin B12 deficiency"],
    "lisinopril": ["Dry cough", "Dizziness", "Headache",
                   "Hyperkalemia", "Fatigue"],
    "amlodipine": ["Swelling in ankles", "Dizziness",
                   "Flushing", "Fatigue", "Nausea"],
    "losartan": ["Dizziness", "Fatigue", "Back pain",
                 "Hyperkalemia"],
    "metoprolol": ["Fatigue", "Dizziness", "Slow heart rate",
                   "Cold extremities"],
    "valsartan": ["Dizziness", "Fatigue", "Headache",
                  "Hyperkalemia"],
    "quetiapine": ["Drowsiness", "Dizziness", "Weight gain",
                   "Dry mouth", "Constipation"],
    "olanzapine": ["Weight gain", "Drowsiness", "Dizziness",
                   "Dry mouth", "Increased appetite"],
    "paracetamol": ["Nausea", "Rash", "Liver damage (high dose)"],
    "naproxen": ["Stomach upset", "Heartburn", "Drowsiness",
                 "Nausea", "Dizziness"],
    "diclofenac": ["Stomach upset", "Nausea", "Headache",
                   "Dizziness", "Increased blood pressure"],
    "tramadol": ["Dizziness", "Nausea", "Constipation",
                 "Headache", "Drowsiness"],
    "gabapentin": ["Drowsiness", "Dizziness", "Fatigue",
                   "Coordination problems"],
    "pregabalin": ["Drowsiness", "Dizziness", "Weight gain",
                   "Dry mouth", "Blurred vision"],
    "phentermine": ["Insomnia", "Dry mouth", "Increased heart rate",
                    "Nervousness", "Constipation"],
}

DRUG_ALTERNATIVES = {
    "ibuprofen": ["naproxen", "diclofenac", "acetaminophen", "aspirin"],
    "acetaminophen": ["ibuprofen", "naproxen", "aspirin"],
    "aspirin": ["ibuprofen", "acetaminophen", "naproxen"],
    "paracetamol": ["ibuprofen", "naproxen", "diclofenac"],
    "cetirizine": ["loratadine", "fexofenadine", "levocetirizine"],
    "loratadine": ["cetirizine", "fexofenadine", "levocetirizine"],
    "fexofenadine": ["cetirizine", "loratadine", "levocetirizine"],
    "diphenhydramine": ["cetirizine", "loratadine", "fexofenadine"],
    "levocetirizine": ["cetirizine", "loratadine", "fexofenadine"],
    "escitalopram": ["sertraline", "fluoxetine", "citalopram", "paroxetine"],
    "sertraline": ["escitalopram", "fluoxetine", "citalopram"],
    "fluoxetine": ["escitalopram", "sertraline", "citalopram"],
    "venlafaxine": ["duloxetine", "escitalopram", "sertraline"],
    "bupropion": ["duloxetine", "escitalopram", "sertraline"],
    "duloxetine": ["venlafaxine", "escitalopram", "sertraline"],
    "citalopram": ["escitalopram", "sertraline", "fluoxetine"],
    "amoxicillin": ["azithromycin", "doxycycline", "ciprofloxacin"],
    "azithromycin": ["amoxicillin", "doxycycline", "clarithromycin"],
    "ciprofloxacin": ["levofloxacin", "doxycycline", "amoxicillin"],
    "doxycycline": ["amoxicillin", "azithromycin", "minocycline"],
    "metronidazole": ["clindamycin", "tinidazole"],
    "clonazepam": ["diazepam", "alprazolam", "lorazepam", "buspirone"],
    "diazepam": ["clonazepam", "lorazepam", "alprazolam"],
    "alprazolam": ["clonazepam", "diazepam", "lorazepam", "buspirone"],
    "buspirone": ["clonazepam", "diazepam", "lorazepam"],
    "metformin": ["glipizide", "sitagliptin", "liraglutide"],
    "lisinopril": ["losartan", "valsartan", "amlodipine"],
    "amlodipine": ["lisinopril", "losartan", "metoprolol"],
    "losartan": ["lisinopril", "valsartan", "amlodipine"],
    "metoprolol": ["atenolol", "propranolol", "carvedilol"],
    "valsartan": ["losartan", "lisinopril", "amlodipine"],
    "quetiapine": ["olanzapine", "risperidone", "aripiprazole"],
    "olanzapine": ["quetiapine", "risperidone", "aripiprazole"],
    "risperidone": ["quetiapine", "olanzapine", "aripiprazole"],
    "gabapentin": ["pregabalin"],
    "pregabalin": ["gabapentin"],
    "naproxen": ["ibuprofen", "diclofenac", "acetaminophen"],
    "diclofenac": ["ibuprofen", "naproxen", "acetaminophen"],
    "tramadol": ["ibuprofen", "acetaminophen", "naproxen"],
    "phentermine": ["bupropion/naltrexone", "liraglutide"],
    "insulin": ["metformin", "glipizide", "sitagliptin"],
    "liraglutide": ["metformin", "sitagliptin", "dulaglutide"],
}

DRUG_INTERACTIONS = {
    ("warfarin", "aspirin"): {
        "risk": "High",
        "effect": "Increased bleeding risk. Avoid combination."
    },
    ("warfarin", "ibuprofen"): {
        "risk": "High",
        "effect": "Increased bleeding risk. Use alternative pain reliever."
    },
    ("warfarin", "naproxen"): {
        "risk": "High",
        "effect": "Increased bleeding risk. Monitor INR closely."
    },
    ("aspirin", "ibuprofen"): {
        "risk": "Moderate",
        "effect": "Increased stomach bleeding risk. Use with caution."
    },
    ("aspirin", "naproxen"): {
        "risk": "Moderate",
        "effect": "Increased stomach bleeding risk."
    },
    ("lisinopril", "spironolactone"): {
        "risk": "High",
        "effect": "Dangerously high potassium levels. Avoid if possible."
    },
    ("lisinopril", "potassium"): {
        "risk": "Moderate",
        "effect": "May increase potassium levels. Monitor."
    },
    ("metformin", "insulin"): {
        "risk": "Moderate",
        "effect": "Increased hypoglycemia risk. Monitor blood sugar."
    },
    ("metformin", "contrast dye"): {
        "risk": "Moderate",
        "effect": "Risk of lactic acidosis. Temporarily stop metformin."
    },
    ("alcohol", "metronidazole"): {
        "risk": "High",
        "effect": "Severe nausea, vomiting, headache. Avoid alcohol."
    },
    ("alcohol", "ibuprofen"): {
        "risk": "Moderate",
        "effect": "Increased stomach bleeding risk."
    },
    ("alcohol", "acetaminophen"): {
        "risk": "High",
        "effect": "Increased liver toxicity risk."
    },
    ("alcohol", "diazepam"): {
        "risk": "High",
        "effect": "Severe sedation, respiratory depression."
    },
    ("alcohol", "clonazepam"): {
        "risk": "High",
        "effect": "Severe sedation, respiratory depression. Avoid."
    },
    ("alcohol", "tramadol"): {
        "risk": "High",
        "effect": "Increased sedation, seizure risk."
    },
    ("cetirizine", "alcohol"): {
        "risk": "Moderate",
        "effect": "Increased drowsiness. Avoid driving."
    },
    ("diphenhydramine", "alcohol"): {
        "risk": "High",
        "effect": "Severe drowsiness, impaired coordination."
    },
    ("sertraline", "ibuprofen"): {
        "risk": "Moderate",
        "effect": "Increased bleeding risk."
    },
    ("escitalopram", "ibuprofen"): {
        "risk": "Moderate",
        "effect": "Increased bleeding risk."
    },
    ("fluoxetine", "tramadol"): {
        "risk": "High",
        "effect": "Serotonin syndrome risk. Avoid combination."
    },
    ("sertraline", "tramadol"): {
        "risk": "High",
        "effect": "Serotonin syndrome risk. Avoid combination."
    },
    ("bupropion", "tramadol"): {
        "risk": "Moderate",
        "effect": "Increased seizure risk."
    },
    ("ciprofloxacin", "dairy"): {
        "risk": "Moderate",
        "effect": "Reduced antibiotic absorption. Avoid dairy within 2 hours."
    },
    ("doxycycline", "dairy"): {
        "risk": "Moderate",
        "effect": "Reduced absorption. Avoid dairy within 2 hours."
    },
    ("metoprolol", "ibuprofen"): {
        "risk": "Moderate",
        "effect": "May reduce blood pressure control."
    },
    ("lisinopril", "ibuprofen"): {
        "risk": "Moderate",
        "effect": "Reduced blood pressure control, kidney risk."
    },
    ("amlodipine", "grapefruit"): {
        "risk": "Moderate",
        "effect": "Increased drug level. Avoid grapefruit."
    },
    ("simvastatin", "grapefruit"): {
        "risk": "High",
        "effect": "Increased muscle damage risk. Avoid grapefruit."
    },
    ("phentermine", "bupropion"): {
        "risk": "Moderate",
        "effect": "Increased heart rate and blood pressure."
    },
}


def get_side_effects(drug_name):
    """Get side effects for a given drug."""
    drug_lower = drug_name.strip().lower()
    return DRUG_SIDE_EFFECTS.get(drug_lower, [])


def get_alternatives(drug_name):
    """Get alternative medicines for a given drug."""
    drug_lower = drug_name.strip().lower()
    return DRUG_ALTERNATIVES.get(drug_lower, [])


def get_interactions(drug1, drug2):
    """Check interaction between two drugs."""
    d1, d2 = drug1.strip().lower(), drug2.strip().lower()
    if (d1, d2) in DRUG_INTERACTIONS:
        return DRUG_INTERACTIONS[(d1, d2)]
    if (d2, d1) in DRUG_INTERACTIONS:
        return DRUG_INTERACTIONS[(d2, d1)]
    return None


def get_category(drug_name):
    """Get the therapeutic category of a drug."""
    drug_lower = drug_name.strip().lower()
    for category, drugs in DRUG_CATEGORIES.items():
        if drug_lower in drugs:
            return category
    return "Unknown"


def get_drug_info(drug_name):
    """Get comprehensive information about a drug."""
    drug_lower = drug_name.strip().lower()
    return {
        "name": drug_name,
        "category": get_category(drug_name),
        "side_effects": get_side_effects(drug_name),
        "alternatives": get_alternatives(drug_name),
    }


def get_alternative_scores(drug_name):
    """Get alternatives with confidence scores (0-100)."""
    alternatives = get_alternatives(drug_name)
    scored = []
    for alt in alternatives:
        alt_key = alt.lower()
        base_score = 90
        if alt_key in DRUG_CATEGORIES.get(get_category(drug_name), []):
            base_score = 95
        if get_category(alt_key) == get_category(drug_name):
            base_score += 3
        base_score = min(base_score, 99)
        scored.append((alt, base_score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored


if __name__ == "__main__":
    test_drugs = ["ibuprofen", "cetirizine", "escitalopram", "metformin"]
    for drug in test_drugs:
        info = get_drug_info(drug)
        print(f"\n{drug.upper()}")
        print(f"  Category:    {info['category']}")
        print(f"  Side effects:{info['side_effects']}")
        print(f"  Alternatives:{info['alternatives']}")
        print(f"  Scores:      {get_alternative_scores(drug)}")
