"""
Module 6 – Drug Recommendation Engine
Content-based filtering with similarity scores, therapeutic category, and rating.
"""

import pandas as pd
import numpy as np
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.drug_knowledge_base import (
    DRUG_CATEGORIES, get_category, get_side_effects, get_drug_info
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_enhanced.csv")
df = pd.read_csv(DATA_PATH)


def preprocess_text(text):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return ' '.join([w for w in text.split() if len(w) > 2])


def build_recommendation_index():
    """Build TF-IDF index grouped by drug name for recommendations."""
    drug_reviews = df.groupby('drugName')['review'].apply(
        lambda x: ' '.join(x.dropna().astype(str))
    ).reset_index()
    drug_reviews.columns = ['drugName', 'combined_reviews']

    drug_reviews['processed'] = drug_reviews['combined_reviews'].apply(preprocess_text)

    vectorizer = TfidfVectorizer(max_features=2000, ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(drug_reviews['processed'])

    drug_stats = df.groupby('drugName').agg(
        avg_rating=('rating', 'mean'),
        review_count=('rating', 'count')
    ).reset_index()

    return drug_reviews, vectorizer, tfidf_matrix, drug_stats


def get_drug_category_in(drug_name):
    """Check which category a drug belongs to."""
    dl = drug_name.strip().lower()
    for cat, drugs in DRUG_CATEGORIES.items():
        if dl in drugs:
            return cat
    return None


def recommend_similar_drugs(drug_name, drug_reviews, vectorizer, tfidf_matrix,
                            drug_stats, top_n=5):
    """Recommend similar drugs using TF-IDF + category + rating."""
    query = drug_name.strip().lower()
    drug_row = drug_reviews[drug_reviews['drugName'].str.lower().str.strip() == query]

    if drug_row.empty:
        print(f"\nMedicine '{drug_name}' not found in dataset.")
        alt_info = get_drug_info(drug_name)
        if alt_info['category'] != 'Unknown':
            print(f"Category: {alt_info['category']}")
            print(f"Known alternatives: {alt_info['alternatives']}")
        return

    drug_idx = drug_row.index[0]
    query_vec = tfidf_matrix[drug_idx]
    similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()

    similar_indices = similarities.argsort()[::-1]
    input_drug_name = drug_reviews.iloc[drug_idx]['drugName']
    input_category = get_drug_category_in(input_drug_name)

    seen = set()
    results = []

    for idx in similar_indices:
        candidate = drug_reviews.iloc[idx]['drugName']
        if candidate.lower() == query:
            continue
        if candidate in seen:
            continue
        seen.add(candidate)

        sim_score = round(similarities[idx] * 100, 1)

        cat = get_drug_category_in(candidate)
        same_category = cat == input_category and input_category is not None

        stats = drug_stats[drug_stats['drugName'] == candidate]
        if stats.empty:
            continue

        rating = round(float(stats['avg_rating'].values[0]), 1)
        reviews = int(stats['review_count'].values[0])

        final_score = sim_score
        if same_category:
            final_score = min(final_score + 10, 99)
        final_score = round(final_score, 1)

        results.append({
            'drug': candidate,
            'similarity': final_score,
            'rating': rating,
            'reviews': reviews,
            'type': "Same Category" if same_category else "Similar Reviews",
        })

        if len(results) >= top_n * 2:
            break

    results.sort(key=lambda x: (x['type'] == "Same Category", x['similarity']), reverse=True)
    return results[:top_n]


def main():
    print("=" * 55)
    print("  MODULE 6 - DRUG RECOMMENDATION ENGINE")
    print("=" * 55)

    drug_reviews, vectorizer, tfidf_matrix, drug_stats = build_recommendation_index()
    print(f"\n  Drugs indexed: {len(drug_reviews)}")
    print(f"  TF-IDF matrix: {tfidf_matrix.shape}")

    while True:
        print("\n" + "-" * 50)
        print("Enter a medicine name for recommendations")
        print("Type 'exit' to quit")
        inp = input("> ").strip()

        if inp.lower() == 'exit':
            print("Goodbye!")
            break
        if not inp:
            continue

        results = recommend_similar_drugs(
            inp, drug_reviews, vectorizer, tfidf_matrix, drug_stats
        )

        if not results:
            print(f"\nNo similar medicines found for '{inp}'.")
            continue

        print(f"\nRecommendations for '{inp}':")
        total_width = 93
        print("-" * total_width)
        print(f"{'#':<3} {'Medicine':<40} {'Score':<10} {'Rating':<10} {'Reviews':<10} {'Type':<20}")
        print("-" * total_width)
        for i, r in enumerate(results, 1):
            med = r['drug']
            if len(med) > 40:
                med = med[:37] + "..."
            print(f"{i:<3} {med:<40} {r['similarity']:<10} {r['rating']:<10} {r['reviews']:<10} {r['type']:<20}")

        info = get_drug_info(inp)
        if info['side_effects']:
            print(f"\n  Known side effects: {', '.join(info['side_effects'][:5])}")
        if info['alternatives']:
            print(f"  Known alternatives: {', '.join(info['alternatives'][:5])}")


if __name__ == "__main__":
    main()
