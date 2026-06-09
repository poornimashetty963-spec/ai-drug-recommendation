"""
Create a representative sample dataset (8,000-10,000 records)
from the full UCI ML Drug Review Dataset for the AI Drug Recommendation System.
"""

import pandas as pd
import numpy as np
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
TRAIN_PATH = os.path.join(DATA_DIR, "drugsComTrain_raw.csv")
TEST_PATH = os.path.join(DATA_DIR, "drugsComTest_raw.csv")
SAMPLE_PATH = os.path.join(DATA_DIR, "drugs_sample.csv")
REPORT_DIR = os.path.join(os.path.dirname(__file__), "docs")
os.makedirs(REPORT_DIR, exist_ok=True)

TARGET_SAMPLE_SIZE = 9000

def main():
    print("=" * 70)
    print("  CREATE REPRESENTATIVE DRUG DATASET SAMPLE")
    print("=" * 70)
    print()

    # Step 1: Load both datasets
    print("[1] Loading full datasets...")
    df_train = pd.read_csv(TRAIN_PATH)
    df_test = pd.read_csv(TEST_PATH)
    total_original = len(df_train) + len(df_test)
    print(f"    Train: {len(df_train):,} records")
    print(f"    Test:  {len(df_test):,} records")
    print(f"    Total: {total_original:,} records")
    print()

    # Step 2: Combine into single dataframe
    print("[2] Combining train + test datasets...")
    df = pd.concat([df_train, df_test], ignore_index=True)
    print(f"    Combined: {len(df):,} records")
    print()

    # Step 3: Remove duplicates
    print("[3] Removing duplicate records...")
    before_dedup = len(df)
    df = df.drop_duplicates()
    dup_removed = before_dedup - len(df)
    print(f"    Duplicates removed: {dup_removed}")
    print(f"    After dedup: {len(df):,} records")
    print()

    # Step 4: Handle missing values
    print("[4] Handling missing values...")
    missing_before = df.isnull().sum().sum()
    print(f"    Total missing values before: {missing_before}")

    # Drop rows where condition is missing (only 0.56% of data)
    rows_before = len(df)
    df = df.dropna(subset=["condition"])
    rows_dropped = rows_before - len(df)
    print(f"    Dropped {rows_dropped} rows with missing 'condition'")
    print(f"    After cleanup: {len(df):,} records")
    print()

    # Step 5: Stratified sampling by condition
    print(f"[5] Creating stratified sample (~{TARGET_SAMPLE_SIZE:,} records)...")

    # Calculate sampling fraction
    sample_frac = TARGET_SAMPLE_SIZE / len(df)
    print(f"    Sampling fraction: {sample_frac:.4f} ({sample_frac*100:.2f}%)")

    # Stratified sampling: preserve condition distribution
    # Calculate sample count per condition
    cond_counts = df["condition"].value_counts()
    sample_counts = (cond_counts * sample_frac).astype(int).clip(lower=1)
    # Ensure total is within 8K-10K
    while sample_counts.sum() > 10000:
        sample_counts = sample_counts - 1
        sample_counts = sample_counts.clip(lower=1)
    while sample_counts.sum() < 8000:
        mask = sample_counts < cond_counts
        sample_counts[mask] = sample_counts[mask] + 1

    sampled_dfs = []
    for cond, n in sample_counts.items():
        cond_df = df[df["condition"] == cond]
        n = min(n, len(cond_df))
        sampled_dfs.append(cond_df.sample(n=n, random_state=42))

    df_sample = pd.concat(sampled_dfs, ignore_index=True)

    # If we got slightly more/less than target, adjust
    actual_size = len(df_sample)
    print(f"    Sampled: {actual_size:,} records")

    # Ensure we're in the 8,000-10,000 range; adjust if needed
    if actual_size < 8000:
        extra_needed = 8000 - actual_size
        df_remainder = df.drop(df_sample.index)
        extra = df_remainder.sample(n=min(extra_needed, len(df_remainder)), random_state=42)
        df_sample = pd.concat([df_sample, extra])
        print(f"    Added {len(extra)} more records to reach minimum target")
    elif actual_size > 10000:
        df_sample = df_sample.sample(n=10000, random_state=42)
        print(f"    Trimmed to 10,000 records")

    print(f"    Final sample size: {len(df_sample):,} records")
    print()

    # Step 6: Reset index
    df_sample = df_sample.reset_index(drop=True)

    # Step 7: Basic cleanup
    print("[6] Final cleanup...")
    # Trim whitespace from text columns
    for col in ["drugName", "condition", "review"]:
        df_sample[col] = df_sample[col].str.strip()
    print("    Stripped whitespace from text columns")
    print()

    # Step 8: Save sample
    print(f"[7] Saving sample to {SAMPLE_PATH}...")
    df_sample.to_csv(SAMPLE_PATH, index=False)
    file_size_mb = os.path.getsize(SAMPLE_PATH) / (1024 * 1024)
    print(f"    Saved: {file_size_mb:.2f} MB")
    print()

    # Step 9: Display summary
    print("=" * 70)
    print("  SAMPLE DATASET SUMMARY")
    print("=" * 70)
    print(f"  Original total records:  {total_original:>10,}")
    print(f"  Sampled records:         {len(df_sample):>10,}")
    print(f"  Columns:                 {len(df_sample.columns):>10}")
    print(f"  Column names:            {list(df_sample.columns)}")
    print()

    # Show distribution by condition (top 15)
    print("  Top 15 conditions in sample:")
    cond_counts = df_sample["condition"].value_counts().head(15)
    for cond, count in cond_counts.items():
        pct = count / len(df_sample) * 100
        print(f"    {cond:35s} {count:>5} ({pct:.1f}%)")
    print()

    # Show rating distribution
    print("  Rating distribution in sample:")
    rating_dist = df_sample["rating"].value_counts().sort_index()
    for r, c in rating_dist.items():
        print(f"    Rating {r:>2}: {c:>5} ({c/len(df_sample)*100:.1f}%)")
    print()

    # Show drug count
    print(f"  Unique drugs:      {df_sample['drugName'].nunique():>5}")
    print(f"  Unique conditions: {df_sample['condition'].nunique():>5}")
    print(f"  Missing values:    {df_sample.isnull().sum().sum():>5}")
    print(f"  Duplicates:        {df_sample.duplicated().sum():>5}")
    print()

    # Step 10: Save report
    report_path = os.path.join(REPORT_DIR, "dataset_sample_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("SAMPLE DATASET REPORT\n")
        f.write("=" * 50 + "\n")
        f.write(f"Original total records: {total_original:,}\n")
        f.write(f"Sampled records:        {len(df_sample):,}\n")
        f.write(f"Columns:                {len(df_sample.columns)}\n")
        f.write(f"Column names:           {list(df_sample.columns)}\n")
        f.write(f"Unique drugs:           {df_sample['drugName'].nunique()}\n")
        f.write(f"Unique conditions:      {df_sample['condition'].nunique()}\n")
        f.write(f"Missing values:         {df_sample.isnull().sum().sum()}\n")
        f.write(f"Duplicates:             {df_sample.duplicated().sum()}\n")
        f.write(f"File size (MB):         {file_size_mb:.2f}\n")
    print(f"[SAVED] Report -> {report_path}")
    print()

    print("=" * 70)
    print("  SAMPLE DATASET CREATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
