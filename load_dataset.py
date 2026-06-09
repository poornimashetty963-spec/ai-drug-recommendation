"""
Module 3 - Drug Dataset Collection
Loads and analyzes the UCI ML Drug Review dataset.
"""

import pandas as pd
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
TRAIN_PATH = os.path.join(DATA_DIR, "drugsComTrain_raw.csv")
TEST_PATH = os.path.join(DATA_DIR, "drugsComTest_raw.csv")
REPORT_DIR = os.path.join(os.path.dirname(__file__), "docs")
os.makedirs(REPORT_DIR, exist_ok=True)

def load_and_explore(filepath, label):
    print(f"{'='*70}")
    print(f"  {label}")
    print(f"{'='*70}")
    print(f"File: {filepath}")
    print()

    df = pd.read_csv(filepath)
    show_dataframe_summary(df, label)
    return df

def show_dataframe_summary(df, label):
    # Record count & column count
    rows, cols = df.shape
    print(f"[INFO] Number of records (rows): {rows}")
    print(f"[INFO] Number of columns:       {cols}")
    print()

    # Column names
    print("[INFO] Column names:")
    for i, col in enumerate(df.columns, 1):
        print(f"       {i}. {col}")
    print()

    # First 5 rows
    print("[INFO] First 5 rows:")
    print(df.head())
    print()

    # Data types
    print("[INFO] Data types:")
    print(df.dtypes)
    print()

    # Missing values
    print("[INFO] Missing values per column:")
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df)) * 100
    missing_table = pd.DataFrame({"Missing Count": missing, "Missing %": missing_pct.round(2)})
    print(missing_table[missing_table["Missing Count"] > 0] if missing.sum() > 0 else "       No missing values found.")
    print()

    # Duplicate records
    dup_count = df.duplicated().sum()
    print(f"[INFO] Duplicate records: {dup_count}")
    print()

    # Save summary to report
    report_path = os.path.join(REPORT_DIR, f"dataset_summary_{label.replace(' ','_')}.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"Dataset Summary - {label}\n")
        f.write(f"{'='*50}\n")
        f.write(f"File: {TRAIN_PATH if 'Train' in label else TEST_PATH}\n")
        f.write(f"Records: {rows}\n")
        f.write(f"Columns: {cols}\n\n")
        f.write(f"Column Names:\n")
        for col in df.columns:
            f.write(f"  - {col}\n")
        f.write(f"\nData Types:\n{df.dtypes.to_string()}\n\n")
        f.write(f"Missing Values:\n{missing_table.to_string()}\n\n")
        f.write(f"Duplicate Records: {dup_count}\n")
    print(f"[SAVED] Summary report -> {report_path}")
    print()

def main():
    print()
    print("=" * 70)
    print("  MODULE 3 - DRUG DATASET COLLECTION")
    print("  UCI ML Drug Review Dataset")
    print("=" * 70)
    print()

    # 1. Load train dataset
    df_train = load_and_explore(TRAIN_PATH, "TRAIN DATASET")

    # 2. Load test dataset
    df_test = load_and_explore(TEST_PATH, "TEST DATASET")

    # 3. Combined summary
    print(f"{'='*70}")
    print("  COMBINED DATASET SUMMARY")
    print(f"{'='*70}")
    total_rows = len(df_train) + len(df_test)
    total_cols = len(df_train.columns)
    print(f"[INFO] Total records (Train + Test): {total_rows}")
    print(f"[INFO] Total columns:                {total_cols}")
    print(f"[INFO] Train / Test split:           {len(df_train)} / {len(df_test)}")
    print()

    # Save combined report
    combined_report = os.path.join(REPORT_DIR, "dataset_summary_combined.txt")
    with open(combined_report, "w", encoding="utf-8") as f:
        f.write("COMBINED DATASET SUMMARY\n")
        f.write(f"{'='*50}\n")
        f.write(f"Total records (Train + Test): {total_rows}\n")
        f.write(f"Total columns:               {total_cols}\n")
        f.write(f"Train records:               {len(df_train)}\n")
        f.write(f"Test records:                {len(df_test)}\n")
    print(f"[SAVED] Combined report -> {combined_report}")
    print()

    print("=" * 70)
    print("  MODULE 3 COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()
