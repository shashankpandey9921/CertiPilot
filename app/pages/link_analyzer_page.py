
import streamlit as st

from app.database.db import SessionLocal
from app.services.link_analyzer import analyze_certification_url
from app.services.certification_service import add_certification


def save_certification(
    title,
    provider,
    official_url,
    description,
    eligibility,
    duration,
    cost,
):
    database = SessionLocal()

    try:
        success, message = add_certification(
            database=database,
            title=title.strip(),
            provider=provider.strip(),
            official_url=official_url.strip(),
            description=description.strip(),
            eligibility=eligibility.strip(),
            estimated_duration=duration.strip(),
            cost_information=cost.strip(),
        )

        return success, message

    finally:
        database.close()


def render_link_analyzer():

    st.title("Certification Link Analyzer")
    st.caption(
        "Discover certification details from a webpage, "
        "review the information, and save it to your catalogue."
    )

    st.divider()

    st.subheader("1. Enter certification URL")

    url = st.text_input(
        "Certification or course webpage",
        placeholder="https://example.com/certification"
    )

    if st.button("Analyze Link", type="primary", use_container_width=True):

        if not url.strip():
            st.error("Please enter a certification URL.")

        else:
            with st.spinner("Reading and analyzing webpage..."):

                try:
                    result = analyze_certification_url(url.strip())

                    st.session_state["certipilot_analysis"] = result
                    st.session_state["certipilot_analysis_source"] = url.strip()

                    st.success("Webpage analyzed successfully!")

                except ValueError as error:
                    st.error(str(error))
                    st.session_state.pop("certipilot_analysis", None)

                except Exception:
                    st.error(
                        "Something went wrong while analyzing this webpage. "
                        "You can enter the details manually."
                    )
                    st.session_state.pop("certipilot_analysis", None)

    result = st.session_state.get("certipilot_analysis")

    if result:

        st.divider()
        st.subheader("2. Review and edit certification details")

        st.info(
            "These details were extracted automatically. "
            "Please review them before saving."
        )

        with st.form("certification_review_form"):

            title = st.text_input(
                "Certification title",
                value=result.get("title", "")
            )

            provider = st.text_input(
                "Provider / Issuing organization",
                value=result.get("provider", "")
            )

            description = st.text_area(
                "Description",
                value=result.get("description", ""),
                height=120
            )

            eligibility = st.text_area(
                "Eligibility / Prerequisites",
                value=result.get("eligibility", ""),
                height=80
            )

            duration = st.text_input(
                "Estimated duration",
                value=result.get("estimated_duration", "")
            )

            cost = st.text_input(
                "Cost information",
                value=result.get("cost_information", "")
            )

            official_url = st.text_input(
                "Official certification URL",
                value=result.get("official_url", "")
            )

            save_clicked = st.form_submit_button(
                "Save Certification",
                type="primary",
                use_container_width=True
            )

        if save_clicked:

            if not title.strip():
                st.error("Certification title is required.")

            elif not provider.strip():
                st.error("Provider name is required.")

            elif not official_url.strip():
                st.error("Official URL is required.")

            else:
                try:
                    success, message = save_certification(
                        title,
                        provider,
                        official_url,
                        description,
                        eligibility,
                        duration,
                        cost,
                    )

                    if success:
                        st.success(message)
                        st.session_state.pop("certipilot_analysis", None)
                        st.rerun()
                    else:
                        st.warning(message)

                except Exception:
                    st.error(
                        "Unable to save certification. "
                        "Please check the information and try again."
                    )

        with st.expander("View extracted webpage text"):
            st.text(
                result.get("extracted_text", "No webpage text available.")
            )

    else:

        st.divider()
        st.subheader("Manual entry")

        st.caption(
            "If a webpage cannot be analyzed, you can still add "
            "certification details manually."
        )

        with st.form("manual_certification_form"):

            manual_title = st.text_input("Certification title")
            manual_provider = st.text_input("Provider")
            manual_description = st.text_area("Description")
            manual_eligibility = st.text_area("Eligibility")
            manual_duration = st.text_input("Estimated duration")
            manual_cost = st.text_input("Cost information")
            manual_url = st.text_input("Official URL")

            manual_save = st.form_submit_button(
                "Save Manually",
                type="primary",
                use_container_width=True
            )

        if manual_save:

            if not all([
                manual_title.strip(),
                manual_provider.strip(),
                manual_url.strip()
            ]):
                st.error(
                    "Title, provider and official URL are required."
                )

            else:
                try:
                    success, message = save_certification(
                        manual_title,
                        manual_provider,
                        manual_url,
                        manual_description,
                        manual_eligibility,
                        manual_duration,
                        manual_cost,
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.warning(message)

                except Exception:
                    st.error("Unable to save certification.")
