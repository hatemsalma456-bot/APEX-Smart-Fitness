import streamlit as st


#إزالة المسافات البادئة المشتركة
from textwrap import dedent


# =========================================================
# HTML RENDER HELPER
# =========================================================

def render_html(content, **kwargs):
    st.html(dedent(content).strip())


# =========================================================
# APEX SMART FITNESS - PUBLIC PRESENTATION PAGE
# =========================================================

GYM_NAME = "A P E X"
GYM_TAGLINE = "STRONGER YOU. A HEALTHIER LIFE."
GYM_EMAIL = "Add your gym email here"
GYM_PHONE = "Add your gym phone here"
GYM_ADDRESS = "Add your gym address here"
OPENING_HOURS = "Daily · 7:00 AM – 11:00 PM"

HERO_IMAGE = (
    "https://images.unsplash.com/photo-1534438327276-14e5300c3a48"
    "?auto=format&fit=crop&w=2200&q=90"
)

FACILITY_IMAGES = [
    "https://images.unsplash.com/photo-1583454110551-21f2fa2afe61?auto=format&fit=crop&w=900&q=85",
    "https://images.unsplash.com/photo-1571902943202-507ec2618e8f?auto=format&fit=crop&w=900&q=85",
    "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?auto=format&fit=crop&w=900&q=85",
]

CLASS_IMAGES = [
    "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=900&q=85",
    "https://images.unsplash.com/photo-1518611012118-696072aa579a?auto=format&fit=crop&w=900&q=85",
    "https://images.unsplash.com/photo-1540497077202-7c8a3999166f?auto=format&fit=crop&w=900&q=85",
]


# =========================================================
# CUSTOM STYLE
# =========================================================

