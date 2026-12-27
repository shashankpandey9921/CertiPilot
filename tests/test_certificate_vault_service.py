
import pytest
import pymupdf

from pathlib import Path
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database.models import User, Certification, UserCertification
from app.services import certificate_vault_service as vault


@pytest.fixture
def database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)
    session = TestingSession()

    user = User(
        full_name="Test Student",
        email="student@example.com",
        password_hash="test_hash",
    )
    session.add(user)

    certification = Certification(
        title="Python Certification",
        provider="Test Provider",
        official_url="https://example.com",
    )
    session.add(certification)
    session.commit()

    learning_record = UserCertification(
        user_id=user.id,
        certification_id=certification.id,
        status="Completed",
        progress_percentage=100,
    )
    session.add(learning_record)
    session.commit()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def second_student(database):
    user = User(
        full_name="Second Student",
        email="second@example.com",
        password_hash="test_hash",
    )
    database.add(user)
    database.commit()
    return user


@pytest.fixture
def storage_directory(monkeypatch, tmp_path):
    directory = tmp_path / "certificates"
    directory.mkdir()

    # Keep the test directory inside BASE_DIR because the service
    # stores paths relative to BASE_DIR.
    relative_directory = Path("data") / "test_certificates"
    actual_directory = vault.BASE_DIR / relative_directory

    actual_directory.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(vault, "CERTIFICATE_DIR", actual_directory)

    yield actual_directory

    for file in actual_directory.iterdir():
        if file.is_file():
            file.unlink()

    actual_directory.rmdir()


@pytest.fixture
def pdf_bytes():
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Test certificate")

    content = document.tobytes()
    document.close()

    return content


def test_add_certificate_success(
    database,
    storage_directory,
    pdf_bytes,
):
    record = database.query(UserCertification).first()

    certificate = vault.add_certificate(
        database=database,
        user_id=record.user_id,
        user_certification_id=record.id,
        title="Python Certificate",
        issuer="Test Academy",
        file_bytes=pdf_bytes,
        issue_date=date(2026, 12, 1),
        credential_id="PY-12345",
        verification_url="https://example.com/verify/PY-12345",
    )

    assert certificate.id is not None
    assert certificate.title == "Python Certificate"
    assert certificate.issuer == "Test Academy"
    assert certificate.credential_id == "PY-12345"
    assert certificate.file_path.endswith(".pdf")

    stored_file = vault.BASE_DIR / certificate.file_path

    assert stored_file.exists()
    assert stored_file.read_bytes() == pdf_bytes


def test_get_student_certificates(
    database,
    storage_directory,
    pdf_bytes,
):
    record = database.query(UserCertification).first()

    vault.add_certificate(
        database,
        record.user_id,
        record.id,
        "Python Certificate",
        "Test Academy",
        pdf_bytes,
    )

    certificates = vault.get_student_certificates(
        database,
        record.user_id,
    )

    assert len(certificates) == 1
    assert certificates[0].title == "Python Certificate"


def test_student_cannot_view_another_students_certificate(
    database,
    storage_directory,
    pdf_bytes,
    second_student,
):
    record = database.query(UserCertification).first()

    certificate = vault.add_certificate(
        database,
        record.user_id,
        record.id,
        "Python Certificate",
        "Test Academy",
        pdf_bytes,
    )

    result = vault.get_certificate_by_id(
        database,
        second_student.id,
        certificate.id,
    )

    assert result is None


def test_student_cannot_use_another_students_learning_record(
    database,
    second_student,
    pdf_bytes,
):
    record = database.query(UserCertification).first()

    with pytest.raises(ValueError, match="does not belong"):
        vault.add_certificate(
            database,
            second_student.id,
            record.id,
            "Python Certificate",
            "Test Academy",
            pdf_bytes,
        )


def test_reject_empty_file(database, storage_directory):
    record = database.query(UserCertification).first()

    with pytest.raises(ValueError, match="empty"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "Test Academy",
            b"",
        )


