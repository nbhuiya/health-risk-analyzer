import sqlite3

DB_NAME = "health.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        person_name TEXT,  
        age_category TEXT,
        bmi REAL,
        exercise TEXT,
        smoking TEXT,
        alcohol TEXT,
        fruit REAL,
        green REAL,
        fried REAL,
        heart_risk REAL,
        heart_level TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE,
    password TEXT
    )
    """)

    conn.commit()
    conn.close()