"""
Module 8 - Side-Effect Prediction System
Predicts possible side effects by analyzing medicine reviews.
Extracts side-effect mentions using keyword matching and calculates risk levels.
"""

import pandas as pd
import os
import re

# ---------- Load Dataset ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

df = pd.read_csv(DATA_PATH)

# ---------- Side-Effect Keywords (expanded) ----------
SIDE_EFFECT_KEYWORDS = {
    "Nausea":             ["nausea", "nauseous", "feeling sick", "sick to stomach", "vomit", "throwing up", "upset stomach"],
    "Headache":           ["headache", "head pain", "migraine", "head ache", "pounding head"],
    "Drowsiness":         ["drowsy", "drowsiness", "sleepy", "sleepiness", "sedated", "makes me sleep", "hard to wake"],
    "Dizziness":          ["dizziness", "dizzy", "lightheaded", "light headed", "vertigo", "spinning"],
    "Fatigue":            ["fatigue", "tired", "exhaustion", "lethargic", "weakness", "worn out", "drained", "low energy"],
    "Insomnia":           ["insomnia", "can't sleep", "trouble sleeping", "sleepless", "stay awake", "cannot sleep"],
    "Weight Gain":        ["weight gain", "gained weight", "weight increase", "put on weight", "got fat"],
    "Weight Loss":        ["weight loss", "lost weight", "weight decrease", "dropped weight"],
    "Anxiety":            ["anxiety", "anxious", "panic attack", "nervous", "restless", "uneasy"],
    "Depression":         ["depression", "depressed", "mood swings", "feeling sad", "hopeless", "crying", "emotional"],
    "Dry Mouth":          ["dry mouth", "cottonmouth", "thirst", "dry throat"],
    "Rash":               ["rash", "skin irritation", "hives", "itching", "itchy", "skin reaction"],
    "Bleeding":           ["bleeding", "hemorrhage", "spotting", "blood", "nose bleed"],
    "Loss of Appetite":   ["loss of appetite", "no appetite", "not hungry", "won't eat", "decreased appetite"],
    "Increased Appetite": ["increased appetite", "hungry all the time", "overeating", "constant hunger"],
    "Hair Loss":          ["hair loss", "hair thinning", "balding", "losing hair", "alopecia"],
    "Acne":               ["acne", "breakout", "pimples", "skin break", "zits"],
    "Blurred Vision":     ["blurred vision", "blurry vision", "cannot see clearly", "vision problem"],
    "Constipation":       ["constipation", "constipated", "can't poop", "hard stools", "irregular"],
    "Diarrhea":           ["diarrhea", "diarrhoea", "loose stools", "runny stool", "frequent bowel"],
    "Joint Pain":         ["joint pain", "joint ache", "stiff joints", "arthritis", "bone pain"],
    "Muscle Pain":        ["muscle pain", "muscle ache", "body ache", "sore muscles", "myalgia"],
    "Back Pain":          ["back pain", "back ache", "lower back pain"],
    "Cough":              ["cough", "coughing", "dry cough"],
    "Sore Throat":        ["sore throat", "throat pain", "throat irritation"],
    "Swelling":           ["swelling", "swollen", "edema", "bloating", "puffy"],
    "Numbness":           ["numbness", "tingling", "pins and needles", "numb"],
    "Hot Flashes":        ["hot flash", "hot flush", "sweating", "night sweat", "excessive sweating"],
    "Chest Pain":         ["chest pain", "chest tightness", "heart palpitation", "racing heart"],
    "Shortness of Breath": ["shortness of breath", "difficulty breathing", "can't breathe", "wheezing"],
    "Yeast Infection":    ["yeast infection", "fungal infection", "thrush", "white spots"],
    "Confusion":          ["confusion", "confused", "disoriented", "brain fog", "forgetful"],
    "Tremors":            ["tremors", "shaking", "trembling", "shaky hands"],
    "Allergic Reaction":  ["allergic reaction", "allergy", "hives", "swelling of face", "anaphylaxis"],
    "Memory Loss":        ["memory loss", "forgetful", "forgetting", "poor memory"],
    "Low Libido":         ["low libido", "loss of sex drive", "low sex drive", "decreased libido"],
    "High Blood Pressure": ["high blood pressure", "hypertension", "elevated BP", "high bp"],
    "Low Blood Pressure":  ["low blood pressure", "hypotension", "low bp", "low blood press"],
}