def test_reject_non_pdf_file(database, storage_directory):
    record = database.query(UserCertification).first()

    with pytest.raises(ValueError, match="PDF"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "Test Academy",
            b"This is not a PDF",
        )


def test_reject_oversized_file(database, storage_directory):
    record = database.query(UserCertification).first()

    oversized_file = b"%PDF-" + b"A" * (
        vault.MAX_FILE_SIZE
    )

    with pytest.raises(ValueError, match="5 MB"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "Test Academy",
            oversized_file,
        )


def test_reject_missing_title(database, storage_directory, pdf_bytes):
    record = database.query(UserCertification).first()

    with pytest.raises(ValueError, match="title"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "",
            "Test Academy",
            pdf_bytes,
        )


def test_reject_missing_issuer(database, storage_directory, pdf_bytes):
    record = database.query(UserCertification).first()

    with pytest.raises(ValueError, match="Issuer"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "",
            pdf_bytes,
        )


def test_reject_invalid_verification_url(
    database,
    storage_directory,
    pdf_bytes,
):
    record = database.query(UserCertification).first()

    with pytest.raises(ValueError, match="HTTPS"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "Test Academy",
            pdf_bytes,
            verification_url="http://example.com/verify",
        )


def test_reject_invalid_user_id(database):
    with pytest.raises(ValueError, match="user ID"):
        vault.get_student_certificates(database, 0)


def test_reject_invalid_certificate_id(database):
    with pytest.raises(ValueError, match="certificate ID"):
        vault.get_certificate_by_id(database, 1, 0)


def test_delete_certificate(
    database,
    storage_directory,
    pdf_bytes,
):
    record = database.query(UserCertification).first()

    certificate = vault.add_certificate(
        database,
        record.user_id,
        record.id,
        "Python Certificate",
        "Test Academy",
        pdf_bytes,
    )

    stored_file = vault.BASE_DIR / certificate.file_path

    assert stored_file.exists()

    result = vault.delete_certificate(
        database,
        record.user_id,
        certificate.id,
    )

    assert result is True
    assert not stored_file.exists()

    assert vault.get_certificate_by_id(
        database,
        record.user_id,
        certificate.id,
    ) is None


def test_delete_nonexistent_certificate(database):
    result = vault.delete_certificate(database, 1, 99999)

    assert result is False


def test_database_failure_removes_uploaded_file(
    database,
    storage_directory,
    pdf_bytes,
    monkeypatch,
):
    record = database.query(UserCertification).first()

    def failing_commit():
        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(database, "commit", failing_commit)

    with pytest.raises(RuntimeError, match="database failure"):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "Test Academy",
            pdf_bytes,
        )

    assert list(storage_directory.iterdir()) == []

def test_student_cannot_delete_another_students_certificate(
    database,
    storage_directory,
    pdf_bytes,
    second_student,
):
    record = database.query(UserCertification).first()

    certificate = vault.add_certificate(
        database,
        record.user_id,
        record.id,
        "Python Certificate",
        "Test Academy",
        pdf_bytes,
    )

    result = vault.delete_certificate(
        database,
        second_student.id,
        certificate.id,
    )

    assert result is False

    # Original owner must still have access.
    assert vault.get_certificate_by_id(
        database,
        record.user_id,
        certificate.id,
    ) is not None


def test_certificate_owner_matches_learning_record_owner(
    database,
    storage_directory,
    pdf_bytes,
):
    record = database.query(UserCertification).first()

    certificate = vault.add_certificate(
        database,
        record.user_id,
        record.id,
        "Python Certificate",
        "Test Academy",
        pdf_bytes,
    )

    assert certificate.user_id == record.user_id
    assert certificate.user_certification_id == record.id

def test_reject_corrupted_pdf(database, storage_directory):
    record = database.query(UserCertification).first()

    corrupted_pdf = b"%PDF-1.4\nThis is not a valid PDF document."

    with pytest.raises(ValueError):
        vault.add_certificate(
            database,
            record.user_id,
            record.id,
            "Python Certificate",
            "Test Academy",
            corrupted_pdf,
        )    