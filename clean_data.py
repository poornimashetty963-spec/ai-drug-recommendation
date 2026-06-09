"""
Module 4 - Drug Data Processing
Clean and structure the drug sample dataset.
"""

import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
INPUT_PATH = os.path.join(DATA_DIR, "drugs_sample.csv")
OUTPUT_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

print("=" * 60)
print("  MODULE 4 - DRUG DATA PROCESSING")
print("=" * 60)
print()

# Step 1: Load dataset
print("[1] Loading drugs_sample.csv...")
df = pd.read_csv(INPUT_PATH)
print(f"    Shape: {df.shape}")
print(f"    Columns: {list(df.columns)}")
print()

# Step 2: Display first 5 rows
print("[2] First 5 records:")
print(df.head())
print()

# Step 3: Check missing values
print("[3] Missing values report:")
missing = df.isnull().sum()
missing_pct = (df.isnull().sum() / len(df)) * 100
missing_report = pd.DataFrame({"Count": missing, "Percentage": missing_pct.round(2)})
print(missing_report)
print()

# Step 4: Check duplicate records
print("[4] Duplicate records report:")
dup_count = df.duplicated().sum()
print(f"    Duplicate rows: {dup_count}")
print()

# Step 5: Remove duplicate rows
print("[5] Removing duplicate rows...")
df = df.drop_duplicates()
print(f"    Shape after dedup: {df.shape}")
print()

# Step 6: Handle missing values
print("[6] Handling missing values...")
before_fill = df.isnull().sum().sum()
for col in df.columns:
    if df[col].dtype == "object":
        df[col] = df[col].fillna("Unknown")
    else:
        df[col] = df[col].fillna(0)
after_fill = df.isnull().sum().sum()
print(f"    Missing values before: {before_fill}")
print(f"    Missing values after:  {after_fill}")
print()

# Step 7: Save cleaned dataset
print("[7] Saving cleaned dataset...")
df.to_csv(OUTPUT_PATH, index=False)
file_size_kb = os.path.getsize(OUTPUT_PATH) / 1024
print(f"    Saved -> {OUTPUT_PATH} ({file_size_kb:.2f} KB)")
print()

# Step 8: Final summary
print("[8] Final dataset summary:")
print(f"    Rows:    {df.shape[0]}")
print(f"    Columns: {df.shape[1]}")
print(f"    Column names: {list(df.columns)}")
print(f"    Missing values: {df.isnull().sum().sum()}")
print(f"    Duplicates:     {df.duplicated().sum()}")
print()

print("=" * 60)
print("  MODULE 4 COMPLETE")
print("=" * 60)
