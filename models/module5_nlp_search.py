"""
Module 5 – Medicine Search & NLP Processing
TF-IDF vectorization, semantic similarity, tokenization, and drug matching.
"""

import pandas as pd
import numpy as np
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_enhanced.csv")
df = pd.read_csv(DATA_PATH)


def preprocess_text(text):
    """Lowercase, remove punctuation, tokenize by whitespace."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = [t for t in text.split() if len(t) > 2]
    return ' '.join(tokens)


def build_search_engine():
    """Build TF-IDF search index."""
    print("=" * 55)
    print("  MODULE 5 - NLP MEDICINE SEARCH ENGINE")
    print("=" * 55)

    print("\n[1] Preprocessing drug corpus...")
    df['search_text'] = (
        df['drugName'].fillna('') + ' ' +
        df['condition'].fillna('') + ' ' +
        df['review'].fillna('').str[:500]
    )
    df['processed_text'] = df['search_text'].apply(preprocess_text)
    print(f"    Processed {len(df)} records")

    print("[2] Building TF-IDF matrix...")
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(df['processed_text'])
    print(f"    Matrix shape: {tfidf_matrix.shape}")
    print(f"    Vocabulary size: {len(vectorizer.get_feature_names_out())}")

    drug_summary = df.groupby('drugName').agg(
        review_count=('rating', 'count'),
        avg_rating=('rating', 'mean')
    ).reset_index()

    return vectorizer, tfidf_matrix, drug_summary


def search_medicine(query, vectorizer, tfidf_matrix, drug_summary, top_k=10):
    """Search medicines using TF-IDF cosine similarity."""
    query_processed = preprocess_text(query)
    if not query_processed:
        return []

    query_vec = vectorizer.transform([query_processed])
    similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()

    top_indices = similarities.argsort()[::-1][:top_k * 3]
    seen_drugs = set()
    results = []

    for idx in top_indices:
        drug = df.iloc[idx]['drugName']
        if drug in seen_drugs:
            continue
        seen_drugs.add(drug)
        score = round(similarities[idx] * 100, 1)
        if score < 1:
            continue
        drug_info = drug_summary[drug_summary['drugName'] == drug]
        if drug_info.empty:
            continue
        drug_info = drug_info.iloc[0]

        results.append({
            'drug': drug,
            'similarity': score,
            'avg_rating': round(drug_info['avg_rating'], 1),
            'review_count': int(drug_info['review_count']),
        })
        if len(results) >= top_k:
            break

    return results


def main():
    vectorizer, tfidf_matrix, drug_summary = build_search_engine()
    DRUG_NAMES = df['drugName'].unique()
    all_conditions = df['condition'].nunique()

    print("\n[3] NLP Search Engine Ready!")
    print("    Features: TF-IDF, Cosine Similarity, Tokenization")
    print("    Indexed drugs:", len(DRUG_NAMES))
    print("    Unique conditions:", all_conditions)

    while True:
        print("\n" + "-" * 50)
        print("Enter medicine name, condition, or symptom to search")
        print("Type 'exit' to quit")
        query = input("> ").strip()

        if query.lower() == 'exit':
            print("Goodbye!")
            break
        if not query:
            continue

        results = search_medicine(query, vectorizer, tfidf_matrix, drug_summary)

        if not results:
            print(f"\nNo results for '{query}'. Try a different term.")
            continue

        print(f"\nTop {len(results)} results for '{query}':")
        print("-" * 70)
        print(f"{'#':<3} {'Medicine':<25} {'Score':<8} {'Rating':<8} {'Reviews'}")
        print("-" * 70)
        for i, r in enumerate(results, 1):
            print(f"{i:<3} {r['drug']:<25} {r['similarity']:<8} {r['avg_rating']:<8} {r['review_count']}")


if __name__ == "__main__":
    main()
