
import sqlite3

db_path = "data/generated/seed_data.db"

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

tables = cursor.execute(
    "SELECT name FROM sqlite_master "
    "WHERE type='table' ORDER BY name"
).fetchall()

print("\n========== SQLITE DATABASE VERIFICATION ==========")

print("Total tables:", len(tables))

for (table_name,) in tables:
    count = cursor.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]

    print(f"{table_name}: {count:,} records")

connection.close()

print("\nSUCCESS: SQLite database verification completed!")
