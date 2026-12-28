
from pathlib import Path

import streamlit as st

from app.database.db import SessionLocal, BASE_DIR
from app.database.models import KnowledgeDocument

from app.services.conversation_service import (
    create_conversation,
    get_conversation_history,
    send_message,
    delete_conversation,
)

from app.services.certification_guidance_service import (
    get_certification_guidance,
)

from app.services.study_planner_service import (
    generate_study_schedule,
)

from app.services.revision_assistant_service import (
    generate_revision_material,
)

from app.services.ai_assistant_service import (
    generate_practice_quiz,
)

from app.services.progress_analyzer_service import (
    analyze_learning_progress,
)

from app.services.learning_service import (
    get_learning_records,
    get_learning_statistics,
)

from app.services.pdf_service import extract_pdf_content

from app.services.knowledge_base_service import (
    store_knowledge_document,
    delete_knowledge_document,
)

from app.services.rag_service import (
    answer_with_knowledge_base,
)

from app.services.certificate_vault_service import (
    add_certificate,
    get_student_certificates,
    delete_certificate,
    CERTIFICATE_DIR,
)


# =========================================================
# COMMON HELPERS
# =========================================================

def get_user_id():
    user_id = st.session_state.get("user_id")

    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
    ):
        return None

    return user_id


def render_page_header(title, description):
    st.title(title)
    st.caption(description)
    st.divider()


# =========================================================
# OVERVIEW
# =========================================================

def render_overview():

    user_id = get_user_id()

    if not user_id:
        st.error("Please log in again.")
        return

    database = SessionLocal()

    try:
        statistics = get_learning_statistics(database, user_id)
        certificates = get_student_certificates(database, user_id)
        records = get_learning_records(database, user_id)

        name = st.session_state.get("user_name", "Learner")

        st.html(f"""
        <div class="hero-panel">
            <div class="hero-copy">
                <div class="hero-kicker">
                    YOUR PERSONAL LEARNING INTELLIGENCE
                </div>

                <div class="hero-heading">
                    Welcome back, {name}.
                </div>

                <div class="hero-description">
                    Discover certifications, build skills,
                    learn with AI and organize your achievements
                    in one workspace.
                </div>
            </div>

            <div class="hero-art">
                <div class="orbit"></div>
                <div class="orbit-inner"></div>
                <div class="hero-icon">✦</div>
            </div>
        </div>
        """)

        st.write("")

        st.subheader("Your learning overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Certifications", statistics["total"])
        c2.metric("In Progress", statistics["in_progress"])
        c3.metric("Completed", statistics["completed"])
        c4.metric("Certificates", len(certificates))

        st.write("")

        left, right = st.columns([1.4, 1])

        with left:
            with st.container(border=True):
                st.subheader("Learning progress")

                progress = statistics["average_progress"]

                st.progress(
                    min(1.0, max(0.0, progress / 100))
                )

                st.metric(
                    "Average progress",
                    f"{progress:.1f}%"
                )

                st.caption(
                    "Calculated from your saved learning records."
                )

        with right:
            with st.container(border=True):
                st.subheader("Your workspace")

                st.write("Explore the tools available in CertiPilot.")

                st.markdown("""
                - Certification discovery
                - AI learning assistance
                - Personal knowledge search
                - Secure certificate vault
                """)

        st.write("")
        st.subheader("Recent learning activity")

        if not records:
            st.info(
                "Your learning journey starts here. "
                "Add a certification from Discover Certifications."
            )
        else:
            for record in records[:5]:
                with st.container(border=True):
                    st.markdown(
                        f"**{record.certification.title}**"
                    )
                    st.caption(
                        f"{record.certification.provider} · "
                        f"{record.status}"
                    )
                    st.progress(
                        min(
                            1.0,
                            max(
                                0.0,
                                float(record.progress_percentage or 0) / 100
                            )
                        )
                    )

    except Exception:
        st.error("Unable to load your overview.")

    finally:
        database.close()


# =========================================================
# AI LEARNING ASSISTANT
# =========================================================

