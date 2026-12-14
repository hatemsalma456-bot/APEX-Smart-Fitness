
import streamlit as st

from Database.db_utils import query_df
from Database.exercise_management import VALID_MUSCLES


# ================= SEARCH USERS =================

def users_page():

    st.title("👥 Search & Filter Users")

    # Get available fitness goals
    try:

        goals = query_df(
            """
            SELECT DISTINCT fitness_goal
            FROM fitness_profiles
            WHERE fitness_goal IS NOT NULL
            AND TRIM(fitness_goal) != ''
            ORDER BY fitness_goal
            """
        )["fitness_goal"].tolist()

    except Exception as exc:

        st.error("Could not load fitness goals.")
        st.exception(exc)
        goals = []

    # Search filters
    col1, col2, col3 = st.columns(3)

    search_text = col1.text_input(
        "Search by name or username"
    )

    goal_filter = col2.selectbox(
        "Filter by fitness goal",
        ["All"] + goals
    )

    days_filter = col3.selectbox(
        "Filter by training days",
        ["All", 1, 2, 3, 4, 5, 6]
    )

    # Main query
    sql = """
        SELECT
            u.user_id,
            u.username,
            u.name,
            u.role,
            p.age,
            p.gender,
            p.height,
            p.weight,
            p.activity_level,
            p.fitness_goal,
            w.training_days,
            w.workout_split

        FROM users u

        LEFT JOIN fitness_profiles p
            ON p.user_id = u.user_id

        LEFT JOIN workout_plans w
            ON w.user_id = u.user_id

        WHERE 1 = 1
    """

    params = []

    if search_text.strip():

        sql += """
            AND (
                u.name LIKE ?
                OR u.username LIKE ?
            )
        """

        term = f"%{search_text.strip()}%"
        params.extend([term, term])

    if goal_filter != "All":

        sql += " AND p.fitness_goal = ?"
        params.append(goal_filter)

    if days_filter != "All":

        sql += " AND w.training_days = ?"
        params.append(int(days_filter))

    sql += " ORDER BY u.user_id DESC"

    # Display results
    try:

        df = query_df(sql, params)

        st.write(f"Matching users: **{len(df)}**")

        if df.empty:

            st.info("No users match these filters.")

        else:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download users (CSV)",
                df.to_csv(index=False).encode("utf-8"),
                file_name="filtered_users.csv",
                mime="text/csv",
                use_container_width=True
            )

    except Exception as exc:

        st.error("Could not search users.")
        st.exception(exc)


# ================= SEARCH EXERCISES =================

def exercises_page():

    st.title("🏋️ Search & Filter Exercises")

    # Search filters
    col1, col2 = st.columns(2)

    search_text = col1.text_input(
        "Exercise name contains"
    )

    muscle_filter = col2.selectbox(
        "Filter by muscle group",
        ["All"] + VALID_MUSCLES
    )

    # Main query
    sql = """
        SELECT
            exercise_id,
            exercise_name,
            target_muscle,
            description

        FROM exercises

        WHERE 1 = 1
    """

    params = []

    if search_text.strip():

        sql += " AND exercise_name LIKE ?"
        params.append(f"%{search_text.strip()}%")

    if muscle_filter != "All":

        sql += " AND target_muscle = ?"
        params.append(muscle_filter)

    sql += " ORDER BY target_muscle, exercise_name"

    # Display results
    try:

        df = query_df(sql, params)

        st.write(f"Matching exercises: **{len(df)}**")

        if df.empty:

            st.info("No exercises match this search.")

        else:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download exercises (CSV)",
                df.to_csv(index=False).encode("utf-8"),
                file_name="filtered_exercises.csv",
                mime="text/csv",
                use_container_width=True
            )

    except Exception as exc:

        st.error("Could not search exercises.")
        st.exception(exc)
