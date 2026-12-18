import os
os.environ["DATABASE_MODE"] = "postgres"


from pathlib import Path
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="APEX | Smart Fitness",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ================= PAGES =================

login_page = st.Page(
    str(PROJECT_DIR / "Login" / "gui" / "login.py"),
    title="Login",
    url_path="login",
    default=True
)

admin_page = st.Page(
    str(PROJECT_DIR / "program_interface" / "admin_dashboard.py"),
    title="Admin Dashboard",
    url_path="admin"
)

home_page = st.Page(
    str(PROJECT_DIR / "program_interface" / "interface.py"),
    title="Home",
    url_path="home",
    default=True
)

profile_page = st.Page(
    str(PROJECT_DIR / "Profile" / "gui" / "profile.py"),
    title="My Profile",
    url_path="profile"
)

workout_page = st.Page(
    str(PROJECT_DIR / "workout" / "workout.py"),
    title="Workout Plan",
    url_path="workout"
)

calorie_page = st.Page(
    str(PROJECT_DIR / "program_interface" / "calorie_page.py"),
    title="Calorie Summary",
    url_path="calories"
)

# ================= ROUTING =================

if not st.session_state.get("logged_in", False):

    navigation = st.navigation(
        [login_page],
        position="hidden"
    )

elif st.session_state.get("role") == "admin":

    navigation = st.navigation(
        [admin_page],
        position="top"
    )

elif st.session_state.get("role") == "user":

    navigation = st.navigation(
        [
            home_page,
            profile_page,
            workout_page,
            calorie_page
        ],
        position="top"
    )

    with st.sidebar:
        st.markdown("## APEX")
        st.caption("Smart Fitness")

        if st.button("Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

else:
    st.session_state.clear()
    st.rerun()

navigation.run()
