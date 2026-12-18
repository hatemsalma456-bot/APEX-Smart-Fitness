
import streamlit as st

from Login.backend.authentication import (
    init_auth_db,
    authenticate_user,
    register_user,
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="APEX | Smart Fitness",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# =====================================================
# SESSION MANAGEMENT
# =====================================================

def init_session_state():
    defaults = {
        "logged_in": False,
        "user_id": None,
        "username": None,
        "name": None,
        "role": None,
        "user": None,
        "auth_page": "Sign In",
        "auth_flash": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def logout():
    keys = [
        "logged_in",
        "user_id",
        "username",
        "name",
        "role",
        "user",
        "initialized",
        "profile",
        "saved",
    ]

    for key in keys:
        st.session_state.pop(key, None)

    st.rerun()


def set_user_session(user_data):
    st.session_state["logged_in"] = True
    st.session_state["user_id"] = user_data["user_id"]
    st.session_state["username"] = user_data["username"]
    st.session_state["name"] = user_data.get("name") or user_data["username"]
    st.session_state["role"] = user_data["role"]
    st.session_state["user"] = user_data

    # Reset temporary page states after login
    st.session_state.pop("initialized", None)
    st.session_state.pop("profile", None)


# =====================================================
# CUSTOM DESIGN
# =====================================================


def load_css():
    st.markdown(
        """
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
        );

        :root {
            --bg: #000000;
            --panel: #0B0F16;
            --panel2: #111827;
            --blue: #2f7bff;
            --blue-hover: #4b8fff;
            --white: #FFFFFF;
            --muted: #A1A8B3;
            --border: #252D39;
        }

        /* General */

        #MainMenu, footer, header {
            visibility: hidden;
        }

        .stApp {
            background: var(--bg);
            color: var(--white);
        }

        .stApp,
        .stApp p,
        .stApp label,
        .stApp input,
        .stApp button {
            font-family: 'Inter', sans-serif;
        }

        .block-container {
            max-width: 760px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        /* Navigation */

        .apex-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0 22px 0;
            border-bottom: 1px solid var(--border);
        }

        .apex-logo {
            font-size: 25px;
            font-weight: 800;
            letter-spacing: 7px;
            color: var(--white);
        }

        .nav-caption {
            color: var(--muted);
            font-size: 12px;
            letter-spacing: 2px;
        }

        /* Hero */

        .hero {
            padding: 55px 0 30px 0;
        }

        .hero-tag {
            color: var(--blue);
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 3px;
        }

        .hero-title {
            font-size: 66px;
            line-height: 1.1;
            font-weight: 800;
            letter-spacing: 5px;
            color: var(--white);
            margin: 15px 0;
        }

        .hero-title span {
            color: var(--blue);
        }

        .hero-description {
            color: var(--muted);
            font-size: 15px;
            line-height: 1.8;
            max-width: 560px;
        }

        /* Forms */

        [data-testid="stForm"] {
            background: var(--panel);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 28px;
        }

        [data-testid="stTextInput"] label {
            color: #D1D5DB !important;
            font-size: 13px !important;
            font-weight: 600 !important;
        }

        [data-baseweb="input"] {
            background: #080B11 !important;
            border: 1px solid #303947 !important;
            border-radius: 10px !important;
        }

        [data-baseweb="input"]:focus-within {
            border-color: var(--blue) !important;
        }

        [data-baseweb="input"] input {
            color: var(--white) !important;
            -webkit-text-fill-color: var(--white) !important;
            caret-color: var(--blue) !important;
        }

        [data-baseweb="input"] input::placeholder {
            color: #777F8C !important;
            -webkit-text-fill-color: #777F8C !important;
        }

        /* Buttons */

        [data-testid="stFormSubmitButton"] button,
        .stButton > button {
            width: 100%;
            background: var(--blue) !important;
            color: var(--white) !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            min-height: 45px;
            transition: 0.2s;
        }

        [data-testid="stFormSubmitButton"] button:hover,
        .stButton > button:hover {
            background: var(--blue-hover) !important;
            color: var(--white) !important;
        }

        /* Tabs */

        button[data-baseweb="tab"] {
            color: var(--muted) !important;
            font-weight: 600 !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: var(--blue) !important;
        }

        div[data-baseweb="tab-highlight"] {
            background: var(--blue) !important;
        }

        /* Selectbox */

        [data-baseweb="select"] > div {
            background: #080B11 !important;
            border: 1px solid #303947 !important;
            border-radius: 10px !important;
        }

        [data-baseweb="select"] span {
            color: var(--white) !important;
        }

        /* Authenticated card */

        .account-card {
            background: var(--panel);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 28px;
            margin-top: 25px;
        }

        .account-label {
            color: var(--blue);
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
        }

        .account-name {
            color: var(--white);
            font-size: 25px;
            font-weight: 700;
            margin-top: 10px;
        }

        .account-detail {
            color: var(--muted);
            font-size: 14px;
            margin-top: 10px;
        }

        /* Footer */

        .apex-footer {
            text-align: center;
            margin-top: 55px;
            padding-top: 22px;
            border-top: 1px solid var(--border);
        }

        .apex-footer strong {
            color: var(--blue);
            font-size: 18px;
            letter-spacing: 6px;
        }

        .apex-footer p {
            color: #747D8A;
            font-size: 12px;
            margin-top: 8px;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# =====================================================
# HEADER AND FOOTER
# =====================================================

def render_header():
    st.markdown(
        """
        <div class="apex-nav">
            <div class="apex-logo">APEX</div>
            <div class="nav-caption">SMART FITNESS</div>
        </div>

        <div class="hero">
            <div class="hero-tag">WELCOME TO YOUR FITNESS JOURNEY</div>
            <div class="hero-title">BUILD YOUR <span>BEST.</span></div>
            <div class="hero-description">
                Your fitness journey starts here.
                Sign in to access your account and
                manage your personalized fitness experience.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    st.markdown(
        """
        <div class="apex-footer">
            <strong>APEX</strong>
            <p>Stronger you. A healthier life.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =====================================================
# LOGIN
# =====================================================

def render_login_form():

    with st.form("apex_login_form"):

        st.subheader("Sign in to your account")

        username = st.text_input(
            "Username",
            placeholder="Enter your username",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
        )

        submitted = st.form_submit_button(
            "Sign In",
            use_container_width=True,
        )

        if submitted:

            if not username.strip() or not password:
                st.error("Please enter your username and password.")
                return

            try:
                success, user_data, message = authenticate_user(
                    username.strip(),
                    password,
                )

                if success and user_data:

                    set_user_session(user_data)

                    st.success("Login successful. Welcome to APEX!")
                    st.rerun()

                else:
                    st.error(message or "Invalid username or password.")

            except Exception:
                st.error(
                    "Unable to complete login. Please try again later."
                )


# =====================================================
# REGISTRATION
# =====================================================

def render_register_form():

    with st.form("apex_register_form"):

        st.subheader("Create your account")

        name = st.text_input(
            "Full Name",
            placeholder="Enter your full name",
        )

        username = st.text_input(
            "Username",
            placeholder="Choose a username",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Create a password",
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter your password",
        )

        submitted = st.form_submit_button(
            "Create Account",
            use_container_width=True,
        )

        if submitted:

            if not all(
                value.strip()
                for value in (name, username, password, confirm_password)
            ):
                st.error("Please complete all fields.")
                return

            try:
                success, message = register_user(
                    username=username.strip(),
                    name=name.strip(),
                    password=password,
                    confirm_password=confirm_password,
                    role="user",
                )

                if success:
                    st.session_state["auth_page"] = "Sign In"
                    st.session_state["auth_flash"] = (
                        "Account created successfully! Please sign in."
                    )
                    st.rerun()
                else:
                    st.error(message)

            except Exception:
                st.error(
                    "Unable to create your account. Please try again later."
                )


# =====================================================
# AUTHENTICATED HOME
# =====================================================

def render_authenticated_home():

    user_id = st.session_state.get("user_id")
    username = st.session_state.get("username")
    name = st.session_state.get("name") or username
    role = st.session_state.get("role")

    st.markdown(
        f"""
        <div class="account-card">
            <div class="account-label">ACCOUNT INFORMATION</div>
            <div class="account-name">Welcome, {name}</div>
            <div class="account-detail">
                Username: @{username}<br>
                Account ID: {user_id}<br>
                Account Role: {str(role).upper()}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if role == "admin":
        st.success("Administrator account recognized.")
        st.info(
            "Your administrator dashboard is available through the main navigation."
        )
    else:
        st.success("Your account is active.")
        st.info(
            "You are signed in successfully. Your fitness services "
            "will be available through the user dashboard."
        )

    if st.button("Logout", use_container_width=True):
        logout()


# =====================================================
# MAIN APPLICATION
# =====================================================

def main():

    init_session_state()

    try:
        init_auth_db()
    except Exception:
        st.error(
            "The authentication service could not connect to the database."
        )
        st.stop()

    load_css()
    render_header()

    if (
        st.session_state["logged_in"]
        and st.session_state["user_id"] is not None
    ):
        render_authenticated_home()

    else:

        # Show a one-time success notification after returning to Login.
        flash_message = st.session_state.pop("auth_flash", None)
        if flash_message:
            st.toast(flash_message, icon="✅")

        # Navigation buttons (unlike fixed tabs, these can be changed
        # programmatically after successful registration).
        nav_login, nav_register = st.columns(2)

        with nav_login:
            if st.button(
                "Sign In",
                key="show_login",
                use_container_width=True,
                type="primary" if st.session_state["auth_page"] == "Sign In" else "secondary",
            ):
                st.session_state["auth_page"] = "Sign In"
                st.rerun()

        with nav_register:
            if st.button(
                "Create Account",
                key="show_register",
                use_container_width=True,
                type="primary" if st.session_state["auth_page"] == "Create Account" else "secondary",
            ):
                st.session_state["auth_page"] = "Create Account"
                st.rerun()

        st.write("")

        if st.session_state["auth_page"] == "Create Account":
            render_register_form()
        else:
            render_login_form()

    render_footer()


if __name__ == "__main__":
    main()
