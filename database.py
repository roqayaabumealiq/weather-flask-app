import sqlite3
from typing import List, Tuple

Row = Tuple[str, float, int, float, str, str]
# (city, temperature_c, humidity, wind_kmph, observed_at, inserted_at)

def init_db(db_path: str) -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT,
            temperature_c REAL,
            humidity INTEGER,
            wind_kmph REAL,
            observed_at TEXT,
            inserted_at TEXT
        )
    """)
    conn.commit(); conn.close()

def insert_weather(db_path: str, city: str, temperature_c: float, humidity: int,
                   wind_kmph: float, observed_at: str, inserted_at: str) -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO weather (city, temperature_c, humidity, wind_kmph, observed_at, inserted_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (city, temperature_c, humidity, wind_kmph, observed_at, inserted_at))
    conn.commit(); conn.close()

def fetch_recent(db_path: str, limit: int = 20) -> List[Row]:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        SELECT city, temperature_c, humidity, wind_kmph, observed_at, inserted_at
        FROM weather
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows

def fetch_all(db_path: str) -> List[Row]:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        SELECT city, temperature_c, humidity, wind_kmph, observed_at, inserted_at
        FROM weather
        ORDER BY id DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows
