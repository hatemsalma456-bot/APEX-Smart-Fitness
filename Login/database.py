import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "apex.db")


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect_db()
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
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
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
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    )""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS plan_exercises (
        plan_exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
        plan_id INTEGER NOT NULL,
        exercise_id INTEGER NOT NULL,
        workout_day TEXT,
        sets INTEGER,
        reps INTEGER,
        FOREIGN KEY (plan_id) REFERENCES workout_plans(plan_id) ON DELETE CASCADE,
        FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
    )""")

    conn.commit()
    conn.close()


# Approved Workout Library (muscle names must match the Contract exactly)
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
    cur = conn.cursor()
    cur.executemany(
        "INSERT OR IGNORE INTO exercises (exercise_name, target_muscle) VALUES (?, ?)",
        SAMPLE_EXERCISES,
    )
    conn.commit()
    conn.close()

def add_user(username, name, password_hash, role="user"):
    conn = connect_db()
    try:
        cur = conn.execute(
            "INSERT INTO users (username, name, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, name, password_hash, role),
        )
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_username(username):
    conn = connect_db()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return row

def save_profile(user_id, age, gender, height, weight, activity_level, fitness_goal):
    conn = connect_db()
    conn.execute(
        """
        INSERT INTO fitness_profiles
            (user_id, age, gender, height, weight, activity_level, fitness_goal)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            age = excluded.age,
            gender = excluded.gender,
            height = excluded.height,
            weight = excluded.weight,
            activity_level = excluded.activity_level,
            fitness_goal = excluded.fitness_goal
        """,
        (user_id, age, gender, height, weight, activity_level, fitness_goal),
    )
    conn.commit()
    conn.close()


def get_profile(user_id):
    conn = connect_db()
    row = conn.execute(
        "SELECT * FROM fitness_profiles WHERE user_id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return row

def get_all_exercises():
    conn = connect_db()
    rows = conn.execute(
        "SELECT * FROM exercises ORDER BY target_muscle, exercise_name"
    ).fetchall()
    conn.close()
    return rows


def get_exercises_by_muscle(target_muscle):
    conn = connect_db()
    rows = conn.execute(
        "SELECT * FROM exercises WHERE target_muscle = ? ORDER BY exercise_name",
        (target_muscle,),
    ).fetchall()
    conn.close()
    return rows


def save_plan(user_id, training_days, workout_split, calories_target):
    conn = connect_db()
    # one current plan per user: remove the old one (its exercises are deleted automatically)
    conn.execute("DELETE FROM workout_plans WHERE user_id = ?", (user_id,))
    cur = conn.execute(
        """
        INSERT INTO workout_plans (user_id, training_days, workout_split, calories_target)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, training_days, workout_split, calories_target),
    )
    conn.commit()
    plan_id = cur.lastrowid
    conn.close()
    return plan_id


def add_plan_exercise(plan_id, exercise_id, workout_day, sets, reps):
    conn = connect_db()
    conn.execute(
        """
        INSERT INTO plan_exercises (plan_id, exercise_id, workout_day, sets, reps)
        VALUES (?, ?, ?, ?, ?)
        """,
        (plan_id, exercise_id, workout_day, sets, reps),
    )
    conn.commit()
    conn.close()


def get_plan(user_id):
    conn = connect_db()
    plan = conn.execute(
        "SELECT * FROM workout_plans WHERE user_id = ?", (user_id,)
    ).fetchone()
    if plan is None:
        conn.close()
        return None
    exercises = conn.execute(
        """
        SELECT pe.workout_day, e.exercise_name, e.target_muscle, pe.sets, pe.reps
        FROM plan_exercises pe
        JOIN exercises e ON e.exercise_id = pe.exercise_id
        WHERE pe.plan_id = ?
        ORDER BY pe.plan_exercise_id
        """,
        (plan["plan_id"],),
    ).fetchall()
    conn.close()
    return {"plan": plan, "exercises": exercises}
def get_all_users():
    conn = connect_db()
    rows = conn.execute(
        """
        SELECT u.user_id, u.username, u.name, u.role,
               p.age, p.gender, p.fitness_goal,
               w.training_days
        FROM users u
        LEFT JOIN fitness_profiles p ON p.user_id = u.user_id
        LEFT JOIN workout_plans w ON w.user_id = u.user_id
        ORDER BY u.user_id
        """
    ).fetchall()
    conn.close()
    return rows


def get_user_count():
    conn = connect_db()
    total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return total


if __name__ == "__main__":
    
    
    create_tables()
    seed_exercises()

    conn = connect_db()
    print("Database ready!")
    rows = conn.execute(
        "SELECT target_muscle, COUNT(*) AS total FROM exercises GROUP BY target_muscle"
    ).fetchall()
    for row in rows:
        print(row["target_muscle"], "->", row["total"])
    conn.close()