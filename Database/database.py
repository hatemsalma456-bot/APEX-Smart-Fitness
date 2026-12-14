
import os
import sqlite3
import tomllib
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
DB_PATH = BASE_DIR / "apex.db"


# =========================================================
# DATABASE SETTINGS
# =========================================================

def get_database_settings():
    mode = os.getenv("DATABASE_MODE")
    db_url = os.getenv("SUPABASE_DB_URL")

    secrets_file = PROJECT_DIR / ".streamlit" / "secrets.toml"

    if secrets_file.exists():
        with open(secrets_file, "rb") as file:
            secrets = tomllib.load(file)

        mode = mode or secrets.get("DATABASE_MODE", "sqlite")
        db_url = db_url or secrets.get("SUPABASE_DB_URL")
    else:
        mode = mode or "sqlite"

    return mode.lower(), db_url


# =========================================================
# HYBRID ROW
# =========================================================

class HybridRow(tuple):
    """Supports both row[0] and row['column_name']."""

    def __new__(cls, values, columns):
        obj = super().__new__(cls, values)
        obj._columns = columns
        return obj

    def __getitem__(self, key):
        if isinstance(key, str):
            key = self._columns.index(key)

        return super().__getitem__(key)

    def keys(self):
        return self._columns


# =========================================================
# POSTGRESQL CURSOR ADAPTER
# =========================================================

class CursorAdapter:

    def __init__(self, cursor):
        self.cursor = cursor

    @property
    def description(self):
        return self.cursor.description

    @property
    def rowcount(self):
        return self.cursor.rowcount

    @property
    def lastrowid(self):
        return getattr(self.cursor, "lastrowid", None)

    def execute(self, sql, params=()):
        sql = sql.replace("?", "%s")
        self.cursor.execute(sql, tuple(params))
        return self

    def executemany(self, sql, params):
        sql = sql.replace("?", "%s")
        self.cursor.executemany(sql, params)
        return self

    def fetchone(self):
        row = self.cursor.fetchone()

        if row is None:
            return None

        columns = [
            column.name for column in self.cursor.description
        ]

        return HybridRow(
            [row[column] for column in columns],
            columns
        )

    def fetchall(self):
        rows = self.cursor.fetchall()

        if not rows:
            return []

        columns = [
            column.name for column in self.cursor.description
        ]

        return [
            HybridRow(
                [row[column] for column in columns],
                columns
            )
            for row in rows
        ]


# =========================================================
# POSTGRESQL CONNECTION ADAPTER
# =========================================================

class PostgresConnectionAdapter:

    def __init__(self, connection):
        self.connection = connection
        self.is_postgres = True

    def execute(self, sql, params=()):
        cursor = self.connection.cursor()
        return CursorAdapter(cursor).execute(sql, params)

    def executemany(self, sql, params):
        cursor = self.connection.cursor()
        return CursorAdapter(cursor).executemany(sql, params)

    def cursor(self):
        return CursorAdapter(self.connection.cursor())

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()


# =========================================================
# CONNECTION
# =========================================================

def connect_db():

    mode, db_url = get_database_settings()

    if mode == "postgres":

        if not db_url:
            raise RuntimeError(
                "SUPABASE_DB_URL is missing from secrets."
            )

        import psycopg
        from psycopg.rows import dict_row

        connection = psycopg.connect(
            db_url,
            connect_timeout=10,
            row_factory=dict_row
        )

        return PostgresConnectionAdapter(connection)

    if mode != "sqlite":
        raise ValueError(
            f"Unknown DATABASE_MODE: {mode}"
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# =========================================================
# CREATE TABLES
# =========================================================

def create_tables():

    conn = connect_db()

    try:

        if getattr(conn, "is_postgres", False):
            return

        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            name TEXT,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )""")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS fitness_profiles (
            profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            age INTEGER,
            gender TEXT,
            height REAL,
            weight REAL,
            activity_level TEXT,
            fitness_goal TEXT,
            FOREIGN KEY (user_id)
                REFERENCES users(user_id) ON DELETE CASCADE
        )""")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS exercises (
            exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
            exercise_name TEXT NOT NULL UNIQUE,
            target_muscle TEXT NOT NULL,
            description TEXT
        )""")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS workout_plans (
            plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            training_days INTEGER,
            workout_split TEXT,
            calories_target REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)
                REFERENCES users(user_id) ON DELETE CASCADE
        )""")

        cur.execute("""
        CREATE TABLE IF NOT EXISTS plan_exercises (
            plan_exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id INTEGER NOT NULL,
            exercise_id INTEGER NOT NULL,
            workout_day TEXT,
            sets INTEGER,
            reps INTEGER,
            FOREIGN KEY (plan_id)
                REFERENCES workout_plans(plan_id) ON DELETE CASCADE,
            FOREIGN KEY (exercise_id)
                REFERENCES exercises(exercise_id)
        )""")

        conn.commit()

    finally:
        conn.close()


