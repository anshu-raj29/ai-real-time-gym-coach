import streamlit as st
from services.persistence.exercise_repository import get_or_create_user


def render_login_wall():
    if st.session_state.get("user_id") is not None:
        return True
    
    with st.container(key="login-page"):
        st.title("🏋️‍♂️ AI Real-time GYM Trainer")
        st.markdown("### Welcome! Please enter a username to start.")

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Name (unique)", placeholder="unique name e.g. princekhunt")
            submit_button = st.form_submit_button("Start Session", width="stretch")

        if submit_button and not username:
            st.error("Name cannot be empty.")

        st.markdown(
            """
            <div style="
                text-align: center;
                margin: 32px 0 8px;
                font-size: 0.95rem;
                font-weight: 600;
                color: #d7d7d7;
            ">
                Made With&nbsp;&nbsp;<span style="color: #ff2d55; font-weight: 800;">&hearts;</span>&nbsp;&nbsp;by Anshu Raj
            </div>
            """,
            unsafe_allow_html=True,
        )

    if submit_button and username:
        user = get_or_create_user(username)
    
        st.session_state["user_id"] = user["id"]
        st.session_state["username"] = user["username"]

        st.rerun()

    return False
