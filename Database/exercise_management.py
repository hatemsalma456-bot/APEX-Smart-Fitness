
from Database.database import connect_db


# ================= VALID MUSCLES =================

VALID_MUSCLES = [
    "Chest",
    "Back",
    "Legs",
    "Shoulders",
    "Arms",
    "Core"
]


# ================= DATABASE ERROR HANDLING =================

def is_integrity_error(exc):
    return (
        isinstance(exc, Exception)
        and (
            exc.__class__.__name__ in (
                "IntegrityError",
                "UniqueViolation",
                "ForeignKeyViolation"
            )
        )
    )


# ================= GET EXERCISE =================

def get_exercise(exercise_id):

    conn = connect_db()

    try:
        return conn.execute(
            """
            SELECT *
            FROM exercises
            WHERE exercise_id = ?
            """,
            (exercise_id,)
        ).fetchone()

    finally:
        conn.close()


# ================= ADD EXERCISE =================

def add_exercise(exercise_name, target_muscle, description=""):

    exercise_name = str(exercise_name).strip()
    description = str(description).strip()

    if not exercise_name:
        return False, "Exercise name is required."

    if target_muscle not in VALID_MUSCLES:
        return False, "Invalid target muscle."

    conn = connect_db()

    try:
        conn.execute(
            """
            INSERT INTO exercises (
                exercise_name,
                target_muscle,
                description
            )
            VALUES (?, ?, ?)
            """,
            (exercise_name, target_muscle, description)
        )

        conn.commit()

        return True, "Exercise added successfully."

    except Exception as exc:

        conn.rollback()

        if is_integrity_error(exc):
            return False, "An exercise with this name already exists."

        return False, f"Database error: {exc}"

    finally:
        conn.close()


# ================= UPDATE EXERCISE =================

def update_exercise(
    exercise_id,
    exercise_name,
    target_muscle,
    description=""
):

    exercise_name = str(exercise_name).strip()
    description = str(description).strip()

    if not exercise_name:
        return False, "Exercise name is required."

    if target_muscle not in VALID_MUSCLES:
        return False, "Invalid target muscle."

    conn = connect_db()

    try:
        cursor = conn.execute(
            """
            UPDATE exercises
            SET exercise_name = ?,
                target_muscle = ?,
                description = ?
            WHERE exercise_id = ?
            """,
            (
                exercise_name,
                target_muscle,
                description,
                exercise_id
            )
        )

        if cursor.rowcount == 0:
            return False, "Exercise not found."

        conn.commit()

        return True, "Exercise updated successfully."

    except Exception as exc:

        conn.rollback()

        if is_integrity_error(exc):
            return False, "An exercise with this name already exists."

        return False, f"Database error: {exc}"

    finally:
        conn.close()


# ================= DELETE EXERCISE =================

def delete_exercise(exercise_id):

    conn = connect_db()

    try:
        used = conn.execute(
            """
            SELECT 1
            FROM plan_exercises
            WHERE exercise_id = ?
            LIMIT 1
            """,
            (exercise_id,)
        ).fetchone()

        if used:
            return (
                False,
                "Cannot delete this exercise because it is used in a saved workout plan."
            )

        cursor = conn.execute(
            """
            DELETE FROM exercises
            WHERE exercise_id = ?
            """,
            (exercise_id,)
        )

        if cursor.rowcount == 0:
            return False, "Exercise not found."

        conn.commit()

        return True, "Exercise deleted successfully."

    except Exception as exc:

        conn.rollback()

        if is_integrity_error(exc):
            return (
                False,
                "Cannot delete this exercise because it is used in a saved workout plan."
            )

        return False, f"Database error: {exc}"

    finally:
        conn.close()
