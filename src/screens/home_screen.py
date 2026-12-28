import streamlit as st

from src.components.footer import footer_home
from src.ui.base_layout import style_base_layout, style_background_home


HOME_CSS = """
<style>
.stMainBlockContainer { padding-top: 1.5rem !important; }

.brand { text-align: center; }
.brand img { width: 80px; }
.brand h1 {
    font-size: 3rem !important; line-height: 1.2 !important;
    margin: 0 !important; padding: 0 !important; color: #e0e3ff !important;
}

[data-testid="stColumn"] {
    padding: 1.2rem 1.8rem !important;
    border-radius: 32px !important;
    text-align: center;
    transition: translate 0.3s ease, box-shadow 0.3s ease;
}
[data-testid="stColumn"]:hover {
    translate: 0 -8px;
    box-shadow: 0 16px 35px rgba(20, 20, 80, 0.35);
}
[data-testid="stColumn"] h2 {
    font-size: 1.7rem !important; color: #2b2f77 !important;
    text-align: center; margin: 0 !important;
}
.mascot { height: 110px; margin: 8px 0; }
.card-text { color: #4a4e8f; margin: 0; }

.stButton button { transition: transform 0.2s ease; }
.stButton button:hover { transform: scale(1.04); }

.spacer { height: 35vh; }
</style>
"""


def portal_card(title, image_url, text, button_label, role):
    st.header(title, anchor=False)
    st.markdown(
        f"<img class='mascot' src='{image_url}'><p class='card-text'>{text}</p>",
        unsafe_allow_html=True,
    )
    if st.button(button_label, type='primary', width='stretch',
                 icon=':material/arrow_outward:', icon_position='right'):
        st.session_state['login_type'] = role
        st.rerun()


def home_screen():
    style_background_home()
    style_base_layout()
    st.markdown(HOME_CSS, unsafe_allow_html=True)

    st.markdown(
        "<div class='brand'>"
        "<img src='https://i.ibb.co/YTYGn5qV/logo.png'>"
        "<h1>ROLLCALL</h1></div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        portal_card("I'm Student", "https://i.ibb.co/844D9Lrt/mascot-student.png",
                    "Join classes and track attendance.", "Student Portal", "student")
    with col2:
        portal_card("I'm Teacher", "https://i.ibb.co/CsmQQV6X/mascot-prof.png",
                    "Create subjects and take attendance.", "Teacher Portal", "teacher")

    st.markdown("<div class='spacer'></div>", unsafe_allow_html=True)
    footer_home()
