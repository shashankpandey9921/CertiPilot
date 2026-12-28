
from datetime import datetime, timezone

from app.database.models import (
    UserCertification,
    Certification,
    LearningMilestone,
    Certificate,
)


VALID_STATUSES = {"Pending", "In Progress", "Completed"}

DEFAULT_MILESTONES = [
    {
        "title": "Learning plan reviewed",
        "description": "Review the certification syllabus, objectives and learning roadmap.",
    },
    {
        "title": "Learning modules completed",
        "description": "Complete the main learning modules and study resources.",
    },
    {
        "title": "Practice and assessment completed",
        "description": "Complete practice exercises, quizzes and preparation assessments.",
    },
    {
        "title": "Final preparation completed",
        "description": "Finish revision and prepare for the certification examination.",
    },
    {
        "title": "Certification earned",
        "description": "Confirm this only after successfully earning the certification.",
    },
]


def _now():
    return datetime.now(timezone.utc)


def _valid_positive_id(value):
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value > 0
    )


def _get_owned_record(database, user_id, record_id):
    if not _valid_positive_id(user_id):
        return None

    if not _valid_positive_id(record_id):
        return None

    return (
        database.query(UserCertification)
        .filter(
            UserCertification.id == record_id,
            UserCertification.user_id == user_id,
        )
        .first()
    )


def _ensure_record_milestones(database, record):
    """
    Create missing default milestones without changing
    existing milestone completion states.
    """
    existing_titles = {
        milestone.title
        for milestone in record.milestones
    }

    for item in DEFAULT_MILESTONES:
        if item["title"] not in existing_titles:
            milestone = LearningMilestone(
                user_certification_id=record.id,
                title=item["title"],
                description=item["description"],
                is_completed=False,
            )

            record.milestones.append(milestone)

    database.flush()


def _calculate_progress(record):
    milestones = record.milestones

    if not milestones:
        return 0.0

    completed = sum(
        1 for milestone in milestones
        if milestone.is_completed
    )

    return round(
        (completed / len(milestones)) * 100,
        2,
    )


def _synchronize_record_progress(database, record):
    """
    Calculate progress and status from completed milestones.
    """
    progress = _calculate_progress(record)

    record.progress_percentage = progress

    if progress >= 100:
        record.status = "Completed"

    elif progress > 0:
        record.status = "In Progress"

        if record.started_at is None:
            record.started_at = _now()

    else:
        record.status = "Pending"
        record.started_at = None

    record.updated_at = _now()

    database.flush()

    return progress


def add_to_learning_list(database, user_id, certification_id):
    """
    Add a certification to a student's learning list.
    Automatically creates default milestones.
    """
    if not _valid_positive_id(user_id):
        return False, "Invalid user ID."

    if not _valid_positive_id(certification_id):
        return False, "Invalid certification ID."

    try:
        existing = (
            database.query(UserCertification)
            .filter(
                UserCertification.user_id == user_id,
                UserCertification.certification_id == certification_id,
            )
            .first()
        )

        if existing:
            _ensure_record_milestones(database, existing)
            database.commit()

            return False, "Certification is already in your learning list."

        certification = (
            database.query(Certification)
            .filter(Certification.id == certification_id)
            .first()
        )

        if not certification:
            return False, "Certification not found."

        record = UserCertification(
            user_id=user_id,
            certification_id=certification_id,
            status="Pending",
            progress_percentage=0.0,
        )

        database.add(record)
        database.flush()

        _ensure_record_milestones(database, record)

        database.commit()

        return True, "Certification added to your learning list."

    except Exception:
        database.rollback()
        raise


def get_learning_records(database, user_id):
    """
    Return a student's learning records.
    Initialize milestones for older records when needed.
    """
    if not _valid_positive_id(user_id):
        return []

    try:
        records = (
            database.query(UserCertification)
            .filter(UserCertification.user_id == user_id)
            .order_by(UserCertification.updated_at.desc())
            .all()
        )

        for record in records:
            _ensure_record_milestones(database, record)

        database.commit()

        return records

    except Exception:
        database.rollback()
        raise


def get_learning_milestones(database, user_id, record_id):
    """
    Return milestones only for a learning record
    owned by the specified student.
    """
    record = _get_owned_record(database, user_id, record_id)

    if not record:
        return []

    try:
        _ensure_record_milestones(database, record)
        database.commit()

        return sorted(
            record.milestones,
            key=lambda milestone: milestone.id,
        )

    except Exception:
        database.rollback()
        raise


