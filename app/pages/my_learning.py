
import streamlit as st

from app.database.db import SessionLocal

from app.services.learning_service import (
    get_learning_records,
    get_learning_statistics,
    get_learning_milestones,
    update_learning_milestone,
    remove_from_learning_list,
)


# ==========================================================
# PAGE STYLING
# ==========================================================

def load_learning_styles():
    st.html("""
    <style>
        .learning-hero {
            background:
                radial-gradient(
                    circle at 90% 30%,
                    rgba(229,173,104,.22),
                    transparent 35%
                ),
                linear-gradient(120deg,#302318,#171512);
            border: 1px solid rgba(229,173,104,.25);
            border-radius: 18px;
            padding: 30px;
            margin-bottom: 25px;
        }

        .learning-kicker {
            color: #e5ad68;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 2px;
        }

        .learning-heading {
            color: #fff8ed;
            font-size: 34px;
            font-weight: 800;
            font-family: Manrope,sans-serif;
            margin-top: 12px;
        }

        .learning-subtitle {
            color: #b9ad9d;
            font-size: 13px;
            margin-top: 10px;
        }

        .learning-tag {
            color: #e5ad68;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 1px;
        }

        .milestone-heading {
            color: #e5ad68;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.5px;
            margin-bottom: 12px;
        }

        .learning-small {
            color: #a99b8b;
            font-size: 12px;
        }
    </style>
    """)


# ==========================================================
# HELPERS
# ==========================================================

def get_status_icon(status):
    return {
        "Pending": "⚪",
        "In Progress": "🟡",
        "Completed": "🟢",
    }.get(status, "⚪")


def render_milestone_checklist(database, user_id, record):
    """
    Render the milestone checklist for one learning record.
    Progress is calculated by the learning service.
    """

    milestones = get_learning_milestones(
        database,
        user_id,
        record.id
    )

    if not milestones:
        st.warning("No milestones are available for this certification.")
        return

    completed_count = sum(
        1 for milestone in milestones
        if milestone.is_completed
    )

    total_count = len(milestones)

    st.markdown(
        '<div class="milestone-heading">YOUR LEARNING MILESTONES</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"{completed_count} of {total_count} milestones completed"
    )

    for milestone in milestones:

        checkbox_value = st.checkbox(
            milestone.title,
            value=milestone.is_completed,
            key=f"milestone_{record.id}_{milestone.id}",
        )

        if checkbox_value != milestone.is_completed:

            success, message = update_learning_milestone(
                database,
                user_id,
                record.id,
                milestone.id,
                checkbox_value,
            )

            if success:
                st.toast(message, icon="✅")
                st.rerun()
            else:
                st.warning(message)
                st.rerun()

        if milestone.description:
            st.caption(milestone.description)

    st.divider()

    st.caption(
        "Progress is calculated automatically from your completed "
        "milestones. Mark a milestone complete only after doing the work."
    )


# ==========================================================
# MAIN PAGE
# ==========================================================

