
from pathlib import Path
import sqlite3
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "generated"

# Output files
JSON_DIR = DATA_DIR / "json"
DB_PATH = DATA_DIR / "seed_data.db"

JSON_DIR.mkdir(parents=True, exist_ok=True)

# Find all generated CSV files
csv_files = sorted(DATA_DIR.glob("*.csv"))

# Create SQLite database
connection = sqlite3.connect(DB_PATH)

try:
    for csv_file in csv_files:
        print(f"Exporting: {csv_file.name}")

        df = pd.read_csv(csv_file)

        # Export JSON
        json_path = JSON_DIR / f"{csv_file.stem}.json"
        df.to_json(
            json_path,
            orient="records",
            indent=2,
            date_format="iso"
        )

        # Export SQLite table
        table_name = csv_file.stem
        df.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False,
            chunksize=10000
        )

        print(f"  JSON: {json_path.name}")
        print(f"  SQLite table: {table_name}")

finally:
    connection.close()

print("\nJSON and SQLite exports completed!")
print(f"JSON folder: {JSON_DIR}")
print(f"SQLite database: {DB_PATH}")
