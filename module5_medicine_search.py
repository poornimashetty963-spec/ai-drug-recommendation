"""
Module 5 – Medicine Search & NLP Processing
TF-IDF + Cosine Similarity based medicine search engine.
Searches across drug name, condition, and review text.
"""

import pandas as pd
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------- Load Dataset ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")
df = pd.read_csv(DATA_PATH)


# ---------- Text Preprocessing ----------
def preprocess(text):
    """Lowercase, remove punctuation, collapse extra spaces."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = " ".join(text.split())
    return text


# ---------- Build Search Index ----------
def build_search_index():
    """Combine drugName, condition, and review into one searchable text field."""
    df["search_text"] = (
        df["drugName"].fillna("") + " " +
        df["condition"].fillna("") + " " +
        df["review"].fillna("")
    )
    df["processed"] = df["search_text"].apply(preprocess)

    # Build TF-IDF matrix (no max_features limit to keep rare drug names)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(df["processed"])

    # Compute per-drug stats
    drug_stats = df.groupby("drugName").agg(
        avg_rating=("rating", "mean"),
        review_count=("rating", "count")
    ).reset_index()

    return vectorizer, tfidf_matrix, drug_stats


# ---------- Search Function ----------
def search(query, vectorizer, tfidf_matrix, drug_stats, top_k=5):
    """Rank drugs by cosine similarity between query and combined text."""
    query_proc = preprocess(query)
    if not query_proc:
        return []

    query_vec = vectorizer.transform([query_proc])
    similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()

    # Get top-k × 3 candidates then deduplicate by drug name
    top_indices = similarities.argsort()[::-1][:top_k * 5]
    seen = set()
    results = []

    for idx in top_indices:
        drug = df.iloc[idx]["drugName"]
        cond = df.iloc[idx]["condition"]
        if drug in seen:
            continue
        seen.add(drug)
        score = round(similarities[idx] * 100, 1)
        if score < 1:
            continue
        row = drug_stats[drug_stats["drugName"] == drug]
        if row.empty:
            continue

        results.append({
            "drug": drug,
            "condition": cond if pd.notna(cond) else "N/A",
            "score": score,
            "rating": round(float(row["avg_rating"].values[0]), 1),
            "reviews": int(row["review_count"].values[0]),
        })
        if len(results) >= top_k:
            break

    return results


# ---------- Display Results ----------
def display_results(results, query):
    """Print results in a clean aligned table."""
    print(f"\nTop {len(results)} Results\n")
    # Column widths
    print(f"{'Medicine Name':<40} {'Condition':<20} {'Score':<8} {'Rating':<8} {'Reviews'}")
    print("-" * 90)

    for r in results:
        name = r["drug"]
        if len(name) > 37:
            name = name[:37] + "..."
        condition = r["condition"]
        if len(condition) > 18:
            condition = condition[:18] + "..."
        print(f"{name:<40} {condition:<20} {r['score']:<8} {r['rating']:<8} {r['reviews']}")

    print()

    # Print matched condition if available
    first_cond = results[0]["condition"]
    if first_cond != "N/A":
        print(f"  Condition matched: {first_cond}")


# ---------- Main Loop ----------
def main():
    print("=" * 53)
    print("  MODULE 5 \u2013 MEDICINE SEARCH & NLP PROCESSING")
    print("=" * 53)

    print("\nBuilding TF-IDF search index...")
    vectorizer, tfidf_matrix, drug_stats = build_search_index()
    print(f"  Drugs indexed: {df['drugName'].nunique()}")
    print(f"  TF-IDF matrix: {tfidf_matrix.shape}")
    print("  Features: TF-IDF Vectorization, Cosine Similarity")
    print("  Search by: medicine name, condition, symptom\n")

    while True:
        print("-" * 53)
        print("Enter medicine, condition, or symptom")
        print("Type 'exit' to quit")
        query = input("> ").strip()

        if query.lower() == "exit":
            print("Goodbye!")
            break
        if not query:
            continue

        results = search(query, vectorizer, tfidf_matrix, drug_stats)

        if not results:
            print("\n  No matching medicines found.")
            continue

        display_results(results, query)


if __name__ == "__main__":
    main()