# =========================================================
# SAMPLE EXERCISES
# =========================================================

SAMPLE_EXERCISES = [
    ("Bench Press", "Chest"),
    ("Chest Press", "Chest"),
    ("Lat Pulldown", "Back"),
    ("Seated Cable Row", "Back"),
    ("Shoulder Press", "Shoulders"),
    ("Lateral Raises", "Shoulders"),
    ("Triceps Pushdown", "Arms"),
    ("Triceps Extension", "Arms"),
    ("Biceps Curl", "Arms"),
    ("Hammer Curl", "Arms"),
    ("Squat", "Legs"),
    ("Leg Press", "Legs"),
    ("Leg Curl", "Legs"),
    ("Hip Thrust", "Legs"),
    ("Calf Raises", "Legs"),
    ("Romanian Deadlift", "Legs"),
    ("Leg Extension", "Legs"),
]


def seed_exercises():

    conn = connect_db()

    try:
        conn.executemany(
            """
            INSERT INTO exercises
                (exercise_name, target_muscle)
            VALUES (?, ?)
            ON CONFLICT(exercise_name) DO NOTHING
            """,
            SAMPLE_EXERCISES
        )

        conn.commit()

    finally:
        conn.close()


# =========================================================
# USERS
# =========================================================

def add_user(username, name, password_hash, role="user"):

    conn = connect_db()

    try:

        if getattr(conn, "is_postgres", False):

            row = conn.execute(
                """
                INSERT INTO users
                    (username, name, password_hash, role)
                VALUES (?, ?, ?, ?)
                RETURNING user_id
                """,
                (username, name, password_hash, role)
            ).fetchone()

            conn.commit()
            return row["user_id"]

        cur = conn.execute(
            """
            INSERT INTO users
                (username, name, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (username, name, password_hash, role)
        )

        conn.commit()
        return cur.lastrowid

    except Exception as exc:

        conn.rollback()

        if isinstance(exc, sqlite3.IntegrityError):
            return None

        if getattr(exc, "sqlstate", None) == "23505":
            return None

        raise

    finally:
        conn.close()


def get_user_by_username(username):

    conn = connect_db()

    try:
        return conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

    finally:
        conn.close()


# =========================================================
# FITNESS PROFILE
# =========================================================

def save_profile(
    user_id,
    age,
    gender,
    height,
    weight,
    activity_level,
    fitness_goal
):

    conn = connect_db()

    try:

        conn.execute(
            """
            INSERT INTO fitness_profiles
                (
                    user_id, age, gender, height,
                    weight, activity_level, fitness_goal
                )
            VALUES (?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(user_id) DO UPDATE SET
                age = excluded.age,
                gender = excluded.gender,
                height = excluded.height,
                weight = excluded.weight,
                activity_level = excluded.activity_level,
                fitness_goal = excluded.fitness_goal
            """,
            (
                user_id,
                age,
                gender,
                height,
                weight,
                activity_level,
                fitness_goal
            )
        )

        conn.commit()

    finally:
        conn.close()


def get_profile(user_id):

    conn = connect_db()

    try:
        return conn.execute(
            "SELECT * FROM fitness_profiles WHERE user_id = ?",
            (user_id,)
        ).fetchone()

    finally:
        conn.close()


# =========================================================
# EXERCISES
# =========================================================

def get_all_exercises():

    conn = connect_db()

    try:
        return conn.execute(
            """
            SELECT *
            FROM exercises
            ORDER BY target_muscle, exercise_name
            """
        ).fetchall()

    finally:
        conn.close()


def get_exercises_by_muscle(target_muscle):

    conn = connect_db()

    try:
        return conn.execute(
            """
            SELECT *
            FROM exercises
            WHERE target_muscle = ?
            ORDER BY exercise_name
            """,
            (target_muscle,)
        ).fetchall()

    finally:
        conn.close()


# =========================================================
# WORKOUT PLANS
# =========================================================

def save_plan(
    user_id,
    training_days,
    workout_split,
    calories_target
):

    conn = connect_db()

    try:

        conn.execute(
            "DELETE FROM workout_plans WHERE user_id = ?",
            (user_id,)
        )

        if getattr(conn, "is_postgres", False):

            row = conn.execute(
                """
                INSERT INTO workout_plans
                    (
                        user_id, training_days,
                        workout_split, calories_target
                    )
                VALUES (?, ?, ?, ?)
                RETURNING plan_id
                """,
                (
                    user_id,
                    training_days,
                    workout_split,
                    calories_target
                )
            ).fetchone()

            plan_id = row["plan_id"]

        else:

            cur = conn.execute(
                """
                INSERT INTO workout_plans
                    (
                        user_id, training_days,
                        workout_split, calories_target
                    )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    training_days,
                    workout_split,
                    calories_target
                )
            )

            plan_id = cur.lastrowid

        conn.commit()
        return plan_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def add_plan_exercise(
    plan_id,
    exercise_id,
    workout_day,
    sets,
    reps
):

    conn = connect_db()

    try:

        conn.execute(
            """
            INSERT INTO plan_exercises
                (plan_id, exercise_id, workout_day, sets, reps)
            VALUES (?, ?, ?, ?, ?)
            """,
            (plan_id, exercise_id, workout_day, sets, reps)
        )

        conn.commit()

    finally:
        conn.close()