# ---------- Condition-based side effect knowledge base (fallback) ----------
CONDITION_SIDE_EFFECTS = {
    "birth control":   ["Nausea", "Headache", "Weight Gain", "Mood Swings", "Spotting"],
    "adhd":            ["Insomnia", "Loss of Appetite", "Headache", "Anxiety", "Dry Mouth"],
    "depression":      ["Nausea", "Insomnia", "Fatigue", "Weight Gain", "Loss of Libido"],
    "anxiety":         ["Drowsiness", "Fatigue", "Dry Mouth", "Nausea", "Headache"],
    "pain":            ["Drowsiness", "Constipation", "Nausea", "Dizziness", "Dry Mouth"],
    "diabetes":        ["Weight Gain", "Nausea", "Diarrhea", "Headache", "Dizziness"],
    "acne":            ["Dry Mouth", "Nausea", "Dizziness", "Weight Gain", "Mood Swings"],
    "insomnia":        ["Drowsiness", "Dizziness", "Headache", "Fatigue", "Dry Mouth"],
    "high blood pressure": ["Dizziness", "Headache", "Fatigue", "Nausea", "Cough"],
    "asthma":          ["Headache", "Nausea", "Throat Irritation", "Cough", "Yeast Infection"],
    "allergies":       ["Drowsiness", "Dry Mouth", "Dizziness", "Headache", "Fatigue"],
    "thyroid":         ["Weight Gain", "Fatigue", "Hair Loss", "Insomnia", "Anxiety"],
    "antibiotic":      ["Nausea", "Diarrhea", "Rash", "Vomiting", "Loss of Appetite"],
}


def preprocess_text(text):
    """Lowercase and clean text for keyword matching."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return " ".join(text.split())


def find_medicine(medicine_name):
    """Find a medicine in the dataset (case-insensitive)."""
    match = df[df["drugName"].str.lower().str.strip() == medicine_name.lower().strip()]
    return match


def get_drug_condition_category(condition):
    """Map a condition string to one of the known categories."""
    if not isinstance(condition, str):
        return None
    cl = condition.lower().strip()
    for cat in CONDITION_SIDE_EFFECTS:
        if cat in cl or cl in cat:
            return cat
    return None


def predict_side_effects(medicine_name):
    """
    Predict side effects by scanning reviews for known side-effect keywords.
    Falls back to condition-based knowledge base if no review data.
    """
    medicine_data = find_medicine(medicine_name)

    if medicine_data.empty:
        return None

    # Combine all reviews for this medicine
    all_reviews = " ".join(medicine_data["review"].dropna().astype(str))
    total_reviews = len(medicine_data)
    processed_text = preprocess_text(all_reviews)

    results = []

    for side_effect, keywords in SIDE_EFFECT_KEYWORDS.items():
        mention_count = 0
        for keyword in keywords:
            count = len(re.findall(re.escape(keyword), processed_text))
            mention_count += count

        if mention_count == 0:
            continue

        # Risk score: percentage of reviews that mention this side effect
        risk_score = min(round((mention_count / total_reviews) * 100), 95)

        if risk_score >= 3:
            results.append((side_effect, risk_score, mention_count))

    # Sort by risk score descending
    results.sort(key=lambda x: x[1], reverse=True)

    # If no side effects found from reviews, try condition-based fallback
    if not results:
        condition = medicine_data.iloc[0]["condition"]
        cat = get_drug_condition_category(condition)
        if cat:
            for se in CONDITION_SIDE_EFFECTS[cat]:
                # Assign a moderate default risk for condition-based predictions
                results.append((se, 25, 0))
            results.sort(key=lambda x: x[1], reverse=True)

    return results


def display_results(medicine_name, results):
    """Print predicted side effects in a neat table."""
    print(f"\n  Medicine: {medicine_name}\n")

    header = f"{'Side Effect':<22} {'Risk Score':<12} {'Risk Level':<12} {'Mentions'}"
    print("  " + header)
    print("  " + "-" * len(header))

    for side_effect, risk_score, mentions in results:
        if risk_score >= 50:
            risk_level = "HIGH"
        elif risk_score >= 25:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        side_effect_display = side_effect[:20]
        risk_score_display = f"{risk_score}%"
        mentions_display = str(mentions) if mentions > 0 else "N/A"
        print(f"  {side_effect_display:<22} {risk_score_display:<12} {risk_level:<12} {mentions_display}")

    # Show source of prediction
    source = "reviews" if any(m > 0 for _, _, m in results) else "general knowledge (condition-based)"
    print(f"\n  Source: {source}")
    print()


def main():
    print("=" * 51)
    print("  MODULE 8 - SIDE-EFFECT PREDICTION SYSTEM")
    print("=" * 51)

    print("\n  Method 1: Review keyword analysis")
    print("  Method 2: Condition-based knowledge base (fallback)")
    print("  Risk = (% of reviews mentioning the side effect)\n")

    while True:
        print("-" * 51)
        print("Enter a medicine name to predict side effects")
        print("Type 'exit' to quit")
        inp = input("> ").strip()

        if inp.lower() == "exit":
            print("  Goodbye!")
            break
        if not inp:
            continue

        results = predict_side_effects(inp)

        if results is None:
            print(f"\n  Medicine '{inp}' not found in dataset.")
            continue

        if not results:
            print(f"\n  No known side effects detected for '{inp}'.")
            continue

        display_results(inp, results)


if __name__ == "__main__":
    main()
