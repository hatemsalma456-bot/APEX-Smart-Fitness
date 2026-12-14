
from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import streamlit as st

st.set_page_config(
    page_title="Smart Fitness | Admin",
    page_icon="🏋️",
    layout="wide"
)

from Database.db_utils import query_df, scalar
from program_interface.manage_exercises_page import manage_exercises_page
from program_interface.reports import reports_page
from program_interface.search_filter import exercises_page, users_page


# ================= ADMIN AUTHENTICATION =================

def require_admin():

    if not st.session_state.get("logged_in", False):
        st.warning("Please log in first.")
        st.stop()

    role = st.session_state.get("role")

    if str(role).lower() != "admin":
        st.error("Access denied. This page is for administrators only.")
        st.stop()


# ================= DASHBOARD HOME =================

def dashboard_home():

    st.title("🏋️ Smart Fitness — Admin Dashboard")

    st.caption(
        "Overview of users, workout plans, and exercise library."
    )

    try:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Registered users",
            scalar("SELECT COUNT(*) FROM users")
        )

        c2.metric(
            "Workout plans",
            scalar("SELECT COUNT(*) FROM workout_plans")
        )

        c3.metric(
            "Exercises",
            scalar("SELECT COUNT(*) FROM exercises")
        )

        c4.metric(
            "Fitness profiles",
            scalar("SELECT COUNT(*) FROM fitness_profiles")
        )

        st.subheader("Latest registered users")

        latest = query_df(
            """
            SELECT
                u.user_id,
                u.username,
                u.name,
                u.role,
                p.fitness_goal,
                w.training_days

            FROM users u

            LEFT JOIN fitness_profiles p
                ON p.user_id = u.user_id

            LEFT JOIN workout_plans w
                ON w.user_id = u.user_id

            ORDER BY u.user_id DESC

            LIMIT 8
            """
        )

        if latest.empty:
            st.info("No users have registered yet.")

        else:
            st.dataframe(
                latest,
                use_container_width=True,
                hide_index=True
            )

    except Exception as exc:

        st.error("Could not load dashboard data.")
        st.exception(exc)


# ================= LOGOUT =================

def logout():

    keys_to_clear = (
        "logged_in",
        "user_id",
        "username",
        "name",
        "role",
        "user",
        "profile",
        "profile_initialized"
    )

    for key in keys_to_clear:
        st.session_state.pop(key, None)

    st.rerun()


# ================= MAIN =================

def main():

    require_admin()

    st.sidebar.title("Admin Menu")

    page = st.sidebar.radio(
        "Navigate",
        [
            "Overview",
            "Manage / Search Users",
            "Search Exercises",
            "Manage Exercises",
            "Reports & Statistics",
        ],
    )

    st.sidebar.divider()

    st.sidebar.write(
        f"Logged in as: **{st.session_state.get('username', 'Admin')}**"
    )

    if st.sidebar.button("Logout"):
        logout()

    # ================= PAGE NAVIGATION =================

    if page == "Overview":

        dashboard_home()

    elif page == "Manage / Search Users":

        users_page()

    elif page == "Search Exercises":

        exercises_page()

    elif page == "Manage Exercises":

        manage_exercises_page()

    elif page == "Reports & Statistics":

        reports_page()


if __name__ == "__main__":
    main()