def update_learning_milestone(
    database,
    user_id,
    record_id,
    milestone_id,
    is_completed,
):
    """
    Update a milestone and automatically recalculate progress.
    """
    if not isinstance(is_completed, bool):
        return False, "Invalid milestone completion value."

    if not _valid_positive_id(milestone_id):
        return False, "Invalid milestone ID."

    record = _get_owned_record(database, user_id, record_id)

    if not record:
        return False, "Learning record not found."

    try:
        _ensure_record_milestones(database, record)

        milestone = (
            database.query(LearningMilestone)
            .filter(
                LearningMilestone.id == milestone_id,
                LearningMilestone.user_certification_id == record.id,
            )
            .first()
        )

        if not milestone:
            return False, "Milestone not found."

        # The final milestone requires the student's
        # confirmation that the certification was earned.
        if (
            milestone.title == "Certification earned"
            and is_completed
        ):
            other_milestones = [
                item for item in record.milestones
                if item.id != milestone.id
            ]

            if any(not item.is_completed for item in other_milestones):
                return (
                    False,
                    "Complete the preparation milestones first.",
                )

        milestone.is_completed = is_completed
        milestone.completed_at = _now() if is_completed else None

        database.flush()

        progress = _synchronize_record_progress(database, record)

        database.commit()

        return (
            True,
            f"Milestone updated. Learning progress: {progress}%.",
        )

    except Exception:
        database.rollback()
        raise


def update_learning_progress(
    database,
    user_id,
    record_id,
    progress_percentage,
):
    """
    Legacy manual progress function.
    Retained for compatibility with existing application code.
    New UI should use milestone-based progress.
    """
    if isinstance(progress_percentage, bool):
        return False, "Invalid progress value."

    try:
        progress = float(progress_percentage)
    except (TypeError, ValueError):
        return False, "Progress must be a valid number."

    if not 0 <= progress <= 100:
        return False, "Progress must be between 0 and 100."

    record = _get_owned_record(database, user_id, record_id)

    if not record:
        return False, "Learning record not found."

    try:
        record.progress_percentage = progress

        if progress >= 100:
            record.status = "Completed"

        elif progress > 0:
            record.status = "In Progress"

            if record.started_at is None:
                record.started_at = _now()

        else:
            record.status = "Pending"
            record.started_at = None

        record.updated_at = _now()

        database.commit()

        return True, "Learning progress updated successfully."

    except Exception:
        database.rollback()
        raise


def update_learning_status(database, user_id, record_id, status):
    """
    Legacy status-update function.
    Retained for compatibility with existing application code.
    """
    if status not in VALID_STATUSES:
        return False, "Invalid learning status."

    record = _get_owned_record(database, user_id, record_id)

    if not record:
        return False, "Learning record not found."

    try:
        record.status = status

        if status == "Completed":
            record.progress_percentage = 100.0

        elif status == "Pending":
            record.progress_percentage = 0.0
            record.started_at = None

        elif status == "In Progress":
            if record.started_at is None:
                record.started_at = _now()

        record.updated_at = _now()

        database.commit()

        return True, "Learning status updated successfully."

    except Exception:
        database.rollback()
        raise


def remove_from_learning_list(database, user_id, record_id):
    """
    Remove a student's learning record.
    Records with uploaded certificates cannot be removed.
    """
    record = _get_owned_record(database, user_id, record_id)

    if not record:
        return False, "Learning record not found."

    try:
        existing_certificate = (
            database.query(Certificate)
            .filter(
                Certificate.user_certification_id == record.id,
                Certificate.user_id == user_id,
            )
            .first()
        )

        if existing_certificate:
            return (
                False,
                "Remove the uploaded certificate before removing this record.",
            )

        database.delete(record)
        database.commit()

        return True, "Learning record removed successfully."

    except Exception:
        database.rollback()
        raise


def get_learning_statistics(database, user_id):
    """
    Return learning statistics for one student.
    """
    records = get_learning_records(database, user_id)

    total = len(records)

    completed = sum(
        1 for record in records
        if record.status == "Completed"
    )

    in_progress = sum(
        1 for record in records
        if record.status == "In Progress"
    )

    pending = sum(
        1 for record in records
        if record.status == "Pending"
    )

    average_progress = (
        round(
            sum(
                record.progress_percentage or 0
                for record in records
            ) / total,
            2,
        )
        if total
        else 0.0
    )

    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "pending": pending,
        "average_progress": average_progress,
    }
