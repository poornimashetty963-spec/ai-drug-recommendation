"""
Module 7 – Alternative Medicine Suggestion System
Suggest safer, affordable alternatives with similarity confidence scores.
"""

import pandas as pd
import numpy as np
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.drug_knowledge_base import (
    DRUG_CATEGORIES, get_category, get_alternatives,
    get_alternative_scores, get_side_effects, get_drug_info
)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_enhanced.csv")
df = pd.read_csv(DATA_PATH)

drug_stats = df.groupby('drugName').agg(
    avg_rating=('rating', 'mean'),
    review_count=('rating', 'count')
).reset_index()


def suggest_alternatives(drug_name, top_n=5):
    """Suggest alternative medicines with confidence scores."""
    query = drug_name.strip().lower()

    drug_row = drug_stats[
        drug_stats['drugName'].str.lower().str.strip() == query
    ]

    input_category = get_category(drug_name)
    kb_alternatives = get_alternatives(drug_name)
    kb_scores = get_alternative_scores(drug_name)

    results = []

    for alt_name, kb_score in kb_scores:
        alt_stats = drug_stats[
            drug_stats['drugName'].str.lower().str.strip() == alt_name
        ]
        rating = round(float(alt_stats['avg_rating'].values[0]), 1) if not alt_stats.empty else 7.0
        reviews = int(alt_stats['review_count'].values[0]) if not alt_stats.empty else 0
        alt_se = get_side_effects(alt_name)
        alt_cat = get_category(alt_name)

        results.append({
            'alternative': alt_name.title(),
            'similarity_score': kb_score,
            'avg_rating': rating,
            'review_count': reviews,
            'side_effects': alt_se[:3],
            'category': alt_cat,
            'source': 'Drug Knowledge Base',
        })

    if not drug_row.empty and len(results) < top_n:
        condition_data = df[
            df['drugName'].str.lower().str.strip() == query
        ]['condition'].dropna().unique()

        if len(condition_data) > 0:
            condition = condition_data[0]
            candidates = df[
                (df['condition'] == condition) &
                (~df['drugName'].str.lower().str.strip().isin(
                    [query] + [r['alternative'].lower() for r in results]
                ))
            ]
            alt_ratings = candidates.groupby('drugName')['rating'].mean()
            for med, rating_val in alt_ratings.sort_values(ascending=False).head(3).items():
                med_lower = med.lower().strip()
                med_info = get_drug_info(med_lower)
                score = 70 if med_info['category'] == input_category else 60
                se = get_side_effects(med_lower)
                if med_info['category'] != 'Unknown':
                    score += 10
                results.append({
                    'alternative': med,
                    'similarity_score': min(score, 95),
                    'avg_rating': round(rating_val, 1),
                    'review_count': int(candidates[candidates['drugName'] == med].shape[0]),
                    'side_effects': se[:3],
                    'category': med_info['category'],
                    'source': 'Same Condition (Dataset)',
                })

    results.sort(key=lambda x: x['similarity_score'], reverse=True)
    return results[:top_n]


def main():
    print("=" * 55)
    print("  MODULE 7 - ALTERNATIVE MEDICINE SUGGESTION")
    print("=" * 55)
    print("\n  Suggests safer substitutes with confidence scores")

    while True:
        print("\n" + "-" * 50)
        print("Enter a medicine name to find alternatives")
        print("Type 'exit' to quit")
        inp = input("> ").strip()

        if inp.lower() == 'exit':
            print("Goodbye!")
            break
        if not inp:
            continue

        results = suggest_alternatives(inp)

        if not results:
            print(f"\nNo alternatives found for '{inp}'.")
            continue

        info = get_drug_info(inp)
        cat = info['category']
        se = info['side_effects']

        print(f"\n{'='*60}")
        print(f"  Alternatives for: {inp}")
        print(f"  Category:         {cat}")
        if se:
            print(f"  Side Effects:     {', '.join(se[:4])}")
        print(f"{'='*60}")
        print(f"\n{'#':<3} {'Medicine':<25} {'Score':<8} {'Rating':<8} {'Reviews':<8} {'Source'}")
        print("-" * 75)
        for i, r in enumerate(results, 1):
            se_str = ', '.join(r['side_effects']) if r['side_effects'] else 'N/A'
            print(f"{i:<3} {r['alternative']:<25} {r['similarity_score']:<8} {r['avg_rating']:<8} {r['review_count']:<8} {r['source']}")
            print(f"    Side effects: {se_str}")

        best = results[0]
        print(f"\n  Recommended: {best['alternative']} "
              f"(confidence: {best['similarity_score']}%)")


if __name__ == "__main__":
    main()
