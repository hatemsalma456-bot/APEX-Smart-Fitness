# عرض صفحة Streamlit.
# اختيار أيام التمرين.
# زر Generate.
# عرض جدول التمارين.
# إرسال الخطة للحفظ في قاعدة البيانات.

import streamlit as st

from workout.workout_generator import (
    generate_workout_plan,
    get_workout_split,
    validate_days,
    validate_exercise_ids
)


from Database.database import (
    save_plan,
    add_plan_exercise,
    get_plan
)



# ================= HELPER =================

def render_html(html: str):
    """
    يشيل المسافات البادئة والأسطر الفاضية من الـ HTML
    عشان Markdown ما يفهمهاش على إنها code block.
    """
    cleaned = "\n".join(
        line.strip() for line in html.splitlines() if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


# ================= PAGE CONFIG =================

st.set_page_config(
    page_title="A P E X | Workout Plan",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ================= CUSTOM CSS =================

st.markdown(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Poppins:wght@400;500;600;700;800;900&display=swap');


    /* ================= GENERAL ================= */

    :root {
        --bg: #080E18;
        --surface: #111D2D;
        --surface-light: #17263A;
        --text: #FFFFFF;
        --muted: #A5B4C7;
        --accent: #087CFF;
        --accent-light: #102D50;
        --border: #24364D;
        --sidebar: #080E18;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(
                circle at 90% 0%,
                rgba(8,124,255,.12),
                transparent 30%
            ),
            #080E18 !important;

        color: #FFFFFF !important;
    }

    [data-testid="stAppViewContainer"] {
        background: #080E18 !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1250px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    #MainMenu,
    footer,
    header {
        visibility: hidden;
    }


    /* ================= HEADINGS ================= */

    h1, h2, h3, h4 {
        font-family: 'Poppins', sans-serif !important;
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }

    p, label {
        color: var(--muted);
    }


    /* ================= HEADER ================= */

    .page-header {
        background: linear-gradient(
            120deg,
            #080E18,
            #102D50,
            #164A7B
        );

        padding: 38px 42px;
        border-radius: 20px;
        margin-bottom: 30px;

        position: relative;
        overflow: hidden;

        animation: fadeDown .7s ease both;

        border: 1px solid #24364D;

        box-shadow: 0 12px 30px rgba(0,0,0,.25);
    }

    .page-header::after {
        content: "";
        position: absolute;
        width: 250px;
        height: 250px;
        border-radius: 50%;
        background: rgba(8,124,255,.18);
        right: -60px;
        top: -100px;
    }

    .header-brand {
        color: #49A5FF;
        font-family: 'Poppins', sans-serif;
        font-size: 15px;
        font-weight: 800;
        letter-spacing: 4px;
        margin-bottom: 12px;
    }

    .header-title {
        color: #FFFFFF;
        font-family: 'Poppins', sans-serif;
        font-size: clamp(30px, 5vw, 48px);
        font-weight: 900;
        line-height: 1.2;
        margin-bottom: 10px;
    }

    .header-title span {
        color: #49A5FF;
    }

    .header-description {
        color: #B8CBE0;
        font-size: 15px;
        line-height: 1.7;
    }


    /* ================= SECTION TITLES ================= */

    .section-kicker {
        color: #49A5FF;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .section-title {
        color: #FFFFFF;
        font-family: 'Poppins', sans-serif;
        font-size: 30px;
        font-weight: 900;
        margin-bottom: 8px;
    }

    .section-description {
        color: #A5B4C7;
        font-size: 14px;
        line-height: 1.7;
        margin-bottom: 22px;
    }


    /* ================= INPUTS ================= */

    [data-testid="stSelectbox"] label {
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }

    [data-baseweb="select"] > div {
        background-color: #111D2D !important;
        border: 1px solid #24364D !important;
        border-radius: 10px !important;
        min-height: 48px;
    }

    [data-baseweb="select"] * {
        color: #FFFFFF !important;
    }

    [data-baseweb="select"] > div:hover {
        border-color: #087CFF !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"] {
        background-color: #111D2D !important;
    }

    [role="option"] {
        background-color: #111D2D !important;
        color: #FFFFFF !important;
    }

    [role="option"]:hover {
        background-color: #102D50 !important;
    }


    /* ================= GENERATE BUTTON ================= */

    .stButton > button {
        width: 100%;

        background: linear-gradient(
            100deg,
            #087CFF,
            #0054D6
        );

        color: #FFFFFF !important;
        border: none;
        border-radius: 10px;

        padding: 13px 24px;

        font-family: 'Poppins', sans-serif;
        font-size: 14px;
        font-weight: 800;

        transition: all .25s ease;

        box-shadow: 0 6px 16px rgba(8,124,255,.20);
    }

    .stButton > button p,
    .stButton > button span,
    .stButton > button div {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }

    .stButton > button:hover {
        background: linear-gradient(
            100deg,
            #2493FF,
            #087CFF
        );

        transform: translateY(-3px);

        box-shadow: 0 10px 22px rgba(8,124,255,.28);
    }


    /* ================= WORKOUT CARD ================= */

    .workout-card {
        background: linear-gradient(
            135deg,
            #111D2D,
            #0D1725
        );

        border: 1px solid #24364D;
        border-left: 5px solid #087CFF;

        border-radius: 14px;

        padding: 22px 25px;
        margin-top: 25px;
        margin-bottom: 15px;

        box-shadow: 0 8px 25px rgba(0,0,0,.20);

        animation: riseIn .6s ease both;

        transition: all .3s ease;
    }

    .workout-card:hover {
        border-color: #087CFF;
        transform: translateY(-3px);

        box-shadow: 0 12px 30px rgba(8,124,255,.12);
    }

    .workout-day {
        color: #FFFFFF;
        font-family: 'Poppins', sans-serif;
        font-size: 22px;
        font-weight: 900;
    }

    .workout-label {
        color: #49A5FF;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 2px;
        margin-bottom: 5px;
    }


    /* ================= DATAFRAME ================= */

    [data-testid="stDataFrame"] {
        background: #111D2D !important;

        border: 1px solid #24364D;
        border-radius: 12px;

        padding: 5px;

        box-shadow: 0 8px 25px rgba(0,0,0,.18);

        animation: riseIn .6s ease both;
    }

    [data-testid="stDataFrame"] iframe {
        border-radius: 10px;
    }


    /* ================= SUCCESS MESSAGE ================= */

    [data-testid="stAlert"] {
        border-radius: 12px;

        border: 1px solid #087CFF;
        background: #102D50 !important;

        color: #FFFFFF !important;

        animation: riseIn .5s ease both;
    }

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {
        color: #FFFFFF !important;
    }


    /* ================= DIVIDER ================= */

    hr {
        border-color: #24364D;
        margin: 30px 0;
    }


    /* ================= ANIMATIONS ================= */

    @keyframes riseIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes fadeDown {
        from {
            opacity: 0;
            transform: translateY(-15px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }


    /* ================= RESPONSIVE ================= */

    @media(max-width: 700px) {

        .page-header {
            padding: 28px 22px;
        }

        .header-title {
            font-size: 32px;
        }

        .section-title {
            font-size: 25px;
        }

    }

    </style>
    """,
    unsafe_allow_html=True
)


# ================= WORKOUT PLAN =================

render_html(
    """
    <div class="section-kicker">
        PERSONAL TRAINING
    </div>

    <div class="section-title">
        Choose Your Training Days
    </div>

    <div class="section-description">
        Select how many days you want to train per week
        to generate your workout schedule.
    </div>
    """
)


col1, col2 = st.columns([2, 1], gap="large")

with col1:

    days = st.selectbox(
        "Number of Training Days",
        [1, 2, 3, 4, 5, 6]
    )

with col2:

    st.markdown("<br>", unsafe_allow_html=True)

    generate = st.button(
        "⚡ Generate Workout Plan",
        use_container_width=True
    )




# ================= DISPLAY WORKOUT PLAN =================

user_id = st.session_state.get("user_id")

if user_id is None:
    st.error("Please login first.")
    st.stop()


# ================= GENERATE AND SAVE =================

if generate:

    if not validate_days(days):
        st.error("Invalid training days.")

    else:
        missing_exercises = validate_exercise_ids()

        if missing_exercises:
            st.error(
                f"Missing exercises in database: {missing_exercises}"
            )

        else:
            try:
                workout_plan = generate_workout_plan(days)
                split = get_workout_split(days)

                plan_id = save_plan(
                    user_id,
                    days,
                    ", ".join(split),
                    None
                )

                if plan_id is None:
                    st.error("Could not save workout plan.")
                    st.stop()

                for day, exercises in workout_plan.items():
                    for exercise in exercises:
                        add_plan_exercise(
                            plan_id,
                            exercise["exercise_id"],
                            day,
                            exercise["sets"],
                            exercise["reps"]
                        )

                st.success(
                    "Workout plan generated and saved successfully!"
                )

            except Exception as e:
                st.error(f"Error generating workout plan: {e}")


# ================= LOAD SAVED PLAN =================

saved_data = get_plan(user_id)

if saved_data is None:

    st.info(
        "You don't have a saved workout plan yet. "
        "Generate your first plan above!"
    )

else:

    plan = saved_data["plan"]
    exercises = saved_data["exercises"]

    st.markdown("---")

    st.markdown(
        f"""
        <div class="section-kicker">YOUR PERSONAL PLAN</div>
        <div class="section-title">YOUR WORKOUT SCHEDULE</div>
        <div class="section-description">
            Training days: {plan["training_days"]}
            <br>
            Workout split: {plan["workout_split"]}
        </div>
        """,
        unsafe_allow_html=True
    )

    # Group exercises by workout day
    grouped_exercises = {}

    for exercise in exercises:
        day = exercise["workout_day"]

        if day not in grouped_exercises:
            grouped_exercises[day] = []

        grouped_exercises[day].append(exercise)

    # Display each workout day
    for day, day_exercises in grouped_exercises.items():

        render_html(
            f"""
            <div class="workout-card">
                <div class="workout-label">
                    YOUR WORKOUT SCHEDULE
                </div>
                <div class="workout-day">
                    {day}
                </div>
            </div>
            """
        )

        exercise_data = []

        for exercise in day_exercises:
            exercise_data.append({
                "Exercise": exercise["exercise_name"],
                "Target Muscle": exercise["target_muscle"],
                "Sets": exercise["sets"],
                "Reps": (
                    f'{exercise["reps"]} or To muscular failure'
                )
            })

        st.dataframe(
            exercise_data,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("")
