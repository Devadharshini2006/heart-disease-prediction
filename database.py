import sqlite3

conn = sqlite3.connect("predictions.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prediction TEXT,
    risk_score REAL,
    risk_level TEXT
)
""")

conn.commit()

conn.close()

print("Database Created Successfully!")