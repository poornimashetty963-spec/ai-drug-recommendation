"""
Module 6 - AI Drug Recommendation System
Recommends alternative medicines based on the same medical condition.
Ranks recommendations using average rating and number of reviews.
"""

import pandas as pd
import os

# ---------- Load Dataset ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

df = pd.read_csv(DATA_PATH)


def get_drug_condition(drug_name):
    """Find the medical condition associated with a given medicine."""
    match = df[df["drugName"].str.lower().str.strip() == drug_name.lower().strip()]
    if match.empty:
        return None
    return match.iloc[0]["condition"]


def recommend_by_condition(condition, exclude_drug, top_n=5):
    """
    Find medicines used for the same condition.
    Rank them by a recommendation score based on rating and review count.
    """
    # Filter rows matching the condition
    condition_df = df[df["condition"].str.lower().str.strip() == condition.lower().strip()]

    if condition_df.empty:
        return []

    # Aggregate per drug: average rating, review count
    drug_stats = condition_df.groupby("drugName").agg(
        avg_rating=("rating", "mean"),
        review_count=("rating", "count")
    ).reset_index()

    # Exclude the input drug itself
    drug_stats = drug_stats[drug_stats["drugName"].str.lower().str.strip() != exclude_drug.lower().strip()]

    if drug_stats.empty:
        return []

    # Calculate recommendation score = avg_rating * log(1 + review_count)
    # This rewards high ratings while giving a boost to drugs with more reviews
    drug_stats["score"] = round(
        drug_stats["avg_rating"] * (1 + drug_stats["review_count"]).apply(lambda x: __import__("math").log(x)),
        2
    )

    # Sort by score descending and take top N
    drug_stats = drug_stats.sort_values("score", ascending=False).head(top_n)

    # Attach the condition name for display
    drug_stats["condition"] = condition
    drug_stats["avg_rating"] = drug_stats["avg_rating"].round(1)

    return drug_stats[["drugName", "condition", "avg_rating", "review_count", "score"]]


def display_results(results, input_drug):
    """Print recommendations in a clean aligned table."""
    print(f"\n  Top {len(results)} recommendations for '{input_drug}':\n")

    # Column widths: Medicine=35, Condition=25, Rating=10, Reviews=10, Score=10
    header = f"{'Medicine Name':<35} {'Condition':<25} {'Rating':<10} {'Reviews':<10} {'Score'}"
    print("  " + header)
    print("  " + "-" * len(header))

    for _, row in results.iterrows():
        name = row["drugName"]
        if len(name) > 32:
            name = name[:32] + "..."
        cond = row["condition"]
        if len(cond) > 22:
            cond = cond[:22] + "..."
        print(f"  {name:<35} {cond:<25} {row['avg_rating']:<10} {row['review_count']:<10} {row['score']}")

    print()


def main():
    print("=" * 53)
    print("  MODULE 6 - AI DRUG RECOMMENDATION")
    print("=" * 53)

    while True:
        print("\n" + "-" * 53)
        print("Enter a medicine name to get recommendations")
        print("Type 'exit' to quit")
        inp = input("> ").strip()

        if inp.lower() == "exit":
            print("  Goodbye!")
            break
        if not inp:
            continue

        # Step 1: Find the condition for the input drug
        condition = get_drug_condition(inp)

        if condition is None:
            print(f"\n  Medicine '{inp}' not found in the dataset.")
            continue

        print(f"\n  Input medicine: {inp}")
        print(f"  Condition found: {condition}")

        # Step 2: Get recommendations for the same condition
        results = recommend_by_condition(condition, inp)

        if results is None or results.empty:
            print(f"\n  No other medicines found for condition '{condition}'.")
            continue

        display_results(results, inp)


if __name__ == "__main__":
    main()