def render_my_learning():

    load_learning_styles()

    user_id = st.session_state.get("user_id")

    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
    ):
        st.error("Your session is invalid. Please log in again.")
        return

    # ------------------------------------------------------
    # HERO
    # ------------------------------------------------------

    st.html("""
    <div class="learning-hero">

        <div class="learning-kicker">
            PERSONAL LEARNING MANAGEMENT
        </div>

        <div class="learning-heading">
            My Learning.
        </div>

        <div class="learning-subtitle">
            Every certification has a journey.
            Track yours, one milestone at a time.
        </div>

        <div class="learning-tag" style="margin-top:20px;">
            PLAN · LEARN · PROGRESS · ACHIEVE
        </div>

    </div>
    """)

    # ------------------------------------------------------
    # DATABASE
    # ------------------------------------------------------

    database = SessionLocal()

    try:

        statistics = get_learning_statistics(database, user_id)
        records = get_learning_records(database, user_id)

        # --------------------------------------------------
        # STATISTICS
        # --------------------------------------------------

        st.markdown("### Learning overview")
        st.caption("Your actual certification activity.")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.metric(
                "Total",
                statistics["total"]
            )

        with c2:
            st.metric(
                "In Progress",
                statistics["in_progress"]
            )

        with c3:
            st.metric(
                "Completed",
                statistics["completed"]
            )

        with c4:
            st.metric(
                "Average Progress",
                f'{statistics["average_progress"]:.1f}%'
            )

        st.write("")

        # --------------------------------------------------
        # OVERALL PROGRESS
        # --------------------------------------------------

        with st.container(border=True):

            st.markdown("**Overall learning progress**")

            average_progress = statistics["average_progress"]

            st.progress(
                min(1.0, max(0.0, average_progress / 100))
            )

            st.caption(
                f'{statistics["completed"]} of '
                f'{statistics["total"]} certifications completed.'
            )

        st.write("")

        # --------------------------------------------------
        # EMPTY STATE
        # --------------------------------------------------

        if not records:

            with st.container(border=True):

                st.markdown("### Your learning journey starts here")

                st.write(
                    "You haven't added any certifications yet. "
                    "Explore the certification catalogue and add "
                    "opportunities you want to pursue."
                )

                st.info(
                    "Visit Discover Certifications to add your first "
                    "certification to My Learning."
                )

            return

        # --------------------------------------------------
        # FILTERS
        # --------------------------------------------------

        st.markdown("### Your certifications")

        filter_col, search_col = st.columns([1, 2])

        with filter_col:

            selected_status = st.selectbox(
                "Filter by status",
                [
                    "All",
                    "Pending",
                    "In Progress",
                    "Completed",
                ],
            )

        with search_col:

            search_query = st.text_input(
                "Search certifications",
                placeholder="Search by certification or provider...",
            )

        filtered_records = records

        if selected_status != "All":

            filtered_records = [
                record
                for record in filtered_records
                if record.status == selected_status
            ]

        if search_query.strip():

            keyword = search_query.strip().casefold()

            filtered_records = [
                record
                for record in filtered_records
                if (
                    keyword in record.certification.title.casefold()
                    or keyword in record.certification.provider.casefold()
                )
            ]

        st.caption(
            f"Showing {len(filtered_records)} of {len(records)} records"
        )

        if not filtered_records:

            st.info("No certifications match your current filters.")
            return

        # --------------------------------------------------
        # CERTIFICATION CARDS
        # --------------------------------------------------

        for record in filtered_records:

            certification = record.certification

            with st.container(border=True):

                title_col, status_col = st.columns([3, 1])

                with title_col:

                    st.markdown(
                        f"### {certification.title}"
                    )

                    st.caption(
                        f"PROVIDER · {certification.provider}"
                    )

                with status_col:

                    st.markdown(
                        f"**{get_status_icon(record.status)} "
                        f"{record.status}**"
                    )

                if certification.description:
                    st.write(certification.description)

                # Certification details

                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:

                    st.caption(
                        "Duration: "
                        f"{certification.estimated_duration or 'Not specified'}"
                    )

                with detail_col2:

                    st.caption(
                        "Cost: "
                        f"{certification.cost_information or 'Not specified'}"
                    )

                # --------------------------------------------------
                # PROGRESS
                # --------------------------------------------------

                progress = float(record.progress_percentage or 0)

                st.markdown("**Learning progress**")

                st.progress(
                    min(1.0, max(0.0, progress / 100))
                )

                st.caption(
                    f"{progress:.1f}% completed"
                )

                # --------------------------------------------------
                # OFFICIAL WEBSITE
                # --------------------------------------------------

                if certification.official_url:

                    st.link_button(
                        "Visit official website",
                        certification.official_url
                    )

                st.divider()

                # --------------------------------------------------
                # MILESTONE MANAGEMENT
                # --------------------------------------------------

                with st.expander(
                    "Manage learning milestones",
                    expanded=False,
                ):

                    render_milestone_checklist(
                        database,
                        user_id,
                        record,
                    )

                # --------------------------------------------------
                # REMOVE CERTIFICATION
                # --------------------------------------------------

                with st.expander("Remove certification"):

                    st.warning(
                        "This removes the certification from your "
                        "learning list. Linked certificates must be "
                        "removed first."
                    )

                    confirmed = st.checkbox(
                        "I confirm that I want to remove this record.",
                        key=f"confirm_remove_{record.id}",
                    )

                    if st.button(
                        "Remove from My Learning",
                        key=f"remove_{record.id}",
                        disabled=not confirmed,
                        use_container_width=True,
                    ):

                        success, message = remove_from_learning_list(
                            database,
                            user_id,
                            record.id,
                        )

                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

                st.write("")

    except Exception:
        st.error(
            "Unable to load your learning records. "
            "Please try again."
        )

    finally:
        database.close()
