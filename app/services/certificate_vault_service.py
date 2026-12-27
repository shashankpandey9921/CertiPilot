
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from sqlalchemy.orm import Session

from app.database.db import BASE_DIR
from app.database.models import Certificate, User, UserCertification


CERTIFICATE_DIR = BASE_DIR / "data" / "certificates"

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSION = ".pdf"


def _validate_user_id(user_id):
    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
    ):
        raise ValueError("Invalid user ID.")


def _validate_text(value, field_name, max_length=255):
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")

    value = value.strip()

    if not value:
        raise ValueError(f"{field_name} is required.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value



def _validate_verification_url(url):
    if url is None or url == "":
        return None

    if not isinstance(url, str) or len(url) > 2048:
        raise ValueError("Invalid verification URL.")

    url = url.strip()

    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Invalid verification URL.") from exc

    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        raise ValueError(
            "Verification URL must be a valid HTTPS URL."
        )

    if port not in (None, 443):
        raise ValueError("Unsupported verification URL port.")

    return url


def _validate_issue_date(issue_date):
    if issue_date is None:
        return None

    if isinstance(issue_date, datetime):
        if issue_date.tzinfo is None:
            return issue_date.replace(tzinfo=timezone.utc)
        return issue_date

    if isinstance(issue_date, date):
        return datetime.combine(
            issue_date,
            datetime.min.time(),
            tzinfo=timezone.utc
        )

    raise ValueError("Issue date must be a date or datetime.")


def _validate_pdf(file_bytes):
    if not isinstance(file_bytes, bytes):
        raise ValueError("Certificate file must be provided as bytes.")

    if not file_bytes:
        raise ValueError("Certificate file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("Certificate file cannot exceed 5 MB.")

    if not file_bytes.startswith(b"%PDF-"):
        raise ValueError("Only valid PDF certificate files are accepted.")

    import pymupdf

    try:
        document = pymupdf.open(stream=file_bytes, filetype="pdf")

        if document.is_encrypted or document.page_count == 0:
            raise ValueError("Invalid or unsupported PDF certificate.")

        document.close()

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError("Invalid or corrupted PDF certificate.") from exc

def _get_owned_learning_record(database, user_id, record_id):
    return (
        database.query(UserCertification)
        .filter(
            UserCertification.id == record_id,
            UserCertification.user_id == user_id
        )
        .first()
    )


def add_certificate(
    database: Session,
    user_id: int,
    user_certification_id: int,
    title: str,
    issuer: str,
    file_bytes: bytes,
    issue_date=None,
    credential_id=None,
    verification_url=None,
):
    """
    Save a certificate belonging to the authenticated student.

    Returns the newly created Certificate database object.
    """

    _validate_user_id(user_id)

    if (
        not isinstance(user_certification_id, int)
        or isinstance(user_certification_id, bool)
        or user_certification_id <= 0
    ):
        raise ValueError("Invalid learning record ID.")

    title = _validate_text(title, "Certificate title")
    issuer = _validate_text(issuer, "Issuer")

    if credential_id is not None:
        credential_id = _validate_text(
            credential_id,
            "Credential ID"
        )

    issue_date = _validate_issue_date(issue_date)
    verification_url = _validate_verification_url(verification_url)
    _validate_pdf(file_bytes)

    user = database.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise ValueError("Student account not found.")

    learning_record = _get_owned_learning_record(
        database,
        user_id,
        user_certification_id
    )

    if not learning_record:
        raise ValueError(
            "Learning record does not belong to this student."
        )

    CERTIFICATE_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4().hex}{ALLOWED_EXTENSION}"
    file_path = CERTIFICATE_DIR / filename

    try:
        with file_path.open("xb") as certificate_file:
            certificate_file.write(file_bytes)

        certificate = Certificate(
            user_id=user_id,
            user_certification_id=user_certification_id,
            title=title,
            issuer=issuer,
            issue_date=issue_date,
            credential_id=credential_id,
            file_path=str(file_path.relative_to(BASE_DIR)),
            verification_url=verification_url,
        )

        database.add(certificate)
        database.commit()
        database.refresh(certificate)

        return certificate

    except Exception:
        database.rollback()

        if file_path.exists():
            file_path.unlink()

        raise


def get_student_certificates(database: Session, user_id: int):
    """Return certificates belonging only to the requested student."""

    _validate_user_id(user_id)

    return (
        database.query(Certificate)
        .filter(Certificate.user_id == user_id)
        .order_by(Certificate.uploaded_at.desc())
        .all()
    )


def get_certificate_by_id(
    database: Session,
    user_id: int,
    certificate_id: int
):
    """Retrieve one certificate with ownership verification."""

    _validate_user_id(user_id)

    if (
        not isinstance(certificate_id, int)
        or isinstance(certificate_id, bool)
        or certificate_id <= 0
    ):
        raise ValueError("Invalid certificate ID.")

    return (
        database.query(Certificate)
        .filter(
            Certificate.id == certificate_id,
            Certificate.user_id == user_id
        )
        .first()
    )


def delete_certificate(
    database: Session,
    user_id: int,
    certificate_id: int
):
    """Delete an owned certificate and its stored PDF."""

    certificate = get_certificate_by_id(
        database,
        user_id,
        certificate_id
    )

    if not certificate:
        return False

    stored_path = (BASE_DIR / certificate.file_path).resolve()
    allowed_directory = CERTIFICATE_DIR.resolve()

    if (
        stored_path.parent != allowed_directory
        or stored_path.suffix.lower() != ALLOWED_EXTENSION
    ):
        raise ValueError("Certificate storage path is invalid.")

    try:
        database.delete(certificate)
        database.commit()

    except Exception:
        database.rollback()
        raise

    if stored_path.is_file():
        stored_path.unlink()

    return True
