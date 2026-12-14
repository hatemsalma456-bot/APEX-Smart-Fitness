
import sys
import os
from textwrap import dedent

# =========================================================
# APEX SMART FITNESS - USER PROFILE
# =========================================================

PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_DIR)

import streamlit as st

from backend.user_data import (
    validate_profile,
    save_or_update_profile,
    get_profile
)


# =========================================================
# HTML RENDER HELPER
# =========================================================

def render_html(content, **kwargs):
    st.html(dedent(content).strip())


# =========================================================
# SETTINGS
# =========================================================

GENDERS = ["Male", "Female"]

BLUE = "#087cff"
RED = "#ff4d4d"

user_id = st.session_state.get("user_id")

if user_id is None:
    st.warning("Please login first.")
    st.stop()


# =========================================================
# CUSTOM CSS
# =========================================================

render_html(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Poppins:wght@400;500;600;700;800;900&display=swap');

    :root {
        --bg: #030609;
        --panel: #0b1420;
        --panel2: #101a28;
        --text: #f5f8ff;
        --muted: #aab8cc;
        --accent: #087cff;
        --line: rgba(35,137,255,.30);
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(
                circle at 85% 5%,
                rgba(0,112,255,.13),
                transparent 28%
            ),
            #030609;
        color: var(--text);
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    [data-testid="stHeader"] {
        background: rgba(3,6,9,.96);
        border-bottom: 1px solid rgba(35,137,255,.15);
    }

    .block-container {
        max-width: 1050px;
        padding-top: 2.2rem;
        padding-bottom: 3.5rem;
    }

    /* Brand header */

    .profile-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
        padding: 12px 0 22px;
        margin-bottom: 35px;
        border-bottom: 1px solid var(--line);
    }

    .brand {
        font-family: 'Poppins', sans-serif;
        font-size: 29px;
        font-weight: 900;
        letter-spacing: 2px;
        color: #ffffff;
        line-height: 1.2;
    }

    .brand span {
        color: var(--accent);
    }

    .brand-note {
        color: var(--muted);
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 4px;
        margin-top: 5px;
    }

    .header-note {
        color: #91a4bd;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        text-align: right;
    }

    /* Hero */

    .profile-hero {
        padding: 20px 0 28px;
        margin-bottom: 25px;
    }

    .hero-kicker {
        color: #2995ff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        margin-bottom: 15px;
    }

    .hero-title {
        font-family: 'Poppins', sans-serif;
        color: #ffffff;
        font-size: clamp(38px, 6vw, 64px);
        font-weight: 900;
        line-height: 1.12;
        letter-spacing: 1px;
        margin: 0 0 13px;
    }

    .hero-title span {
        color: var(--accent);
    }

    .hero-sub {
        max-width: 600px;
        color: var(--muted);
        font-size: 15px;
        line-height: 1.9;
        margin: 0;
    }

    /* Form container */

    [data-testid="stForm"] {
        background: linear-gradient(145deg, #0d1724, #070c13);
        border: 1px solid rgba(35,137,255,.30);
        border-radius: 18px;
        padding: 30px;
        box-shadow: 0 15px 40px rgba(0,0,0,.20);
    }

    .form-heading {
        font-family: 'Poppins', sans-serif;
        color: #ffffff;
        font-size: 22px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .form-description {
        color: #91a4bd;
        font-size: 13px;
        line-height: 1.7;
        margin-bottom: 22px;
    }

    /* Labels */

    .stApp label,
    .stApp label p {
        color: #c3d0e0 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
    }

    /* Inputs */

    [data-baseweb="input"],
    [data-baseweb="select"] > div,
    [data-baseweb="base-input"] {
        background-color: #101a28 !important;
        border-radius: 10px !important;
    }

    [data-baseweb="input"],
    [data-baseweb="select"] > div {
        border: 1px solid #26364b !important;
        transition: border-color .2s ease;
    }

    [data-baseweb="input"]:focus-within,
    [data-baseweb="select"] > div:focus-within {
        border-color: #087cff !important;
        box-shadow: 0 0 0 1px rgba(8,124,255,.15);
    }

    input {
        color: #ffffff !important;
    }

    input::placeholder {
        color: #718096 !important;
    }

    [data-baseweb="select"] * {
        color: #ffffff !important;
    }

    [data-testid="stNumberInputStepUp"],
    [data-testid="stNumberInputStepDown"] {
        background: #101a28 !important;
        color: #aab8cc !important;
    }

    /* Submit button */

    div[data-testid="stFormSubmitButton"] > button {
        width: 100%;
        min-height: 48px;
        background: linear-gradient(100deg, #087cff, #0054d6);
        color: #ffffff;
        border: none;
        border-radius: 11px;
        padding: 12px 20px;
        font-size: 15px;
        font-weight: 800;
        transition: all .2s ease;
        margin-top: 12px;
    }

    div[data-testid="stFormSubmitButton"] > button:hover {
        background: #2995ff;
        color: #ffffff;
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(0,124,255,.20);
    }

    /* Success and error messages */

    [data-testid="stAlert"] {
        border-radius: 11px;
        margin-top: 18px;
    }

    /* Features */

    .features-title {
        color: #2995ff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        margin: 45px 0 16px;
    }

    .features-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 16px;
        margin-top: 15px;
    }

    .feature {
        background: linear-gradient(145deg, #0d1724, #070c13);
        border: 1px solid rgba(35,137,255,.25);
        border-radius: 13px;
        padding: 21px;
        min-height: 115px;
        transition: all .2s ease;
    }

    .feature:hover {
        transform: translateY(-4px);
        border-color: #087cff;
    }

    .feature-icon {
        color: #2995ff;
        font-size: 21px;
        margin-bottom: 12px;
    }

    .feature b {
        display: block;
        color: #ffffff;
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 7px;
    }

    .feature span {
        display: block;
        color: #91a4bd;
        font-size: 12px;
        line-height: 1.7;
    }

    /* Footer */

    .profile-footer {
        text-align: center;
        margin-top: 55px;
        padding-top: 23px;
        border-top: 1px solid var(--line);
    }

    .profile-footer b {
        font-family: 'Poppins', sans-serif;
        font-size: 20px;
        font-weight: 900;
        letter-spacing: 5px;
        color: #2995ff;
    }

    .profile-footer p {
        color: #718096;
        font-size: 11px;
        letter-spacing: 1px;
        margin-top: 7px;
    }

    /* Mobile */

    @media(max-width: 700px) {

        .block-container {
            padding-top: 1.2rem;
        }

        .profile-header {
            margin-bottom: 22px;
        }

        .header-note {
            display: none;
        }

        .hero-title {
            font-size: 42px;
        }

        [data-testid="stForm"] {
            padding: 19px;
        }

        .features-grid {
            grid-template-columns: 1fr;
        }
    }

    </style>
    """
)


# =========================================================
# INITIAL PROFILE DATA
# =========================================================

profile_key = f"profile_initialized_{user_id}"

if profile_key not in st.session_state:

    old = get_profile(user_id)

    st.session_state["name_field"] = (
        old["name"] if old else ""
    )

    st.session_state["age_field"] = (
        int(old["age"]) if old and old["age"] is not None else None
    )

    st.session_state["height_field"] = (
        float(old["height"]) if old and old["height"] is not None else None
    )

    st.session_state["weight_field"] = (
        float(old["weight"]) if old and old["weight"] is not None else None
    )

    st.session_state["gender_field"] = (
        old["gender"] if old else None
    )

    st.session_state["errors"] = {}
    st.session_state["saved"] = False
    st.session_state["save_error"] = ""

    st.session_state[profile_key] = True


# =========================================================
# VALIDATION AND SAVE
# =========================================================

def submit_profile():

    s = st.session_state

    s["saved"] = False
    s["save_error"] = ""

    errors = validate_profile(
        s["name_field"],
        s["age_field"],
        s["gender_field"],
        s["height_field"],
        s["weight_field"]
    )

    s["errors"] = errors

    if errors:
        return

    profile = {
        "name": s["name_field"].strip(),
        "age": int(s["age_field"]),
        "gender": s["gender_field"],
        "height": float(s["height_field"]),
        "weight": float(s["weight_field"])
    }

    try:

        save_or_update_profile(user_id, profile)

        s["profile"] = profile
        s["saved"] = True
        s["errors"] = {}
        s["save_error"] = ""

    except Exception as e:

        s["saved"] = False
        s["save_error"] = str(e)


# =========================================================
# ERROR FIELD STYLING
# =========================================================

errors = st.session_state.get("errors", {})

red_css = ""

for field in errors:

    key = f".st-key-{field}_field"

    red_css += f"""
    {key} [data-baseweb="input"],
    {key} [data-baseweb="select"] > div {{
        border: 1px solid {RED} !important;
    }}

    {key} input::placeholder {{
        color: {RED} !important;
        opacity: 1 !important;
    }}
    """

if red_css:
    render_html(f"<style>{red_css}</style>")


# =========================================================
# BRAND HEADER
# =========================================================

render_html(
    """
    <div class="profile-header">

        <div>
            <div class="brand">
                <span>▰</span> A P E X
            </div>

            <div class="brand-note">
                SMART FITNESS
            </div>
        </div>

        <div class="header-note">
            YOUR FITNESS JOURNEY<br>
            STARTS HERE
        </div>

    </div>
    """
)


# =========================================================
# HERO SECTION
# =========================================================

render_html(
    """
    <div class="profile-hero">

        <div class="hero-kicker">
            PERSONAL FITNESS PROFILE
        </div>

        <div class="hero-title">
            YOUR PROFILE<span>.</span>
        </div>

        <div class="hero-sub">
            Tell us a little about yourself so APEX can organize
            your fitness information and personalize your experience.
        </div>

    </div>
    """
)


# =========================================================
# PROFILE FORM
# =========================================================

with st.form("profile_form"):

    render_html(
        """
        <div class="form-heading">
            Tell us about you
        </div>

        <div class="form-description">
            Complete your information below and save your profile.
        </div>
        """
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:

        st.text_input(
            "Full Name",
            key="name_field",
            placeholder=errors.get(
                "name",
                "Enter your name"
            )
        )

    with col2:

        st.number_input(
            "Age",
            min_value=1,
            max_value=100,
            step=1,
            value=None,
            key="age_field",
            placeholder=errors.get(
                "age",
                "Enter your age"
            )
        )

    col3, col4 = st.columns(2, gap="large")

    with col3:

        st.number_input(
            "Height (cm)",
            min_value=1.0,
            max_value=300.0,
            step=1.0,
            value=None,
            key="height_field",
            placeholder=errors.get(
                "height",
                "Enter your height"
            )
        )

    with col4:

        st.number_input(
            "Weight (kg)",
            min_value=1.0,
            max_value=500.0,
            step=1.0,
            value=None,
            key="weight_field",
            placeholder=errors.get(
                "weight",
                "Enter your weight"
            )
        )

    st.selectbox(
        "Gender",
        GENDERS,
        index=None,
        key="gender_field",
        placeholder=errors.get(
            "gender",
            "Select gender"
        )
    )

    st.form_submit_button(
        "SAVE MY PROFILE",
        on_click=submit_profile,
        use_container_width=True
    )


# =========================================================
# SAVE RESULT
# =========================================================

if st.session_state.get("saved", False):
    st.success("Profile saved successfully!")

if st.session_state.get("save_error"):
    st.error(
        "Could not save your profile. "
        + st.session_state["save_error"]
    )


# =========================================================
# FEATURES SECTION
# =========================================================

render_html(
    """
    <div class="features-title">
        THE APEX EXPERIENCE
    </div>

    <div class="features-grid">

        <div class="feature">
            <div class="feature-icon">✦</div>
            <b>Personalized Plans</b>
            <span>
                Organized around your profile and fitness information.
            </span>
        </div>

        <div class="feature">
            <div class="feature-icon">↗</div>
            <b>Track Your Progress</b>
            <span>
                Keep your information available as you use the platform.
            </span>
        </div>

        <div class="feature">
            <div class="feature-icon">♡</div>
            <b>Healthier Habits</b>
            <span>
                Build consistency and make every session count.
            </span>
        </div>

    </div>

    <div class="profile-footer">
        <b>A P E X</b>
        <p>STRONGER YOU. A HEALTHIER LIFE.</p>
    </div>
    """
)
