from app import app
from models.database import db
from sqlalchemy import inspect


import sqlite3
from app import resolve_database_path

db_path = resolve_database_path()

print("\nDatabase path:", db_path)

conn = sqlite3.connect(db_path)

try:
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    print("\nDatabase tables:")

    for table in tables:
        print("-", table[0])

    print("\nTotal tables:", len(tables))

    cursor.execute("SELECT COUNT(*) FROM student_risk_features")
    print("Student risk feature records:", cursor.fetchone()[0])

finally:
    conn.close()

