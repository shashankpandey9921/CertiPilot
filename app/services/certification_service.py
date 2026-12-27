
from sqlalchemy.orm import Session

from app.database.models import Certification


def add_certification(
    database: Session,
    title: str,
    provider: str,
    official_url: str,
    description: str = "",
    eligibility: str = "",
    estimated_duration: str = "",
    cost_information: str = ""
):
    """Add a certification to the catalogue."""

    title = title.strip() if title else ""
    provider = provider.strip() if provider else ""
    official_url = official_url.strip() if official_url else ""

    if not title or not provider or not official_url:
        return False, "Title, provider and official URL are required."

    existing = (
        database.query(Certification)
        .filter(
            Certification.title == title,
            Certification.provider == provider
        )
        .first()
    )

    if existing:
        return False, "This certification already exists."

    try:
        certification = Certification(
            title=title,
            provider=provider,
            official_url=official_url,
            description=description,
            eligibility=eligibility,
            estimated_duration=estimated_duration,
            cost_information=cost_information
        )

        database.add(certification)
        database.commit()
        database.refresh(certification)

        return True, "Certification added successfully."

    except Exception:
        database.rollback()
        return False, "Unable to add certification."


def get_all_certifications(database: Session):
    """Retrieve all certifications."""

    return (
        database.query(Certification)
        .order_by(Certification.title.asc())
        .all()
    )


def search_certifications(
    database: Session,
    keyword: str = "",
    provider: str = ""
):
    """Search certifications by title, provider or description."""

    query = database.query(Certification)

    if keyword.strip():
        search_term = f"%{keyword.strip()}%"

        query = query.filter(
            (Certification.title.ilike(search_term))
            | (Certification.provider.ilike(search_term))
            | (Certification.description.ilike(search_term))
        )

    if provider.strip():
        query = query.filter(
            Certification.provider.ilike(provider.strip())
        )

    return query.order_by(Certification.title.asc()).all()


def get_certification_by_id(database: Session, certification_id: int):
    """Retrieve one certification by its ID."""

    return (
        database.query(Certification)
        .filter(Certification.id == certification_id)
        .first()
    )