def render_ai_assistant():

    user_id = get_user_id()

    if not user_id:
        st.error("Please log in again.")
        return

    render_page_header(
        "AI Learning Assistant",
        "Your AI-powered space for learning guidance, "
        "study planning and revision."
    )

    chat_tab, guidance_tab, planner_tab, revision_tab, quiz_tab, insights_tab = (
        st.tabs([
            "AI Chat",
            "Career Guidance",
            "Study Planner",
            "Revision Studio",
            "Practice Quiz",
            "Progress Insights",
        ])
    )

    # -----------------------------------------------------
    # CHAT
    # -----------------------------------------------------

    with chat_tab:

        st.subheader("Ask your learning assistant")

        if "certipilot_conversation_id" not in st.session_state:
            st.session_state["certipilot_conversation_id"] = (
                create_conversation(user_id)
            )

        conversation_id = st.session_state[
            "certipilot_conversation_id"
        ]

        col1, col2 = st.columns([3, 1])

        with col2:
            if st.button(
                "New conversation",
                use_container_width=True
            ):
                try:
                    delete_conversation(user_id, conversation_id)
                except ValueError:
                    pass

                st.session_state["certipilot_conversation_id"] = (
                    create_conversation(user_id)
                )

                st.rerun()

        try:
            history = get_conversation_history(
                user_id,
                conversation_id
            )

            for message in history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        except ValueError:
            st.session_state.pop(
                "certipilot_conversation_id",
                None
            )
            st.warning(
                "Your previous conversation is unavailable. "
                "Start a new conversation."
            )
            return

        question = st.chat_input(
            "Ask about Python, ML, certifications or learning..."
        )

        if question:

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Preparing your answer..."):

                    try:
                        answer = send_message(
                            user_id,
                            conversation_id,
                            question
                        )

                        st.markdown(answer)

                    except Exception:
                        st.error(
                            "The AI assistant could not respond. "
                            "Check that Ollama is running locally."
                        )

        st.caption(
            "Conversation history is temporary and resets when "
            "the application restarts."
        )

    # -----------------------------------------------------
    # CAREER GUIDANCE
    # -----------------------------------------------------

    with guidance_tab:

        st.subheader("Certification and career guidance")

        with st.form("career_guidance_form"):

            career_goal = st.text_input(
                "Your career goal",
                placeholder="Example: Data Scientist"
            )

            skill_level = st.selectbox(
                "Current skill level",
                ["Beginner", "Intermediate", "Advanced"]
            )

            interests = st.text_area(
                "Your interests and skills",
                placeholder="Python, SQL, Machine Learning..."
            )

            submitted = st.form_submit_button(
                "Generate guidance",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not career_goal.strip():
                st.warning("Enter your career goal.")
            else:
                with st.spinner("Preparing your learning guidance..."):

                    try:
                        result = get_certification_guidance(
                            career_goal=career_goal,
                            skill_level=skill_level,
                            interests=interests
                        )

                        st.markdown("### Your guidance")
                        st.markdown(result)

                    except Exception:
                        st.error(
                            "Unable to generate guidance. "
                            "Check your local AI service."
                        )

    # -----------------------------------------------------
    # STUDY PLANNER
    # -----------------------------------------------------

    with planner_tab:

        st.subheader("Build your study schedule")

        with st.form("study_planner_form"):

            subject = st.text_input(
                "What do you want to learn?",
                placeholder="Machine Learning"
            )

            duration = st.slider(
                "Study duration in days",
                min_value=1,
                max_value=90,
                value=14
            )

            hours = st.slider(
                "Daily study hours",
                min_value=0.5,
                max_value=8.0,
                value=2.0,
                step=0.5
            )

            level = st.selectbox(
                "Skill level",
                ["Beginner", "Intermediate", "Advanced"],
                key="planner_level"
            )

            goal = st.text_area(
                "Learning goal",
                placeholder="What would you like to achieve?"
            )

            submitted = st.form_submit_button(
                "Create study plan",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not subject.strip():
                st.warning("Enter a subject.")
            else:

                with st.spinner("Creating your study plan..."):

                    try:
                        plan = generate_study_schedule(
                            subject=subject,
                            duration_days=duration,
                            daily_study_hours=hours,
                            skill_level=level,
                            learning_goal=goal
                        )

                        st.success("Your study plan is ready.")
                        st.json(plan)

                    except Exception:
                        st.error("Unable to generate your study plan.")

    # -----------------------------------------------------
    # REVISION STUDIO
    # -----------------------------------------------------

    with revision_tab:

        st.subheader("Generate revision material")

        with st.form("revision_form"):

            topic = st.text_input(
                "Topic",
                placeholder="Python Functions"
            )

            revision_level = st.selectbox(
                "Difficulty",
                ["Beginner", "Intermediate", "Advanced"],
                key="revision_level"
            )

            examples = st.checkbox(
                "Include examples",
                value=True
            )

            questions = st.checkbox(
                "Include practice questions",
                value=True
            )

            submitted = st.form_submit_button(
                "Generate revision notes",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not topic.strip():
                st.warning("Enter a topic.")
            else:

                with st.spinner("Preparing revision material..."):

                    try:
                        material = generate_revision_material(
                            topic=topic,
                            skill_level=revision_level,
                            include_examples=examples,
                            include_practice_questions=questions
                        )

                        st.markdown("### Revision material")
                        st.json(material)

                    except Exception:
                        st.error(
                            "Unable to generate revision material."
                        )

    # -----------------------------------------------------
    # PRACTICE QUIZ
    # -----------------------------------------------------

    with quiz_tab:

        st.subheader("Practice question generator")

        with st.form("practice_quiz_form"):

            quiz_topic = st.text_input(
                "Quiz topic",
                placeholder="SQL Joins"
            )

            number = st.slider(
                "Number of questions",
                min_value=1,
                max_value=10,
                value=5
            )

            submitted = st.form_submit_button(
                "Generate practice quiz",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not quiz_topic.strip():
                st.warning("Enter a topic.")
            else:

                with st.spinner("Generating practice questions..."):

                    try:
                        quiz = generate_practice_quiz(
                            topic=quiz_topic,
                            number_of_questions=number
                        )

                        st.markdown("### Your practice quiz")
                        st.markdown(quiz)

                    except Exception:
                        st.error("Unable to generate the quiz.")

        st.caption(
            "These are AI-generated practice questions, "
            "not official certification exam questions."
        )

    # -----------------------------------------------------
    # PROGRESS INSIGHTS
    # -----------------------------------------------------

    with insights_tab:

        st.subheader("AI learning progress analysis")

        database = SessionLocal()

        try:
            records = get_learning_records(database, user_id)

            if not records:
                st.info(
                    "Add certifications to My Learning "
                    "before generating progress insights."
                )
            else:

                if st.button(
                    "Analyze my learning progress",
                    type="primary"
                ):

                    learning_data = [
                        {
                            "title": record.certification.title,
                            "status": record.status,
                            "progress_percentage": float(
                                record.progress_percentage or 0
                            )
                        }
                        for record in records
                    ]

                    with st.spinner("Analyzing your progress..."):

                        try:
                            analysis = analyze_learning_progress(
                                learning_records=learning_data
                            )

                            st.markdown("### Learning insights")
                            st.json(analysis)

                        except Exception:
                            st.error(
                                "Unable to analyze your progress."
                            )

        finally:
            database.close()


# =========================================================
# KNOWLEDGE SEARCH
# =========================================================

def render_knowledge_search():

    user_id = get_user_id()

    if not user_id:
        st.error("Please log in again.")
        return

    render_page_header(
        "Knowledge Intelligence",
        "Upload your learning documents and search their "
        "content using semantic AI retrieval."
    )

    upload_tab, search_tab, library_tab = st.tabs([
        "Upload Documents",
        "Ask Your Knowledge Base",
        "My Documents",
    ])

    # -----------------------------------------------------
    # UPLOAD
    # -----------------------------------------------------

    with upload_tab:

        st.subheader("Add a PDF to your knowledge base")

        uploaded_file = st.file_uploader(
            "Upload a text-based PDF",
            type=["pdf"],
            key="knowledge_pdf"
        )

        if uploaded_file:

            if st.button(
                "Extract and store document",
                type="primary",
                use_container_width=True
            ):

                database = SessionLocal()

                try:
                    with st.spinner("Reading your PDF..."):

                        pdf_data = extract_pdf_content(
                            uploaded_file.getvalue()
                        )

                        st.write(
                            f"Pages: {pdf_data['page_count']}"
                        )

                        st.write(
                            f"Links detected: {pdf_data['url_count']}"
                        )

                        success, result = store_knowledge_document(
                            database=database,
                            title=Path(uploaded_file.name).stem,
                            content=pdf_data["text"],
                            source_type="pdf",
                            user_id=user_id
                        )

                        if success:
                            st.success(
                                "Document successfully added to "
                                "your private knowledge base."
                            )

                            st.json(result)

                        else:
                            st.error(str(result))

                except ValueError as error:
                    st.error(str(error))

                except Exception:
                    st.error(
                        "Unable to process the PDF. "
                        "Check your local embedding service."
                    )

                finally:
                    database.close()

        st.info(
            "Scanned PDFs without selectable text are not supported "
            "because OCR is not enabled."
        )

    # -----------------------------------------------------
    # SEMANTIC SEARCH
    # -----------------------------------------------------

    with search_tab:

        st.subheader("Ask questions about your documents")

        question = st.text_area(
            "Your question",
            placeholder="What are the main concepts in my uploaded notes?"
        )

        top_k = st.slider(
            "Number of retrieved knowledge sections",
            min_value=1,
            max_value=10,
            value=5
        )

        if st.button(
            "Search knowledge base",
            type="primary",
            use_container_width=True
        ):

            if not question.strip():
                st.warning("Enter a question.")
            else:

                database = SessionLocal()

                try:

                    with st.spinner("Searching your knowledge base..."):

                        success, result = answer_with_knowledge_base(
                            database=database,
                            user_id=user_id,
                            question=question,
                            top_k=top_k
                        )

                        if success:

                            st.markdown("### AI answer")
                            st.markdown(result["answer"])

                            st.divider()
                            st.markdown("### Retrieved sources")

                            st.json(result.get("sources", []))

                        else:
                            st.error(str(result))

                except Exception:
                    st.error(
                        "Knowledge search failed. "
                        "Check that Ollama and the embedding model "
                        "are available."
                    )

                finally:
                    database.close()

    # -----------------------------------------------------
    # DOCUMENT LIBRARY
    # -----------------------------------------------------

    with library_tab:

        st.subheader("Your private knowledge documents")

        database = SessionLocal()

        try:

            documents = (
                database.query(KnowledgeDocument)
                .filter(KnowledgeDocument.user_id == user_id)
                .order_by(KnowledgeDocument.created_at.desc())
                .all()
            )

            if not documents:
                st.info("You haven't uploaded any documents yet.")

            for document in documents:

                with st.container(border=True):

                    st.markdown(f"**{document.title}**")

                    st.caption(
                        f"Source: {document.source_type} · "
                        f"Verification: "
                        f"{document.verification_status}"
                    )

                    confirm = st.checkbox(
                        "Confirm document deletion",
                        key=f"delete_doc_confirm_{document.id}"
                    )

                    if st.button(
                        "Delete document",
                        key=f"delete_doc_{document.id}",
                        disabled=not confirm
                    ):

                        success, message = delete_knowledge_document(
                            database,
                            document.id,
                            user_id
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

        finally:
            database.close()


# =========================================================
# CERTIFICATE VAULT
# =========================================================

def render_certificate_vault():

    user_id = get_user_id()

    if not user_id:
        st.error("Please log in again.")
        return

    render_page_header(
        "Certificate Vault",
        "A private space to organize and access your "
        "earned certification documents."
    )

    upload_tab, vault_tab = st.tabs([
        "Upload Certificate",
        "My Certificates",
    ])

    # -----------------------------------------------------
    # UPLOAD CERTIFICATE
    # -----------------------------------------------------

    with upload_tab:

        database = SessionLocal()

        try:

            records = get_learning_records(database, user_id)

            if not records:
                st.info(
                    "Add a certification to My Learning before "
                    "uploading its certificate."
                )

            else:

                record_options = {
                    (
                        f"{record.certification.title} "
                        f"({record.status})"
                    ): record.id
                    for record in records
                }

                with st.form("certificate_upload_form"):

                    selected_record = st.selectbox(
                        "Related certification",
                        list(record_options.keys())
                    )

                    title = st.text_input(
                        "Certificate title"
                    )

                    issuer = st.text_input(
                        "Issuing organization"
                    )

                    credential_id = st.text_input(
                        "Credential ID (optional)"
                    )

                    verification_url = st.text_input(
                        "Verification URL (optional)",
                        placeholder="https://..."
                    )

                    uploaded_file = st.file_uploader(
                        "Certificate PDF",
                        type=["pdf"]
                    )

                    submitted = st.form_submit_button(
                        "Save certificate",
                        type="primary",
                        use_container_width=True
                    )

                if submitted:

                    if not all([
                        title.strip(),
                        issuer.strip(),
                        uploaded_file
                    ]):
                        st.warning(
                            "Complete the required fields and upload "
                            "your PDF certificate."
                        )

                    else:

                        try:

                            certificate = add_certificate(
                                database=database,
                                user_id=user_id,
                                user_certification_id=(
                                    record_options[selected_record]
                                ),
                                title=title,
                                issuer=issuer,
                                file_bytes=uploaded_file.getvalue(),
                                credential_id=credential_id or None,
                                verification_url=verification_url or None,
                            )

                            st.success(
                                f"Certificate saved: {certificate.title}"
                            )

                        except ValueError as error:
                            st.error(str(error))

                        except Exception:
                            st.error(
                                "Unable to save the certificate."
                            )

        finally:
            database.close()

    # -----------------------------------------------------
    # VIEW CERTIFICATES
    # -----------------------------------------------------

    with vault_tab:

        database = SessionLocal()

        try:

            certificates = get_student_certificates(
                database,
                user_id
            )

            if not certificates:
                st.info("Your certificate vault is currently empty.")

            for certificate in certificates:

                with st.container(border=True):

                    st.subheader(certificate.title)

                    st.caption(
                        f"Issuer: {certificate.issuer}"
                    )

                    if certificate.credential_id:
                        st.write(
                            f"Credential ID: {certificate.credential_id}"
                        )

                    if certificate.verification_url:
                        st.link_button(
                            "Open verification page",
                            certificate.verification_url
                        )

                    stored_path = (
                        BASE_DIR / certificate.file_path
                    ).resolve()

                    allowed_directory = CERTIFICATE_DIR.resolve()

                    if (
                        stored_path.parent == allowed_directory
                        and stored_path.is_file()
                        and stored_path.suffix.lower() == ".pdf"
                    ):

                        with stored_path.open("rb") as file:
                            file_bytes = file.read()

                        st.download_button(
                            "Download certificate PDF",
                            data=file_bytes,
                            file_name=f"certificate_{certificate.id}.pdf",
                            mime="application/pdf",
                            key=f"download_cert_{certificate.id}",
                        )

                    else:
                        st.warning(
                            "Certificate file is unavailable."
                        )

                    confirm = st.checkbox(
                        "Confirm certificate deletion",
                        key=f"delete_cert_confirm_{certificate.id}"
                    )

                    if st.button(
                        "Delete certificate",
                        key=f"delete_cert_{certificate.id}",
                        disabled=not confirm
                    ):

                        try:
                            success = delete_certificate(
                                database,
                                user_id,
                                certificate.id
                            )

                            if success:
                                st.success("Certificate deleted.")
                                st.rerun()

                        except Exception:
                            st.error(
                                "Unable to delete the certificate."
                            )

        finally:
            database.close()


# =========================================================
# SETTINGS
# =========================================================

def render_settings():

    user_id = get_user_id()

    if not user_id:
        st.error("Please log in again.")
        return

    render_page_header(
        "Settings",
        "Account information and application configuration."
    )

    with st.container(border=True):

        st.subheader("Your account")

        st.write(
            f"**Name:** "
            f"{st.session_state.get('user_name', 'Learner')}"
        )

        st.write(f"**Account ID:** {user_id}")

        st.caption(
            "Your learning records and certificates are "
            "scoped to your authenticated account."
        )

    with st.container(border=True):

        st.subheader("AI configuration")

        st.write("AI provider: Local Ollama")
        st.write("Language model: Qwen 2.5 3B")
        st.write("Embedding model: all-minilm")

        st.caption(
            "The local AI services must be running on your computer "
            "for AI-powered features to work."
        )

    with st.container(border=True):

        st.subheader("Application information")

        st.write("CertiPilot AI")
        st.write("Certification and Learning Intelligence Platform")
        st.write("Application version: Development")

        st.caption(
            "Certification information extracted from external "
            "sources is not automatically independently verified."
        )
