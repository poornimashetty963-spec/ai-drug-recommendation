"""
Load the drugs_cleaned.csv dataset into MySQL.
Run this AFTER importing schema.sql and import_data.sql in MySQL Workbench.

Usage:
  python database/load_csv_to_mysql.py --host localhost --user root --password yourpass
"""

import os
import sys
import argparse
import pandas as pd
from sqlalchemy import create_engine, text

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")


def main():
    parser = argparse.ArgumentParser(description="Load CSV drug data into MySQL")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--user", default="root")
    parser.add_argument("--password", default="")
    parser.add_argument("--database", default="drug_recommendation")
    args = parser.parse_args()

    conn_str = f"mysql+pymysql://{args.user}:{args.password}@{args.host}:{args.port}/{args.database}"
    engine = create_engine(conn_str, echo=False)

    print(f"Connecting to MySQL at {args.host}:{args.port}/{args.database}...")
    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM drugs"))
        count = result.scalar()
        print(f"  Current drugs in table: {count}")

    print(f"Loading CSV from {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH)
    print(f"  CSV rows: {len(df)}")

    print("Inserting drugs from CSV (skipping duplicates)...")
    inserted = 0
    skipped = 0
    with engine.begin() as conn:
        for _, row in df.iterrows():
            name = str(row.get("drugName", "")).strip()
            if not name:
                continue
            name_lower = name.lower()
            cond = str(row.get("condition", "")) if pd.notna(row.get("condition")) else ""
            rating = float(row.get("rating", 0)) if pd.notna(row.get("rating")) else 0.0

            result = conn.execute(
                text("SELECT id FROM drugs WHERE name_lower = :name_lower"),
                {"name_lower": name_lower}
            )
            if result.first():
                skipped += 1
                continue

            conn.execute(
                text("""
                    INSERT INTO drugs (name, name_lower, `condition`, avg_rating, review_count)
                    VALUES (:name, :name_lower, :cond, :rating, 1)
                """),
                {"name": name, "name_lower": name_lower, "cond": cond, "rating": rating}
            )
            inserted += 1

    print(f"  Inserted: {inserted}, Skipped (duplicates): {skipped}")

    with engine.connect() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM drugs"))
        total = result.scalar()
        print(f"\nTotal drugs in database: {total}")
        print("Done!")

    engine.dispose()


if __name__ == "__main__":
    main()
