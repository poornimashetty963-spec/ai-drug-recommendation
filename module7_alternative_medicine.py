"""
Module 7 - Alternative Medicine Suggestion System
Suggests alternative medicines used for the same medical condition.
Uses simple pandas grouping without complex ML models.
"""

import pandas as pd
import os

# ---------- Load Dataset ----------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

df = pd.read_csv(DATA_PATH)


def find_medicine(medicine_name):
    """Search for a medicine in the dataset (case-insensitive)."""
    match = df[df["drugName"].str.lower().str.strip() == medicine_name.lower().strip()]
    return match


def get_alternatives(condition, exclude_drug, top_n=5):
    """
    Find other medicines used for the same condition.
    Exclude the entered drug and return top N by average rating and review count.
    """
    # Filter rows matching the condition
    condition_df = df[df["condition"].str.lower().str.strip() == condition.lower().strip()]

    if condition_df.empty:
        return pd.DataFrame()

    # Aggregate per drug: average rating and number of reviews
    drug_stats = condition_df.groupby("drugName").agg(
        avg_rating=("rating", "mean"),
        review_count=("rating", "count")
    ).reset_index()

    # Remove the entered medicine from the list
    drug_stats = drug_stats[drug_stats["drugName"].str.lower().str.strip() != exclude_drug.lower().strip()]

    if drug_stats.empty:
        return pd.DataFrame()

    # Sort by review count first (popularity), then by rating
    drug_stats = drug_stats.sort_values(
        ["review_count", "avg_rating"], ascending=[False, False]
    ).head(top_n)

    # Round rating for display
    drug_stats["avg_rating"] = drug_stats["avg_rating"].round(1)
    drug_stats["condition"] = condition

    return drug_stats[["drugName", "condition", "avg_rating", "review_count"]]


def display_alternatives(alternatives, medicine_name, condition):
    """Print alternative medicines in a neat table."""
    print(f"\n  Entered medicine   : {medicine_name}")
    print(f"  Detected condition : {condition}")
    print(f"\n  Top {len(alternatives)} alternative medicines:\n")

    # Column widths: Medicine=35, Condition=25, Rating=10, Reviews=10
    header = f"{'Medicine Name':<35} {'Condition':<25} {'Rating':<10} {'Reviews'}"
    print("  " + header)
    print("  " + "-" * len(header))

    for _, row in alternatives.iterrows():
        name = row["drugName"]
        if len(name) > 32:
            name = name[:32] + "..."
        cond = row["condition"]
        if len(cond) > 22:
            cond = cond[:22] + "..."
        print(f"  {name:<35} {cond:<25} {row['avg_rating']:<10} {row['review_count']}")

    print()


def main():
    print("=" * 51)
    print("  MODULE 7 - ALTERNATIVE MEDICINE SUGGESTION SYSTEM")
    print("=" * 51)

    while True:
        print("\n" + "-" * 51)
        print("Enter a medicine name to find alternatives")
        print("Type 'exit' to quit")
        inp = input("> ").strip()

        if inp.lower() == "exit":
            print("  Goodbye!")
            break
        if not inp:
            continue

        # Look up the entered medicine
        match = find_medicine(inp)

        if match.empty:
            print("\n  Medicine not found in dataset.")
            continue

        # Get the condition associated with this medicine
        condition = match.iloc[0]["condition"]

        # Find alternative medicines for the same condition
        alternatives = get_alternatives(condition, inp)

        if alternatives.empty:
            print(f"\n  Entered medicine   : {inp}")
            print(f"  Detected condition : {condition}")
            print("\n  No alternative medicines found for this condition.")
            continue

        display_alternatives(alternatives, inp, condition)


if __name__ == "__main__":
    main()
