
import os
import sys


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from Database.database import get_profile


# =========================================================
# ACTIVITY LEVELS
# =========================================================

ACTIVITY_LEVELS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

ACTIVITY_ALIASES = {
    "lightly_active": "light",
    "moderately_active": "moderate",
    "very active": "very_active",
    "extra_active": "very_active",
}


# =========================================================
# VALIDATION
# =========================================================

def _parse_positive_number(value, field_name):

    if value is None or isinstance(value, bool):
        raise ValueError(f"{field_name} is required.")

    try:
        num = float(value)

    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{field_name} must be a valid number."
        ) from exc

    if num <= 0:
        raise ValueError(
            f"{field_name} must be greater than zero."
        )

    return num


# =========================================================
# BMR CALCULATION
# =========================================================

def calculate_bmr(age, gender, weight, height):

    clean_age = _parse_positive_number(age, "Age")
    clean_weight = _parse_positive_number(weight, "Weight")
    clean_height = _parse_positive_number(height, "Height")

    clean_gender = (
        str(gender).strip().lower()
        if gender is not None else ""
    )

    if clean_gender == "male":

        bmr = (
            (10 * clean_weight)
            + (6.25 * clean_height)
            - (5 * clean_age)
            + 5
        )

    elif clean_gender == "female":

        bmr = (
            (10 * clean_weight)
            + (6.25 * clean_height)
            - (5 * clean_age)
            - 161
        )

    else:
        raise ValueError("Gender must be male or female.")

    return round(bmr)


# =========================================================
# ACTIVITY LEVEL NORMALIZATION
# =========================================================

def normalize_activity_level(activity_level):

    if not activity_level:
        return "moderate"

    key = str(activity_level).strip().lower()

    key = ACTIVITY_ALIASES.get(key, key)

    if key not in ACTIVITY_LEVELS:
        raise ValueError("Invalid activity level.")

    return key


# =========================================================
# TDEE CALCULATION
# =========================================================

def calculate_tdee(bmr, activity_level="moderate"):

    clean_bmr = _parse_positive_number(bmr, "BMR")

    level = normalize_activity_level(activity_level)

    return round(clean_bmr * ACTIVITY_LEVELS[level])


# =========================================================
# COMPLETE CALCULATION
# =========================================================

def calculate_calories(
    age,
    gender,
    weight,
    height,
    activity_level="moderate",
):

    bmr = calculate_bmr(
        age=age,
        gender=gender,
        weight=weight,
        height=height,
    )

    level = normalize_activity_level(activity_level)

    tdee = calculate_tdee(
        bmr=bmr,
        activity_level=level,
    )

    return {
        "bmr": bmr,
        "tdee": tdee,
        "daily_energy_estimate": tdee,
        "activity_level": level,
    }


# =========================================================
# PROFILE ROW EXTRACTION
# =========================================================

def _extract_profile_fields(row):

    # Support SQLite Row, PostgreSQL HybridRow,
    # dictionaries, and ordinary tuples.

    if isinstance(row, dict) or hasattr(row, "keys"):

        return {
            "age": row["age"] if "age" in row.keys() else None,
            "gender": row["gender"] if "gender" in row.keys() else None,
            "height": row["height"] if "height" in row.keys() else None,
            "weight": row["weight"] if "weight" in row.keys() else None,
            "activity_level": (
                row["activity_level"]
                if "activity_level" in row.keys()
                else "moderate"
            ),
        }

    if isinstance(row, (tuple, list)) and len(row) >= 7:

        return {
            "age": row[2],
            "gender": row[3],
            "height": row[4],
            "weight": row[5],
            "activity_level": row[6],
        }

    raise ValueError("Unsupported profile row format.")


# =========================================================
# CALCULATE FROM PROFILE
# =========================================================

def calculate_calories_from_profile(profile_row):

    if not profile_row:
        return None

    fields = _extract_profile_fields(profile_row)

    return calculate_calories(
        age=fields["age"],
        gender=fields["gender"],
        weight=fields["weight"],
        height=fields["height"],
        activity_level=fields["activity_level"],
    )


def calculate_calories_for_user(user_id):

    profile_row = get_profile(user_id)

    return calculate_calories_from_profile(profile_row)


# =========================================================
# USER CALORIE SUMMARY
# =========================================================

def get_user_calorie_summary(user_id):

    profile_row = get_profile(user_id)

    if not profile_row:
        return {
            "status": "missing_profile",
            "message": "profile not found",
            "data": None,
        }

    try:

        data = calculate_calories_from_profile(profile_row)

        return {
            "status": "ok",
            "message": None,
            "data": data,
        }

    except ValueError as exc:

        return {
            "status": "invalid_data",
            "message": str(exc),
            "data": None,
        }


# =========================================================
# STREAMLIT DISPLAY
# =========================================================

def render_calorie_summary(user_id):

    import streamlit as st

    summary = get_user_calorie_summary(user_id)

    status = summary.get("status")

    if status == "missing_profile":

        st.info(
            summary.get("message")
            or "please complete your profile details first"
        )

        return

    if status == "invalid_data":

        st.warning(
            f"unable to calculate: {summary.get('message')}"
        )

        return

    data = summary.get("data") or {}

    st.subheader("calorie summary")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("BMR", f"{data.get('bmr', 0)} kcal")

    with col2:
        st.metric("TDEE", f"{data.get('tdee', 0)} kcal")

    st.caption(
        f"activity_level: {data.get('activity_level', '-')}"
    )


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    sample = calculate_calories(
        age=22,
        gender="female",
        weight=62,
        height=165,
        activity_level="moderate",
    )

    print(sample)
