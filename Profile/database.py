import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apex_profile.db")


def create_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY,
            name    TEXT NOT NULL,
            age     INTEGER NOT NULL,
            gender  TEXT NOT NULL,
            height  REAL NOT NULL,
            weight  REAL NOT NULL
        )
    """)
    conn.commit()


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    create_tables(conn)
    return conn