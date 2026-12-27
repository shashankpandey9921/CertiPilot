
import streamlit as st

from app.database.db import SessionLocal
from app.services.certification_service import (
    get_all_certifications,
    search_certifications,
)


def render_catalogue():

    st.title("🔎 Discover Certifications")

    st.caption(
        "Explore certification opportunities and find your next learning goal."
    )

    database = SessionLocal()

    try:
        all_certifications = get_all_certifications(database)

        if not all_certifications:
            st.info("No certifications are available yet.")
            return

        # Search and filters
        col1, col2 = st.columns([2, 1])

        with col1:
            keyword = st.text_input(
                "Search certifications",
                placeholder="Search Python, Data Science, AWS..."
            )

        providers = sorted({
            certification.provider
            for certification in all_certifications
        })

        with col2:
            selected_provider = st.selectbox(
                "Filter by provider",
                ["All Providers"] + providers
            )

        provider_filter = (
            "" if selected_provider == "All Providers"
            else selected_provider
        )

        results = search_certifications(
            database,
            keyword=keyword,
            provider=provider_filter
        )

        st.divider()

        st.write(f"**{len(results)} certifications found**")

        if not results:
            st.warning("No matching certifications found.")
            return

        # Certification cards
        for certification in results:

            with st.container(border=True):

                st.subheader(certification.title)

                st.caption(f"🏢 {certification.provider}")

                st.write(certification.description or "Description unavailable.")

                col1, col2 = st.columns(2)

                with col1:
                    st.write(
                        f"⏱️ Duration: "
                        f"{certification.estimated_duration or 'Not specified'}"
                    )

                with col2:
                    st.write(
                        f"💰 Cost: "
                        f"{certification.cost_information or 'Not specified'}"
                    )

                with st.expander("View certification details"):

                    st.write("**Eligibility**")
                    st.write(
                        certification.eligibility or "Not specified."
                    )

                    st.write("**Official provider website**")

                    st.link_button(
                        "Visit Official Website",
                        certification.official_url
                    )

    finally:
        database.close()
