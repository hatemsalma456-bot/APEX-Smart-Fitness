
import sqlite3
import tomllib
from pathlib import Path

import psycopg


PROJECT_DIR = Path(__file__).resolve().parent.parent
LOCAL_DB = PROJECT_DIR / "Database" / "apex.db"
SECRETS_FILE = PROJECT_DIR / ".streamlit" / "secrets.toml"


def load_db_url():
    with open(SECRETS_FILE, "rb") as file:
        secrets = tomllib.load(file)
    return secrets["SUPABASE_DB_URL"]


def read_table(conn, sql):
    return [tuple(row) for row in conn.execute(sql).fetchall()]


def execute_many(conn, sql, rows):
    if rows:
        with conn.cursor() as cursor:
            cursor.executemany(sql, rows)


def migrate_table(conn, table, columns, rows, primary_key):
    if not rows:
        print(f"{table}: no records")
        return

    column_names = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))

    update_columns = [
        col for col in columns if col != primary_key
    ]

    updates = ", ".join(
        f"{col} = EXCLUDED.{col}"
        for col in update_columns
    )

    sql = f"""
        INSERT INTO public.{table} ({column_names})
        VALUES ({placeholders})
        ON CONFLICT ({primary_key})
        DO UPDATE SET {updates}
    """

    execute_many(conn, sql, rows)
    print(f"{table}: migrated {len(rows)} records")


def reset_sequence(conn, table, column):
    conn.execute(f"""
        SELECT setval(
            pg_get_serial_sequence('public.{table}', '{column}'),
            COALESCE(MAX({column}), 1),
            COUNT(*) > 0
        )
        FROM public.{table}
    """)


def main():

    if not LOCAL_DB.exists():
        raise FileNotFoundError(
            f"Local database not found: {LOCAL_DB}"
        )

    db_url = load_db_url()

    local = sqlite3.connect(LOCAL_DB)
    local.row_factory = sqlite3.Row

    try:
        users = read_table(local, """
            SELECT user_id, username, name, password_hash, role
            FROM users
        """)

        profiles = read_table(local, """
            SELECT
                profile_id, user_id, age, gender,
                height, weight, activity_level, fitness_goal
            FROM fitness_profiles
        """)

        exercises = read_table(local, """
            SELECT exercise_id, exercise_name,
                   target_muscle, description
            FROM exercises
        """)

        plans = read_table(local, """
            SELECT plan_id, user_id, training_days,
                   workout_split, calories_target, created_at
            FROM workout_plans
        """)

        plan_exercises = read_table(local, """
            SELECT plan_exercise_id, plan_id, exercise_id,
                   workout_day, sets, reps
            FROM plan_exercises
        """)

    finally:
        local.close()

    print("\nLOCAL DATA:")
    print("Users:", len(users))
    print("Profiles:", len(profiles))
    print("Exercises:", len(exercises))
    print("Workout plans:", len(plans))
    print("Plan exercises:", len(plan_exercises))

    print("\nConnecting to Supabase...")

    with psycopg.connect(db_url, connect_timeout=30) as remote:

        # Protect existing online data.
        for table in (
            "users",
            "fitness_profiles",
            "workout_plans",
            "plan_exercises",
        ):
            count = remote.execute(
                f"SELECT COUNT(*) FROM public.{table}"
            ).fetchone()[0]

            if count != 0:
                raise RuntimeError(
                    f"Supabase table {table} is not empty. "
                    "Migration stopped to protect existing data."
                )

        print("Supabase destination is ready.")

        confirmation = input(
            "\nType MIGRATE to copy the local data: "
        )

        if confirmation != "MIGRATE":
            print("Migration cancelled.")
            return

        # 1. Users
        migrate_table(
            remote,
            "users",
            [
                "user_id", "username", "name",
                "password_hash", "role"
            ],
            users,
            "user_id"
        )

        # 2. Profiles
        migrate_table(
            remote,
            "fitness_profiles",
            [
                "profile_id", "user_id", "age", "gender",
                "height", "weight", "activity_level",
                "fitness_goal"
            ],
            profiles,
            "profile_id"
        )

        # 3. Exercises: match existing records by name.
        exercise_sql = """
            INSERT INTO public.exercises
                (exercise_id, exercise_name,
                 target_muscle, description)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (exercise_name)
            DO UPDATE SET
                target_muscle = EXCLUDED.target_muscle,
                description = EXCLUDED.description
        """

        execute_many(remote, exercise_sql, exercises)
        print(f"Exercises: matched {len(exercises)} local records")

        exercise_map = dict(
            remote.execute("""
                SELECT exercise_name, exercise_id
                FROM public.exercises
            """).fetchall()
        )

        local_exercise_names = {
            exercise_id: exercise_name
            for exercise_id, exercise_name, _, _ in exercises
        }

        # 4. Workout plans
        migrate_table(
            remote,
            "workout_plans",
            [
                "plan_id", "user_id", "training_days",
                "workout_split", "calories_target", "created_at"
            ],
            plans,
            "plan_id"
        )

        # 5. Plan exercises
        translated_plan_exercises = []

        for (
            item_id, plan_id, old_exercise_id,
            workout_day, sets, reps
        ) in plan_exercises:

            exercise_name = local_exercise_names.get(
                old_exercise_id
            )

            if exercise_name not in exercise_map:
                raise RuntimeError(
                    f"Exercise not found on Supabase: {exercise_name}"
                )

            translated_plan_exercises.append((
                item_id,
                plan_id,
                exercise_map[exercise_name],
                workout_day,
                sets,
                reps
            ))

        migrate_table(
            remote,
            "plan_exercises",
            [
                "plan_exercise_id", "plan_id", "exercise_id",
                "workout_day", "sets", "reps"
            ],
            translated_plan_exercises,
            "plan_exercise_id"
        )

        # 6. Reset identity sequences
        for table, column in (
            ("users", "user_id"),
            ("fitness_profiles", "profile_id"),
            ("exercises", "exercise_id"),
            ("workout_plans", "plan_id"),
            ("plan_exercises", "plan_exercise_id"),
        ):
            reset_sequence(remote, table, column)

        print("\nMigration completed successfully!")

        for table in (
            "users",
            "fitness_profiles",
            "exercises",
            "workout_plans",
            "plan_exercises",
        ):
            count = remote.execute(
                f"SELECT COUNT(*) FROM public.{table}"
            ).fetchone()[0]

            print(f"Supabase {table}: {count}")


if __name__ == "__main__":
    main()
