
import streamlit as st

from app.auth_ui import render_auth
from app.pages.catalogue import render_catalogue
from app.pages.link_analyzer_page import render_link_analyzer
from app.database.db import SessionLocal
from app.services.certification_service import get_all_certifications
# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CertiPilot AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 10% 5%, #172c54 0%, transparent 35%),
        radial-gradient(circle at 90% 90%, #24194b 0%, transparent 35%),
        #080f1e;
    color: #e8eefc;
}

header[data-testid="stHeader"] {
    background: transparent;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101c34, #0b1325);
    border-right: 1px solid #263956;
}

section[data-testid="stSidebar"] * {
    color: #e8eefc;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 5px;
}

.subtitle {
    color: #a9b9d4;
    font-size: 15px;
    margin-bottom: 28px;
}

.hero {
    background: linear-gradient(120deg, #142c55, #30205c);
    border: 1px solid #395b91;
    border-radius: 18px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero h2 {
    color: white;
    font-size: 27px;
    margin-bottom: 10px;
}

.hero p {
    color: #d0dcf2;
    font-size: 15px;
}

.stat-card {
    background: linear-gradient(145deg, #172844, #101a2d);
    border: 1px solid #2b4164;
    border-radius: 15px;
    padding: 22px;
    min-height: 125px;
}

.stat-label {
    color: #aabbd5;
    font-size: 13px;
}

.stat-value {
    color: #ffffff;
    font-size: 29px;
    font-weight: 800;
    margin-top: 12px;
}

.section-heading {
    font-size: 22px;
    font-weight: 700;
    color: white;
    margin-top: 28px;
    margin-bottom: 15px;
}

.feature-card {
    background: #111e33;
    border: 1px solid #2b4164;
    border-radius: 15px;
    padding: 20px;
    min-height: 150px;
}

.feature-card h4 {
    color: #ffffff;
    font-size: 17px;
}

.feature-card p {
    color: #aabbd5;
    font-size: 13px;
}

.brand {
    font-size: 23px;
    font-weight: 800;
    color: #ffffff;
    padding: 10px 0 20px 0;
}

.brand span {
    color: #69a5ff;
}

.stButton > button {
    border-radius: 9px;
    border: 1px solid #416da8;
    background: linear-gradient(90deg, #2865b9, #6346bd);
    color: white;
    font-weight: 600;
    padding: 9px 15px;
}

.stButton > button:hover {
    border-color: #83b5ff;
    color: white;
    background: linear-gradient(90deg, #3478d5, #7558d6);
}

div[data-testid="stMetric"] {
    background: #14233b;
    border: 1px solid #2b4164;
    padding: 15px;
    border-radius: 12px;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

if not st.session_state.get("authenticated", False):
    render_auth()
    st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand">🎓 CertiPilot <span>AI</span></div>',
        unsafe_allow_html=True
    )

    st.caption("YOUR CERTIFICATION COMPANION")

    st.divider()

    st.write(
        f"Welcome, **{st.session_state.get('user_name', 'Student')}**"
    )

    st.divider()

    selected_page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Discover Certifications",
            "Analyze Certification Link",
            "Upload PDF",
            "My Learning",
            "AI Assistant",
            "Certificate Vault",
            "Settings"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.caption("ACCOUNT")

    if st.button("🚪 Logout", use_container_width=True):

        for key in ["authenticated", "user_id", "user_name"]:
            st.session_state.pop(key, None)

        st.rerun()

    st.caption("CertiPilot AI | Development Version")


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">CertiPilot AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your intelligent certification and learning workspace.</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# DASHBOARD HOME
# --------------------------------------------------

if selected_page == "Dashboard":

    student_name = st.session_state.get("user_name", "Student")

    st.markdown(f"""
    <div class="hero">
        <h2>Welcome back, {student_name}! 👋</h2>
        <p>
            Discover valuable certifications, organize your learning,
            and track your professional development in one place.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
    database = SessionLocal()

    try:
        total_certifications = len(
            get_all_certifications(database)
        )
    finally:
        database.close()

    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Certifications in Catalogue</div>
        <div class="stat-value">{total_certifications}</div>
    </div>
    """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-label">In Progress</div>
            <div class="stat-value">0</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-label">Completed</div>
            <div class="stat-value">0</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="stat-card">
            <div class="stat-label">Certificates Stored</div>
            <div class="stat-value">0</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Explore Your Workspace</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <h4>🔎 Discover Certifications</h4>
            <p>
                Explore certification opportunities in Data Science,
                AI, Machine Learning and other technology domains.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="feature-card">
            <h4>📚 My Learning</h4>
            <p>
                Organize your learning journey and monitor
                your certification progress.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
            <h4>📄 PDF Intelligence</h4>
            <p>
                Upload certification documents and extract
                relevant information and links.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="feature-card">
            <h4>🤖 AI Learning Assistant</h4>
            <p>
                Get explanations, study guidance and
                practice questions for your learning.
            </p>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# DISCOVER CERTIFICATIONS
# --------------------------------------------------

elif selected_page == "Discover Certifications":

    render_catalogue()


# --------------------------------------------------
# ANALYZE CERTIFICATION LINK
# --------------------------------------------------

elif selected_page == "Analyze Certification Link":

    render_link_analyzer()


# --------------------------------------------------
# PDF UPLOAD
# --------------------------------------------------

elif selected_page == "Upload PDF":

    st.subheader("📄 Certification PDF Intelligence")

    st.write(
        "Upload a PDF containing certification information. "
        "CertiPilot AI will later extract and organize relevant links."
    )

    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    if uploaded_file:
        st.success(f"Selected file: {uploaded_file.name}")

        st.info(
            "PDF processing and certification-link extraction "
            "will be connected in the next development stage."
        )


# --------------------------------------------------
# MY LEARNING
# --------------------------------------------------

elif selected_page == "My Learning":

    st.subheader("📚 My Learning")

    st.write(
        "Manage your certification progress and learning activities."
    )

    st.info(
        "Your enrolled certifications and progress tracking "
        "will appear here once connected to the database."
    )


# --------------------------------------------------
# AI ASSISTANT
# --------------------------------------------------

elif selected_page == "AI Assistant":

    st.subheader("🤖 CertiPilot AI Assistant")

    st.write(
        "Your learning assistant for certification-related questions."
    )

    question = st.text_area(
        "Ask your question",
        placeholder="Example: Explain the difference between supervised and unsupervised learning..."
    )

    if st.button("Submit Question"):

        if question.strip():
            st.info(
                "The AI response engine will be connected in a later stage. "
                "Your question has not been sent to an external AI service."
            )
        else:
            st.warning("Please enter a question first.")


# --------------------------------------------------
# CERTIFICATE VAULT
# --------------------------------------------------

elif selected_page == "Certificate Vault":

    st.subheader("🏆 Certificate Vault")

    st.write(
        "A private space for storing your earned certificates "
        "and their issuer verification links."
    )

    st.info(
        "Certificate upload, private storage and ownership checks "
        "will be implemented in the next stage."
    )


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

elif selected_page == "Settings":

    st.subheader("⚙️ Account Settings")

    st.write("Your account information")

    st.text_input(
        "Full name",
        value=st.session_state.get("user_name", ""),
        disabled=True
    )

    st.caption(
        "Account editing and security settings will be added later."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CertiPilot AI | Your learning journey, intelligently organized."
)
