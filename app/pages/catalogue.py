
import streamlit as st

from app.database.db import SessionLocal
from app.services.certification_service import (
    get_all_certifications,
    search_certifications,
)
from app.services.learning_service import add_to_learning_list


def remove_duplicate_certifications(certifications):
    unique = {}

    for cert in certifications:
        key = (
            cert.title.strip().casefold(),
            cert.provider.strip().casefold()
        )

        if key not in unique:
            unique[key] = cert

    return list(unique.values())


def render_catalogue():

    if st.session_state.get("certification_added"):
        st.success("✓ Certification added successfully to My Learning!")
        del st.session_state["certification_added"]

    st.title("Discover Certifications")

    st.caption(
        "Explore certification opportunities and find your next learning goal."
    )

    user_id = st.session_state.get("user_id")

    if not isinstance(user_id, int) or isinstance(user_id, bool):
        st.error("Please log in again to continue.")
        return

    database = SessionLocal()

    try:
        all_certifications = remove_duplicate_certifications(
            get_all_certifications(database)
        )

        if not all_certifications:
            st.info("No certifications are available yet.")
            return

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

        results = remove_duplicate_certifications(
            search_certifications(
                database,
                keyword=keyword,
                provider=provider_filter
            )
        )

        st.divider()
        st.write(f"**{len(results)} certifications found**")

        if not results:
            st.warning("No matching certifications found.")
            return

        for certification in results:

            with st.container(border=True):

                st.subheader(certification.title)
                st.caption(f"Provider: {certification.provider}")

                st.write(
                    certification.description
                    or "Description unavailable."
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.write(
                        f"Duration: "
                        f"{certification.estimated_duration or 'Not specified'}"
                    )

                with col2:
                    st.write(
                        f"Cost: "
                        f"{certification.cost_information or 'Not specified'}"
                    )

                if st.button(
                    "Add to My Learning",
                    key=f"add_cert_{certification.id}",
                    use_container_width=True
                ):
                    try:
                        add_to_learning_list(
                            database,
                            user_id,
                            certification.id
                        )

                        st.success(
                            "✓ Certification added successfully to My Learning!"
                        )

                    except ValueError as error:
                        st.warning(str(error))

                    except Exception:
                        st.error(
                            "Unable to add this certification. "
                            "Please try again."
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
