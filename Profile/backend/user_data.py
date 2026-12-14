
import os
import sys

# Add project root to Python path
PROJECT_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)
sys.path.insert(0, PROJECT_DIR)

from Database.database import (
    connect_db,
    save_profile as save_main_profile
)


def validate_profile(name, age, gender, height, weight):
    errors = {}

    if name is None or not str(name).strip():
        errors["name"] = "Please enter your name"

    if age is None or age <= 0:
        errors["age"] = "Enter a valid age"

    if height is None or height <= 0:
        errors["height"] = "Enter a valid height"

    if weight is None or weight <= 0:
        errors["weight"] = "Enter a valid weight"

    if gender is None:
        errors["gender"] = "Please choose your gender"

    return errors


def get_profile(user_id):
    conn = connect_db()

    try:
        row = conn.execute("""
            SELECT u.name, f.age, f.gender, f.height, f.weight
            FROM users u
            LEFT JOIN fitness_profiles f
                ON u.user_id = f.user_id
            WHERE u.user_id = ?
        """, (user_id,)).fetchone()

        if row is None or row[1] is None:
            return None

        return {
            "name": row[0],
            "age": row[1],
            "gender": row[2],
            "height": row[3],
            "weight": row[4]
        }

    finally:
        conn.close()


def save_or_update_profile(user_id, profile_data):
    conn = connect_db()

    try:
        user = conn.execute(
            "SELECT user_id FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            raise ValueError("User does not exist")

        conn.execute(
            "UPDATE users SET name = ? WHERE user_id = ?",
            (profile_data["name"], user_id)
        )
        conn.commit()

    finally:
        conn.close()

    save_main_profile(
        user_id,
        profile_data["age"],
        profile_data["gender"],
        profile_data["height"],
        profile_data["weight"],
        None,
        None
    )
