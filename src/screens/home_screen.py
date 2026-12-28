from datetime import datetime, timedelta, timezone

import streamlit as st

from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.base_layout import style_base_layout, style_background_home


HOME_CSS = """
<style>
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(25px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50%      { transform: translateY(-10px); }
}

/* Cards */
[data-testid="stColumn"] {
    animation: fadeUp 0.7s ease backwards;
    transition: translate 0.3s ease, box-shadow 0.3s ease;
}
[data-testid="stColumn"]:hover {
    translate: 0 -10px;
    box-shadow: 0 18px 40px rgba(20, 20, 80, 0.35);
}
[data-testid="stColumn"] h2 { color: #2b2f77 !important; }
[data-testid="stColumn"] p.card-text { color: #4a4e8f; font-size: 0.95rem; }
[data-testid="stColumn"] img { animation: float 3s ease-in-out infinite; }

/* Buttons */
.stButton button { transition: transform 0.2s ease, box-shadow 0.2s ease; }
.stButton button:hover {
    transform: scale(1.07);
    box-shadow: 0 8px 20px rgba(60, 70, 200, 0.45);
}

/* Greeting and badges */
.greeting { text-align: center; color: white; font-size: 1.15rem; }
.badges {
    display: flex; justify-content: center; flex-wrap: wrap;
    gap: 12px; margin-bottom: 20px;
}
.badges span {
    background: rgba(255, 255, 255, 0.18); color: white;
    padding: 8px 18px; border-radius: 30px; transition: 0.2s;
}
.badges span:hover { background: white; color: #2b2f77; }

/* How it works tabs */
[data-testid="stTabs"] button p,
[data-testid="stTabs"] [data-testid="stMarkdownContainer"] * { color: white; }
</style>
"""


def get_greeting():
    ist = timezone(timedelta(hours=5, minutes=30))
    now = datetime.now(ist)
    if now.hour < 12:
        wish = "Good morning ☀️"
    elif now.hour < 17:
        wish = "Good afternoon 🌤️"
    else:
        wish = "Good evening 🌙"
    return f"{wish} · {now.strftime('%A, %d %B %Y')}"


def open_portal(role):
    st.session_state['login_type'] = role
    st.rerun()


def home_screen():
    header_home()
    style_background_home()
    style_base_layout()
    st.markdown(HOME_CSS, unsafe_allow_html=True)

    st.markdown(f"<p class='greeting'>{get_greeting()}</p>", unsafe_allow_html=True)
    st.markdown(
        "<div class='badges'><span>📸 Face attendance</span>"
        "<span>🎙️ Voice attendance</span><span>🔗 QR class joining</span></div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.header("I'm Student")
        st.image("https://i.ibb.co/844D9Lrt/mascot-student.png", width=120)
        st.markdown("<p class='card-text'>Join classes and track your attendance.</p>",
                    unsafe_allow_html=True)
        if st.button('Student Portal', type='primary',
                     icon=':material/arrow_outward:', icon_position='right'):
            open_portal('student')

    with col2:
        st.header("I'm Teacher")
        st.image("https://i.ibb.co/CsmQQV6X/mascot-prof.png", width=145)
        st.markdown("<p class='card-text'>Create subjects and take attendance.</p>",
                    unsafe_allow_html=True)
        if st.button('Teacher Portal', type='primary',
                     icon=':material/arrow_outward:', icon_position='right'):
            open_portal('teacher')

    st.subheader("How it works")
    student_tab, teacher_tab = st.tabs(["🎓 For students", "🧑‍🏫 For teachers"])
    with student_tab:
        st.markdown("1. Open the Student Portal\n2. Sign in or register\n"
                    "3. Join a class using its code or QR\n4. Check your attendance")
    with teacher_tab:
        st.markdown("1. Open the Teacher Portal\n2. Log in and create a subject\n"
                    "3. Share the class QR code\n4. Take attendance by photo or voice")

    footer_home()