def get_plan(user_id):

    conn = connect_db()

    try:

        plan = conn.execute(
            "SELECT * FROM workout_plans WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        if plan is None:
            return None

        exercises = conn.execute(
            """
            SELECT
                pe.workout_day,
                e.exercise_name,
                e.target_muscle,
                pe.sets,
                pe.reps
            FROM plan_exercises pe
            JOIN exercises e
                ON e.exercise_id = pe.exercise_id
            WHERE pe.plan_id = ?
            ORDER BY pe.plan_exercise_id
            """,
            (plan["plan_id"],)
        ).fetchall()

        return {
            "plan": plan,
            "exercises": exercises
        }

    finally:
        conn.close()


# =========================================================
# ADMIN
# =========================================================

def get_all_users():

    conn = connect_db()

    try:

        return conn.execute(
            """
            SELECT
                u.user_id,
                u.username,
                u.name,
                u.role,
                p.age,
                p.gender,
                p.fitness_goal,
                w.training_days
            FROM users u
            LEFT JOIN fitness_profiles p
                ON p.user_id = u.user_id
            LEFT JOIN workout_plans w
                ON w.user_id = u.user_id
            ORDER BY u.user_id
            """
        ).fetchall()

    finally:
        conn.close()


def get_user_count():

    conn = connect_db()

    try:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

    finally:
        conn.close()


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    create_tables()
    seed_exercises()

    conn = connect_db()

    try:

        print("Database ready!")

        rows = conn.execute(
            """
            SELECT target_muscle, COUNT(*) AS total
            FROM exercises
            GROUP BY target_muscle
            """
        ).fetchall()

        for row in rows:
            print(row["target_muscle"], "->", row["total"])

    finally:
        conn.close()
