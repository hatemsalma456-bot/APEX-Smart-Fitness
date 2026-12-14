
from pathlib import Path
import tomllib
import psycopg

PROJECT_DIR = Path(__file__).resolve().parent.parent
SECRETS_FILE = PROJECT_DIR / ".streamlit" / "secrets.toml"

with open(SECRETS_FILE, "rb") as file:
    secrets = tomllib.load(file)

db_url = secrets["SUPABASE_DB_URL"]

try:
    with psycopg.connect(db_url, connect_timeout=10) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user;")
            database, user = cur.fetchone()

    print("SUCCESS! Supabase connected.")
    print("Database:", database)
    print("Connected user:", user)

except Exception as error:
    print("CONNECTION FAILED:")
    print(type(error).__name__, error)
