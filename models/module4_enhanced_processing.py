"""
Module 4 - Enhanced Drug Data Processing
- Side-effect extraction from reviews via keyword matching
- Drug name normalization
- Category enrichment using knowledge base
"""

import pandas as pd
import re
import os

SIDE_EFFECT_KEYWORDS = {
    "nausea": "Nausea", "vomit": "Vomiting", "headache": "Headache",
    "dizzy": "Dizziness", "drows": "Drowsiness", "fatigue": "Fatigue",
    "insomnia": "Insomnia", "weight gain": "Weight Gain",
    "weight loss": "Weight Loss", "anxiety": "Anxiety",
    "depression": "Depression", "rash": "Rash", "itching": "Itching",
    "dry mouth": "Dry Mouth", "constipation": "Constipation",
    "diarrhea": "Diarrhea", "stomach": "Stomach Upset",
    "bleeding": "Bleeding", "hair loss": "Hair Loss",
    "blurred vision": "Blurred Vision", "tremor": "Tremor",
    "sweating": "Sweating", "palpitation": "Palpitations",
    "swelling": "Swelling", "pain": "Pain",
}

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
INPUT_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")
OUTPUT_PATH = os.path.join(DATA_DIR, "drugs_enhanced.csv")


def extract_side_effects(review_text):
    """Extract side-effect mentions from review text using keyword matching."""
    if not isinstance(review_text, str):
        return []
    text_lower = review_text.lower()
    found = set()
    for keyword, display in SIDE_EFFECT_KEYWORDS.items():
        if re.search(r'\b' + re.escape(keyword) + r'\w*', text_lower):
            found.add(display)
    return list(found)


def normalize_drug_name(name):
    """Normalize drug name: lowercase, strip, collapse spaces."""
    if not isinstance(name, str):
        return name
    return re.sub(r'\s+', ' ', name.strip().title())


def main():
    print("=" * 60)
    print("  MODULE 4 - ENHANCED DRUG DATA PROCESSING")
    print("=" * 60)

    df = pd.read_csv(INPUT_PATH)
    print(f"\n[1] Loaded: {len(df)} records, {len(df.columns)} columns")

    df['drugName'] = df['drugName'].apply(normalize_drug_name)
    print("[2] Drug names normalized")

    print("[3] Extracting side effects from reviews...")
    df['extracted_side_effects'] = df['review'].apply(extract_side_effects)
    df['side_effects_count'] = df['extracted_side_effects'].apply(len)
    avg_side_effects = df['side_effects_count'].mean()
    print(f"    Avg side effects per review: {avg_side_effects:.2f}")
    has_side_effects = (df['side_effects_count'] > 0).sum()
    print(f"    Reviews with side effects: {has_side_effects} ({(has_side_effects/len(df))*100:.1f}%)")

    print("[4] Computing drug-level stats...")
    drug_stats = df.groupby('drugName').agg(
        avg_rating=('rating', 'mean'),
        review_count=('rating', 'count'),
        common_side_effects=('extracted_side_effects', lambda x: list(set(
            se for sublist in x for se in sublist
        ))[:10])
    ).reset_index()
    drug_stats['avg_rating'] = drug_stats['avg_rating'].round(2)

    df = df.merge(drug_stats, on='drugName', suffixes=('', '_stats'))

    df.to_csv(OUTPUT_PATH, index=False)
    file_size = os.path.getsize(OUTPUT_PATH) / (1024 * 1024)
    print(f"\n[5] Saved enhanced dataset -> {OUTPUT_PATH} ({file_size:.2f} MB)")

    print("\n[6] Sample drug stats:")
    print(drug_stats.head(10).to_string(index=False))

    print(f"\n{'='*60}")
    print(f"  MODULE 4 COMPLETE")
    print(f"  Total drugs: {drug_stats['drugName'].nunique()}")
    print(f"  Drugs with extracted side effects: {(drug_stats['common_side_effects'].apply(len) > 0).sum()}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
