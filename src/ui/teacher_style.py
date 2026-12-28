import streamlit as st

TEACHER_CSS = """
<style>
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.stMainBlockContainer { animation: fadeUp 0.6s ease; }

/* Readable headings and labels */
.stApp h2, .stApp h3 { color: #2b2f77 !important; }
[data-testid="stWidgetLabel"] p { color: #2b2f77 !important; font-weight: 600; }

/* Light input boxes with a glow on focus */
[data-testid="stTextInputRootElement"] {
    background: white !important;
    border: 2px solid #c5c8f5 !important;
    border-radius: 12px !important;
    transition: 0.2s;
}
[data-testid="stTextInputRootElement"]:focus-within {
    border-color: #5a64e8 !important;
    box-shadow: 0 0 0 4px rgba(90, 100, 232, 0.2);
}
[data-testid="stTextInputRootElement"] * { background-color: transparent; }
[data-testid="stTextInputRootElement"] input {
    color: #1f2250 !important;
    -webkit-text-fill-color: #1f2250;
}

/* Button hover effect */
.stButton button { transition: transform 0.2s ease, box-shadow 0.2s ease; }
.stButton button:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 22px rgba(43, 47, 119, 0.3);
}
</style>
"""


def style_teacher_portal():
    st.markdown(TEACHER_CSS, unsafe_allow_html=True)