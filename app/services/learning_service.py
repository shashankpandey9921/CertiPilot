
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import UserCertification, Certification


VALID_STATUSES = {"Pending", "In Progress", "Completed"}


def add_to_learning_list(
    database: Session,
    user_id: int,
    certification_id: int
):
    """Add a certification to a student's learning list."""

    user = database.query(UserCertification).filter(
        UserCertification.user_id == user_id,
        UserCertification.certification_id == certification_id
    ).first()

    if user:
        return False, "Certification is already in your learning list."

    certification = database.query(Certification).filter(
        Certification.id == certification_id
    ).first()

    if not certification:
        return False, "Certification not found."

    try:
        record = UserCertification(
            user_id=user_id,
            certification_id=certification_id,
            status="Pending",
            progress_percentage=0.0
        )

        database.add(record)
        database.commit()

        return True, "Certification added to your learning list."

    except Exception:
        database.rollback()
        return False, "Unable to add certification."


def get_learning_records(database: Session, user_id: int):
    """Get only the learning records belonging to one student."""

    return (
        database.query(UserCertification)
        .filter(UserCertification.user_id == user_id)
        .order_by(UserCertification.updated_at.desc())
        .all()
    )


def update_learning_progress(
    database: Session,
    user_id: int,
    record_id: int,
    progress_percentage: float
):
    """Update progress for a record owned by the student."""

    if isinstance(progress_percentage, bool):
        return False, "Progress must be a number."

    try:
        progress_percentage = float(progress_percentage)
    except (TypeError, ValueError):
        return False, "Invalid progress value."

    if not 0 <= progress_percentage <= 100:
        return False, "Progress must be between 0 and 100."

    record = database.query(UserCertification).filter(
        UserCertification.id == record_id,
        UserCertification.user_id == user_id
    ).first()

    if not record:
        return False, "Learning record not found."

    try:
        record.progress_percentage = progress_percentage

        if progress_percentage == 100:
            record.status = "Completed"
        elif progress_percentage > 0:
            record.status = "In Progress"

        if progress_percentage > 0 and not record.started_at:
            record.started_at = datetime.now(timezone.utc)

        record.updated_at = datetime.now(timezone.utc)

        database.commit()

        return True, "Learning progress updated successfully."

    except Exception:
        database.rollback()
        return False, "Unable to update learning progress."


def update_learning_status(
    database: Session,
    user_id: int,
    record_id: int,
    status: str
):
    """Update the status of a student's learning record."""

    if status not in VALID_STATUSES:
        return False, "Invalid learning status."

    record = database.query(UserCertification).filter(
        UserCertification.id == record_id,
        UserCertification.user_id == user_id
    ).first()

    if not record:
        return False, "Learning record not found."

    try:
        record.status = status

        if status == "Completed":
            record.progress_percentage = 100.0
        elif status == "Pending":
            record.progress_percentage = 0.0
            record.started_at = None
        elif not record.started_at:
            record.started_at = datetime.now(timezone.utc)

        record.updated_at = datetime.now(timezone.utc)

        database.commit()

        return True, "Learning status updated successfully."

    except Exception:
        database.rollback()
        return False, "Unable to update learning status."


def remove_from_learning_list(
    database: Session,
    user_id: int,
    record_id: int
):
    """Remove only the student's own learning record."""

    record = database.query(UserCertification).filter(
        UserCertification.id == record_id,
        UserCertification.user_id == user_id
    ).first()

    if not record:
        return False, "Learning record not found."

    if record.certificates:
        return False, "Remove linked certificates before removing this record."

    try:
        database.delete(record)
        database.commit()

        return True, "Certification removed from your learning list."

    except Exception:
        database.rollback()
        return False, "Unable to remove learning record."


def get_learning_statistics(database: Session, user_id: int):
    """Return learning statistics for one student."""

    records = get_learning_records(database, user_id)

    total = len(records)
    completed = sum(r.status == "Completed" for r in records)
    in_progress = sum(r.status == "In Progress" for r in records)
    pending = sum(r.status == "Pending" for r in records)

    average_progress = (
        sum(r.progress_percentage for r in records) / total
        if total else 0.0
    )

    return {
        "total": total,
        "completed": completed,
        "in_progress": in_progress,
        "pending": pending,
        "average_progress": round(average_progress, 2)
    }

