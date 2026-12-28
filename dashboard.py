
from pathlib import Path
from html import escape

import streamlit as st

from app.database.db import initialize_database
from app.database import models

initialize_database()
from app.database.seed_certifications import seed_certifications

seed_certifications()
from app.auth_ui import render_auth
from app.pages.catalogue import render_catalogue
from app.pages.link_analyzer_page import render_link_analyzer
from app.pages.my_learning import render_my_learning

from app.pages.advanced_workspace import (
    render_overview,
    render_ai_assistant,
    render_knowledge_search,
    render_certificate_vault,
    render_settings,
)

from app.services.conversation_service import (
    create_conversation,
    get_conversation_history,
    send_message,
)


# ==========================================================
# CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="CertiPilot AI | Learning Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
CSS_PATH = BASE_DIR / "assets" / "style.css"

if CSS_PATH.exists():
    st.html(
        f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>"
    )


# ==========================================================
# AUTHENTICATION
# ==========================================================

if not st.session_state.get("authenticated", False):
    render_auth()
    st.stop()


# ==========================================================
# NAVIGATION
# ==========================================================

PAGES = {
    "Overview": {
        "icon": "⌂",
        "description": "Your personal learning command center.",
        "function": render_overview,
    },
    "Discover Certifications": {
        "icon": "✧",
        "description": "Discover certifications and opportunities.",
        "function": render_catalogue,
    },
    "Certification Analyzer": {
        "icon": "⌕",
        "description": "Analyze certification links and information.",
        "function": render_link_analyzer,
    },
    "My Learning": {
        "icon": "◈",
        "description": "Track your learning journey and progress.",
        "function": render_my_learning,
    },
    "AI Learning Assistant": {
        "icon": "✳",
        "description": "Your personal AI-powered learning workspace.",
        "function": render_ai_assistant,
    },
    "Knowledge Search": {
        "icon": "⌘",
        "description": "Search your learning documents.",
        "function": render_knowledge_search,
    },
    "Certificate Vault": {
        "icon": "◇",
        "description": "Your certificates and achievements.",
        "function": render_certificate_vault,
    },
    "Settings": {
        "icon": "⚙",
        "description": "Manage your account and preferences.",
        "function": render_settings,
    },
}


# ==========================================================
# USER DETAILS
# ==========================================================

user_name = str(
    st.session_state.get("user_name", "Learner")
)

user_initial = escape(
    user_name.strip()[:1].upper() or "L"
)

safe_user_name = escape(user_name)


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.html("""
        <div class="brand-container">
            <div class="brand-logo">C</div>
            <div>
                <div class="brand-name">
                    CertiPilot<span>.</span>
                </div>
                <div class="brand-subtitle">
                    LEARNING INTELLIGENCE
                </div>
            </div>
        </div>

        <div class="sidebar-section-label">
            YOUR WORKSPACE
        </div>
    """)

    selected_page = st.radio(
        "Navigation",
        list(PAGES.keys()),
        format_func=lambda name: (
            f"{PAGES[name]['icon']}   {name}"
        ),
        key="certipilot_navigation",
        label_visibility="collapsed",
    )

    st.html("""
        <div class="sidebar-promo">
            <div class="promo-icon">✦</div>
            <div class="promo-title">
                Your learning space
            </div>
            <div class="promo-description">
                Discover opportunities, learn with AI
                and organize your achievements.
            </div>
        </div>
    """)

    st.html(f"""
        <div class="profile-card">
            <div class="profile-avatar">{user_initial}</div>
            <div class="profile-info">
                <div class="profile-name">{safe_user_name}</div>
                <div class="profile-status">
                    <span class="status-dot"></span>
                    Active learner
                </div>
            </div>
        </div>
    """)

    if st.button(
        "Sign out",
        key="sidebar_signout",
        use_container_width=True,
    ):
        for key in list(st.session_state.keys()):
            del st.session_state[key]

        st.rerun()


# ==========================================================
# TOP HEADER
# ==========================================================

page_info = PAGES[selected_page]

st.html(f"""
    <div class="top-header">
        <div>
            <div class="top-eyebrow">
                CERTIPILOT AI / WORKSPACE
            </div>

            <div class="top-page-title">
                {escape(selected_page)}
            </div>

            <div class="top-page-description">
                {escape(page_info["description"])}
            </div>
        </div>

        <div class="top-header-right">
            <div class="system-status">
                <span class="status-dot"></span>
                SYSTEM ACTIVE
            </div>

            <div class="top-profile">
                {user_initial}
            </div>
        </div>
    </div>
""")


# ==========================================================
# PAGE CONTENT
# ==========================================================

PAGES[selected_page]["function"]()


# ==========================================================
# FLOATING AI CHATBOT
# ==========================================================

def render_floating_chat():

    user_id = st.session_state.get("user_id")

    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
    ):
        return

    if "floating_chat_id" not in st.session_state:
        st.session_state["floating_chat_id"] = (
            create_conversation(user_id)
        )

    with st.popover(
        "✦",
        help="Chat with CertiPilot AI",
    ):

        st.html("""
            <div class="floating-chat-header">
                <div class="floating-chat-avatar">✦</div>

                <div>
                    <div class="floating-chat-name">
                        CertiPilot AI
                    </div>

                    <div class="floating-chat-online">
                        <span></span>
                        Your learning assistant
                    </div>
                </div>
            </div>
        """)

        conversation_id = st.session_state["floating_chat_id"]

        try:
            history = get_conversation_history(
                user_id,
                conversation_id,
            )

        except ValueError:
            conversation_id = create_conversation(user_id)
            st.session_state["floating_chat_id"] = conversation_id
            history = []

        chat_box = st.container(height=300)

        with chat_box:

            if not history:
                st.markdown(
                    """
                    **Hello! Welcome to CertiPilot AI.**

                    I can help you with:

                    - Python, SQL and AI/ML
                    - Certification recommendations
                    - Study plans and revision
                    - Learning and career questions
                    """
                )

            for message in history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        with st.form(
            "certipilot_floating_chat_form",
            clear_on_submit=True,
        ):

            question = st.text_input(
                "Your message",
                placeholder="Ask your learning question...",
                label_visibility="collapsed",
                max_chars=10000,
            )

            submitted = st.form_submit_button(
                "Send message  ➤",
                use_container_width=True,
            )

        if submitted and question.strip():

            try:
                with st.spinner("CertiPilot AI is thinking..."):

                    send_message(
                        user_id=user_id,
                        conversation_id=conversation_id,
                        message=question.strip(),
                    )

                st.rerun()

            except Exception:
                st.error(
                    "The assistant could not respond. "
                    "Please try again."
                )


render_floating_chat()


# ==========================================================
# FOOTER
# ==========================================================

st.html("""
    <div class="app-footer">
        <span>CERTIPILOT AI</span>
        <span>LEARNING INTELLIGENCE PLATFORM</span>
    </div>
""")
