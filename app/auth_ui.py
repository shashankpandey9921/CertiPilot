
import streamlit as st

from app.database.db import SessionLocal
from app.services.auth_service import register_user, login_user


def render_auth():
    st.title("Welcome to CertiPilot AI")
    st.caption("Your personal certification intelligence platform")

    login_tab, register_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address")
            password = st.text_input("Password", type="password")

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:
                database = SessionLocal()

                try:
                    user = login_user(database, email, password)

                    if user:
                        st.session_state["user_id"] = user.id
                        st.session_state["user_name"] = user.full_name
                        st.session_state["authenticated"] = True
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

                finally:
                    database.close()

    with register_tab:
        with st.form("register_form"):
            full_name = st.text_input("Full name")
            new_email = st.text_input("Email address")
            new_password = st.text_input(
                "Create password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if submitted:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    database = SessionLocal()

                    try:
                        success, message = register_user(
                            database,
                            full_name,
                            new_email,
                            new_password
                        )

                        if success:
                            st.success(
                                "Account created! Please log in."
                            )
                        else:
                            st.error(message)

                    finally:
                        database.close()
