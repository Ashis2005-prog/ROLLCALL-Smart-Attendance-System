import time

import numpy as np
import streamlit as st
from PIL import Image

from src.ui.base_layout import style_background_dashboard, style_base_layout
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import (
    get_all_students, create_student, get_student_subjects,
    get_student_attendance, unenroll_student_to_subject,
)


STUDENT_CSS = """
<style>
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.stMainBlockContainer { animation: fadeUp 0.6s ease; }

[data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { color: #2b2f77 !important; }
[data-testid="stWidgetLabel"] p,
[data-testid="stMetric"] *,
[data-testid="stProgress"] p,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] li { color: #2b2f77 !important; }

[data-testid="stMetric"] {
    background: white; border-radius: 16px; padding: 14px 18px;
    transition: transform 0.2s ease;
}
[data-testid="stMetric"]:hover { transform: translateY(-5px); }

.stButton button { transition: transform 0.2s ease, box-shadow 0.2s ease; }
.stButton button:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 22px rgba(43, 47, 119, 0.3);
}

.steps { display: flex; justify-content: center; flex-wrap: wrap; gap: 12px; }
.steps span {
    background: white; color: #2b2f77; padding: 10px 18px;
    border-radius: 30px; font-weight: 600; transition: 0.2s;
}
.steps span:hover { background: #5a64e8; color: white; }
</style>
"""


def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data['student_id']

    if st.session_state.pop('new_account', False):
        st.balloons()

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"Welcome, {student_data['name']} 👋")
        if st.button("Logout", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data
            st.rerun()

    st.space()

    with st.spinner('Loading your enrolled subjects..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}
    for log in logs:
        stats = stats_map.setdefault(log['subject_id'], {"total": 0, "attended": 0})
        stats['total'] += 1
        if log.get('is_present'):
            stats['attended'] += 1

    # Summary of enrolled subjects only
    enrolled_ids = [node['subjects']['subject_id'] for node in subjects]
    total = sum(stats_map.get(sid, {}).get('total', 0) for sid in enrolled_ids)
    attended = sum(stats_map.get(sid, {}).get('attended', 0) for sid in enrolled_ids)

    m1, m2, m3 = st.columns(3)
    m1.metric("📚 Subjects", len(subjects))
    m2.metric("✅ Classes attended", f"{attended}/{total}")
    m3.metric("📈 Overall attendance", f"{attended / total:.0%}" if total else "—")

    st.space()

    c1, c2 = st.columns(2)
    with c1:
        st.header('Your Enrolled Subjects')
    with c2:
        if st.button('Enroll in Subject', type='primary', width='stretch'):
            enroll_dialog()

    st.divider()

    if not subjects:
        st.info("You haven't enrolled in any subject yet. Click **Enroll in Subject** to start.")
        footer_dashboard()
        return

    search = st.text_input("🔍 Search your subjects", placeholder="Type a subject name or code")
    query = search.strip().lower()
    shown = [
        node['subjects'] for node in subjects
        if query in node['subjects']['name'].lower()
        or query in node['subjects']['subject_code'].lower()
    ]

    if not shown:
        st.warning("No subject matches your search.")

    cols = st.columns(2)
    for i, sub in enumerate(shown):
        sid = sub['subject_id']
        stats = stats_map.get(sid, {"total": 0, "attended": 0})

        def card_footer():
            if stats['total']:
                ratio = stats['attended'] / stats['total']
                status = "🟢 On track" if ratio >= 0.75 else "🔴 Below 75%"
                st.progress(ratio, text=f"{ratio:.0%} attendance · {status}")
            else:
                st.progress(0.0, text="No classes held yet")

            with st.popover("Unenroll", icon=':material/delete_forever:', width='stretch'):
                st.write(f"Leave **{sub['name']}**?")
                if st.button("Yes, unenroll", key=f"unenroll_{sid}", type='primary'):
                    unenroll_student_to_subject(student_id, sid)
                    st.toast(f"Unenrolled from {sub['name']} successfully!")
                    time.sleep(1)
                    st.rerun()

        with cols[i % 2]:
            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=[
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],
                footer_callback=card_footer,
            )

    footer_dashboard()


def student_screen():
    style_background_dashboard()
    style_base_layout()
    st.markdown(STUDENT_CSS, unsafe_allow_html=True)

    if "student_data" in st.session_state:
        student_dashboard()
        return

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using FaceID', text_alignment='center')
    st.markdown(
        "<div class='steps'><span>1. Allow camera</span>"
        "<span>2. Take photo</span><span>3. You're in!</span></div>",
        unsafe_allow_html=True,
    )
    st.space()

    with st.expander("💡 Tips for a good scan"):
        st.markdown("- Face the light\n- Look straight at the camera\n- Only one person in the frame")

    show_registration = False
    photo_source = st.camera_input("Position your face in the center")

    if photo_source:
        img = np.array(Image.open(photo_source))

        with st.spinner('AI is scanning..'):
            detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:
                st.warning('Face not found!')
            elif num_faces > 1:
                st.warning('Multiple faces found')
            elif detected:
                student_id = list(detected.keys())[0]
                student = next(
                    (s for s in get_all_students() if s['student_id'] == student_id), None
                )
                if student:
                    st.session_state.is_logged_in = True
                    st.session_state.user_role = 'student'
                    st.session_state.student_data = student
                    st.toast(f"Welcome Back {student['name']}")
                    time.sleep(1)
                    st.rerun()
            else:
                st.info('Face not recognized! You might be a new student!')
                show_registration = True

    if show_registration:
        with st.container(border=True):
            st.header('Register new Profile')
            new_name = st.text_input("Enter your name", placeholder='E.g. Hamza Rizvi')

            st.subheader('Optional : Voice Enrollment')
            st.info("Enroll your voice for voice-only attendance")

            audio_data = None
            try:
                audio_data = st.audio_input('Record a short phrase like "I am present, my name is Akash."')
            except Exception:
                st.error('Audio Data failed!')

            if st.button('Create Account', type='primary'):
                if new_name.strip():
                    with st.spinner('Creating profile..'):
                        encodings = get_face_embeddings(img)
                        if encodings:
                            face_emb = encodings[0].tolist()
                            voice_emb = None
                            if audio_data:
                                voice_emb = get_voice_embedding(audio_data.read())

                            response_data = create_student(
                                new_name.strip(),
                                face_embedding=face_emb,
                                voice_embedding=voice_emb,
                            )
                            if response_data:
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'
                                st.session_state.student_data = response_data[0]
                                st.session_state.new_account = True
                                st.rerun()
                        else:
                            st.error("Couldn't capture your facial features for registration")
                else:
                    st.warning('Please enter your name!')

    footer_dashboard()