render_html(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Poppins:wght@400;500;600;700;800;900&display=swap');

    :root {
        --bg: #030609;
        --panel: #080e16;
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
            radial-gradient(circle at 85% 5%, rgba(0,112,255,.13), transparent 28%),
            var(--bg);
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
    max-width: 1220px;
    padding-top: 3.5rem;
    padding-bottom: 3.5rem;
}

    [data-testid="stNavigation"] {
        background: rgba(3,6,9,.96);
    }

    [data-testid="stNavigation"] a {
        border-radius: 9px;
        font-weight: 600;
    }

    /* Brand header */

    .brand-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        padding: 12px 0 22px;
        margin-bottom: 24px;
        border-bottom: 1px solid var(--line);
    }

    .brand {
        font-family: 'Poppins', sans-serif;
        font-size: 30px;
        line-height: 1.2;
        font-weight: 900;
        letter-spacing: 1px;
        color: var(--text);
    }

    .brand-icon {
        color: var(--accent);
        margin-right: 8px;
        font-size: 25px;
    }

    .brand-note {
        color: var(--muted);
        font-size: 10px;
        letter-spacing: 4px;
        font-weight: 700;
        margin-top: 5px;
    }

    .brand-right {
        color: var(--muted);
        font-size: 11px;
        letter-spacing: 2px;
        font-weight: 700;
        text-align: right;
    }

    /* Internal navigation */

    .st-key-section_navigation {
        background: linear-gradient(100deg, #0b1420, #080e16);
        border: 1px solid var(--line);
        border-radius: 13px;
        padding: 7px 15px;
        margin-bottom: 28px;
    }

    .st-key-section_navigation [data-testid="stRadio"] > label {
        display: none;
    }

    .st-key-section_navigation div[role="radiogroup"] {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
    }

    .st-key-section_navigation div[role="radiogroup"] label {
        background: transparent;
        border: 1px solid transparent;
        border-radius: 9px;
        padding: 9px 22px;
        transition: all .2s ease;
    }

    .st-key-section_navigation div[role="radiogroup"] label:hover {
        background: rgba(8,124,255,.10);
        border-color: var(--line);
    }

    .st-key-section_navigation div[role="radiogroup"] label p {
        color: #dce7f7;
        font-size: 13px;
        font-weight: 700;
        margin: 0;
    }

    .st-key-section_navigation div[role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(100deg, #087cff, #0054d6);
        border-color: #168cff;
    }

    .st-key-section_navigation div[role="radiogroup"] label:has(input:checked) p {
        color: #ffffff;
    }

    /* Hero */

    .hero {
        min-height: 470px;
        border-radius: 20px;
        overflow: hidden;
        position: relative;
        display: flex;
        align-items: center;
        padding: clamp(30px, 6vw, 78px);
        background:
            linear-gradient(90deg, rgba(2,5,10,.97) 0%, rgba(2,7,15,.82) 45%, rgba(2,7,15,.18) 100%),
            linear-gradient(0deg, rgba(2,5,10,.40), rgba(2,5,10,.12)),
            url('""" + HERO_IMAGE + r"""') center/cover;
        border: 1px solid rgba(0,124,255,.45);
        box-shadow: 0 20px 55px rgba(0,0,0,.25);
    }

    .hero-content {
        max-width: 650px;
        position: relative;
        z-index: 2;
    }

    .eyebrow {
        color: #2995ff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 17px;
    }

    .hero h1 {
        font-family: 'Poppins', sans-serif;
        font-size: clamp(58px, 8vw, 100px);
        line-height: .95;
        letter-spacing: 1px;
        font-weight: 900;
        color: #fff;
        margin: 0 0 14px;
    }

    .hero-subtitle {
        color: #168cff;
        font-family: 'Poppins', sans-serif;
        font-size: clamp(20px, 3vw, 27px);
        font-weight: 800;
        letter-spacing: 6px;
        margin-bottom: 22px;
    }

    .hero p {
        max-width: 480px;
        color: #d1dced;
        font-size: 15px;
        line-height: 1.9;
        margin-bottom: 26px;
    }

    .hero-tag {
        display: inline-block;
        border: 1px solid rgba(0,124,255,.65);
        background: rgba(0,124,255,.13);
        color: #58adff;
        border-radius: 30px;
        padding: 11px 19px;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
    }

    /* Section headings */

    .section-kicker {
        color: #2995ff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin: 48px 0 12px;
    }

    .section-title {
        color: var(--text);
        font-family: 'Poppins', sans-serif;
        font-size: clamp(30px, 4vw, 48px);
        font-weight: 900;
        line-height: 1.15;
        margin: 0 0 15px;
        text-transform: uppercase;
    }

    .section-copy {
        color: var(--muted);
        line-height: 1.9;
        max-width: 720px;
        font-size: 14px;
        margin-bottom: 28px;
    }

    /* Feature cards */

    .feature-card {
        background: linear-gradient(145deg, #0d1724, #05090f);
        border: 1px solid var(--line);
        border-radius: 17px;
        padding: 26px;
        min-height: 190px;
        height: 100%;
        transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;
    }

    .feature-card:hover {
        transform: translateY(-6px);
        border-color: rgba(0,124,255,.75);
        box-shadow: 0 18px 38px rgba(0,91,210,.15);
    }

    .feature-icon {
        font-size: 27px;
        margin-bottom: 16px;
    }

    .feature-card h3 {
        color: #fff;
        font-family: 'Poppins', sans-serif;
        font-size: 20px;
        line-height: 1.35;
        margin: 0 0 11px;
    }

    .feature-card p {
        color: var(--muted);
        font-size: 13px;
        line-height: 1.8;
        margin: 0;
    }

    /* Image cards */

    .image-card {
        overflow: hidden;
        border-radius: 16px;
        background: linear-gradient(145deg, #0b1420, #05090f);
        border: 1px solid var(--line);
        transition: transform .25s ease, border-color .25s ease;
        height: 100%;
    }

    .image-card:hover {
        transform: translateY(-6px);
        border-color: var(--accent);
    }

    .image-card img {
        width: 100%;
        height: 210px;
        object-fit: cover;
        display: block;
    }

    .image-card-body {
        padding: 20px;
        min-height: 125px;
    }

    .image-card h3 {
        font-family: 'Poppins', sans-serif;
        color: #fff;
        font-size: 20px;
        line-height: 1.4;
        margin: 0 0 9px;
    }

    .image-card p {
        color: var(--muted);
        font-size: 13px;
        line-height: 1.8;
        margin: 0;
    }

    /* Highlight band */

    .highlight-band {
        margin-top: 42px;
        padding: 30px 34px;
        border-radius: 18px;
        background: linear-gradient(110deg, rgba(0,112,255,.20), rgba(0,112,255,.05));
        border: 1px solid rgba(0,124,255,.35);
    }

    .highlight-band h2 {
        color: #2995ff;
        font-family: 'Poppins', sans-serif;
        font-size: clamp(22px, 3vw, 30px);
        line-height: 1.3;
        margin: 0 0 10px;
    }

    .highlight-band p {
        color: #d4dced;
        line-height: 1.8;
        margin: 0;
        font-size: 14px;
    }

    /* Contact */

    .info-box {
        background: linear-gradient(145deg, #0b1420, #05090f);
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 20px;
        min-height: 100px;
        height: 100%;
    }

    .info-label {
        color: #2995ff;
        font-size: 10px;
        letter-spacing: 2px;
        font-weight: 800;
    }

    .info-value {
        color: #fff;
        font-size: 13px;
        line-height: 1.7;
        margin-top: 10px;
    }

    /* Footer */

    .footer {
        border-top: 1px solid var(--line);
        margin-top: 58px;
        padding: 24px 0 5px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 14px;
        flex-wrap: wrap;
        color: #818fa3;
        font-size: 10px;
        letter-spacing: 1.5px;
    }

    /* Buttons */

    .stButton > button {
        background: linear-gradient(100deg, #087cff, #0054d6);
        color: #ffffff;
        border: 0;
        border-radius: 30px;
        padding: .65rem 1.5rem;
        font-weight: 900;
        transition: all .25s ease;
    }

    .stButton > button:hover {
        background: #39a0ff;
        color: #ffffff;
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(0,124,255,.24);
    }

    /* Mobile */

    @media(max-width: 700px) {

        .block-container {
            padding-top: 1.2rem;
        }

        .brand {
            font-size: 25px;
        }

        .brand-right {
            display: none;
        }

        .st-key-section_navigation {
            padding: 5px;
        }

        .st-key-section_navigation div[role="radiogroup"] {
            gap: 4px;
        }

        .st-key-section_navigation div[role="radiogroup"] label {
            padding: 7px 10px;
        }

        .st-key-section_navigation div[role="radiogroup"] label p {
            font-size: 11px;
        }

        .hero {
            min-height: 420px;
            padding: 28px;
        }

        .hero-subtitle {
            letter-spacing: 3px;
        }

        .footer {
            flex-direction: column;
            align-items: flex-start;
        }
    }

[data-testid="stNavigation"] {
    margin-bottom: 18px;
}
    </style>
    """,
)


# =========================================================
# BRAND HEADER
# =========================================================

render_html(
    """
    <div class="brand-row">
        <div>
            <div class="brand">
                <span class="brand-icon">▰</span> A P E X
            </div>
            <div class="brand-note">SMART FITNESS</div>
        </div>

        <div class="brand-right">
            TRAIN SMARTER<br>
            LIVE STRONGER
        </div>
    </div>
    """
)


# =========================================================
# INTERNAL NAVIGATION
# =========================================================

with st.container(key="section_navigation"):

    page = st.radio(
        "Navigation",
        ["Home", "Facilities", "Classes", "About Us"],
        horizontal=True,
        label_visibility="collapsed",
        key="apex_internal_navigation",
    )


# =========================================================
# HOME
# =========================================================

if page == "Home":

    render_html(
        """
        <section class="hero">
            <div class="hero-content">
                <div class="eyebrow">SMART TRAINING STARTS HERE</div>

                <h1>A P E X</h1>

                <div class="hero-subtitle">SMART FITNESS</div>

                <p>
                    More than a gym. A space built for focus, confidence,
                    and consistent progress. Find your pace, bring your energy,
                    and make every session count.
                </p>

                <span class="hero-tag">TRAIN WITH PURPOSE</span>
            </div>
        </section>
        """
    )

    render_html(
        """
        <div class="section-kicker">THE SMART FITNESS EXPERIENCE</div>

        <div class="section-title">
            YOUR GOALS. YOUR PLAN. YOUR PROGRESS.
        </div>

        <div class="section-copy">
            Whether you are starting your fitness journey or looking for a
            fresh training environment, our space is designed to help you
            feel motivated, supported, and ready to move.
        </div>
        """
    )

    cols = st.columns(3, gap="large")

    features = [
        (
            "⚡",
            "ENERGY THAT MOVES YOU",
            "A motivating atmosphere that makes showing up feel worthwhile.",
        ),
        (
            "🏋️",
            "ROOM TO GET STRONG",
            "A dedicated training space with equipment for different fitness needs.",
        ),
        (
            "🤝",
            "A COMMUNITY THAT LIFTS",
            "A welcoming environment where every level belongs.",
        ),
    ]

    for col, (icon, title, desc) in zip(cols, features):

        with col:

            render_html(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{icon}</div>
                    <h3>{title}</h3>
                    <p>{desc}</p>
                </div>
                """
            )

    render_html(
        """
        <div class="highlight-band">
            <h2>SHOW UP. PUT IN THE WORK. REPEAT.</h2>
            <p>
                Progress is built one session at a time. Make this the place
                where your commitment turns into a habit.
            </p>
        </div>
        """
    )


# =========================================================
# FACILITIES
# =========================================================

elif page == "Facilities":

    render_html(
        """
        <div class="section-kicker">BUILT FOR EVERY SESSION</div>

        <div class="section-title">EXPLORE OUR FACILITIES</div>

        <div class="section-copy">
            Take a look around the spaces that make training focused,
            comfortable, and enjoyable.
        </div>
        """
    )

    facilities = [
        (
            "Strength Zone",
            FACILITY_IMAGES[0],
            "A dedicated area for resistance training and strength equipment.",
        ),
        (
            "Cardio Area",
            FACILITY_IMAGES[1],
            "Space for endurance sessions and keeping your movement varied.",
        ),
        (
            "Functional Training",
            FACILITY_IMAGES[2],
            "An open training area for mobility, conditioning, and movement.",
        ),
    ]

    cols = st.columns(3, gap="large")

    for col, (title, img, desc) in zip(cols, facilities):

        with col:

            render_html(
                f"""
                <div class="image-card">
                    <img src="{img}" alt="{title}">
                    <div class="image-card-body">
                        <h3>{title}</h3>
                        <p>{desc}</p>
                    </div>
                </div>
                """
            )

    render_html(
        """
        <div class="highlight-band">
            <h2>YOUR SPACE. YOUR PACE.</h2>
            <p>
                Choose the training environment that helps you stay consistent.
            </p>
        </div>
        """
    )


# =========================================================
# CLASSES
# =========================================================

elif page == "Classes":

    render_html(
        """
        <div class="section-kicker">MOVE YOUR WAY</div>

        <div class="section-title">TRAINING EXPERIENCES</div>

        <div class="section-copy">
            A look at the kinds of sessions and training styles available
            in a modern fitness environment.
        </div>
        """
    )

    classes = [
        (
            "Strength Training",
            CLASS_IMAGES[0],
            "Build confidence with resistance-based training and equipment.",
        ),
        (
            "Mind & Mobility",
            CLASS_IMAGES[1],
            "Focus on mobility, balance, flexibility, and controlled movement.",
        ),
        (
            "Conditioning",
            CLASS_IMAGES[2],
            "Bring energy to your session with full-body conditioning activities.",
        ),
    ]

    cols = st.columns(3, gap="large")

    for col, (title, img, desc) in zip(cols, classes):

        with col:

            render_html(
                f"""
                <div class="image-card">
                    <img src="{img}" alt="{title}">
                    <div class="image-card-body">
                        <h3>{title}</h3>
                        <p>{desc}</p>
                    </div>
                </div>
                """
            )


# =========================================================
# ABOUT US
# =========================================================

else:

    render_html(
        """
        <div class="section-kicker">MORE THAN A WORKOUT</div>

        <div class="section-title">ABOUT APEX</div>

        <div class="section-copy">
            We believe fitness is built through consistency, a positive
            environment, and the confidence to keep moving forward.
            Our goal is to make the gym a place where people feel welcome
            to work toward their own version of progress.
        </div>
        """
    )

    left, right = st.columns([1.15, 1], gap="large")

    with left:
        st.image(HERO_IMAGE, use_container_width=True)

    with right:

        render_html(
            """
            <div class="feature-card">
                <div class="eyebrow">OUR APPROACH</div>

                <h3 style="font-size:28px;">
                    CONSISTENCY OVER PERFECTION.
                </h3>

                <p>
                    We are here to create a welcoming training space with
                    room to learn, improve, and enjoy the process. Every
                    person starts somewhere, and every session is a chance
                    to take another positive step.
                </p>
            </div>
            """
        )

    render_html(
        """
        <div class="section-kicker">COME SAY HELLO</div>
        <div class="section-title">VISIT THE GYM</div>
        """
    )

    c1, c2, c3 = st.columns(3, gap="large")

    contact_items = [
        ("OPENING HOURS", OPENING_HOURS),
        ("LOCATION", GYM_ADDRESS),
        ("CONTACT", f"{GYM_PHONE} · {GYM_EMAIL}"),
    ]

    for col, (label, value) in zip([c1, c2, c3], contact_items):

        with col:

            render_html(
                f"""
                <div class="info-box">
                    <div class="info-label">{label}</div>
                    <div class="info-value">{value}</div>
                </div>
                """
            )


# =========================================================
# FOOTER
# =========================================================

render_html(
    f"""
    <div class="footer">
        <div>© 2026 {GYM_NAME}. ALL RIGHTS RESERVED.</div>
        <div>{GYM_TAGLINE}</div>
    </div>
    """
)
