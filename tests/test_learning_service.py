
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database.models import User, Certification
from app.services.learning_service import (
    add_to_learning_list,
    get_learning_records,
    update_learning_progress,
    update_learning_status,
    remove_from_learning_list,
    get_learning_statistics,
)


@pytest.fixture
def database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine)
    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def sample_data(database):
    user1 = User(
        full_name="Student One",
        email="student1@example.com",
        password_hash="test_hash",
    )
    user2 = User(
        full_name="Student Two",
        email="student2@example.com",
        password_hash="test_hash",
    )

    certification = Certification(
        title="Python Certification",
        provider="Test Provider",
        official_url="https://example.com",
    )

    database.add_all([user1, user2, certification])
    database.commit()

    return user1, user2, certification


def test_add_to_learning_list(database, sample_data):
    user1, _, certification = sample_data

    success, message = add_to_learning_list(
        database, user1.id, certification.id
    )

    assert success is True
    assert "added" in message.lower()


def test_prevent_duplicate_learning_record(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)

    success, message = add_to_learning_list(
        database, user1.id, certification.id
    )

    assert success is False
    assert "already" in message.lower()


def test_student_data_isolation(database, sample_data):
    user1, user2, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)

    assert len(get_learning_records(database, user1.id)) == 1
    assert len(get_learning_records(database, user2.id)) == 0


def test_update_progress(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_progress(
        database, user1.id, record.id, 50
    )

    assert success is True
    assert record.progress_percentage == 50
    assert record.status == "In Progress"
    assert record.started_at is not None


def test_complete_at_100_percent(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_progress(
        database, user1.id, record.id, 100
    )

    assert success is True
    assert record.status == "Completed"


def test_reject_invalid_progress(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_progress(
        database, user1.id, record.id, 150
    )

    assert success is False


def test_update_status(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_status(
        database, user1.id, record.id, "Completed"
    )

    assert success is True
    assert record.progress_percentage == 100


def test_prevent_cross_student_update(database, sample_data):
    user1, user2, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, message = update_learning_progress(
        database, user2.id, record.id, 50
    )

    assert success is False
    assert "not found" in message.lower()
    assert record.progress_percentage == 0


def test_learning_statistics(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)

    stats = get_learning_statistics(database, user1.id)

    assert stats["total"] == 1
    assert stats["pending"] == 1
    assert stats["completed"] == 0


def test_remove_learning_record(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = remove_from_learning_list(
        database, user1.id, record.id
    )

    assert success is True
    assert len(get_learning_records(database, user1.id)) == 0

def test_prevent_cross_student_delete(database, sample_data):
    user1, user2, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, message = remove_from_learning_list(
        database, user2.id, record.id
    )

    assert success is False
    assert "not found" in message.lower()
    assert len(get_learning_records(database, user1.id)) == 1


def test_reject_invalid_status(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_status(
        database, user1.id, record.id, "Invalid"
    )

    assert success is False
    assert record.status == "Pending"


def test_reject_non_numeric_progress(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_progress(
        database, user1.id, record.id, "invalid"
    )

    assert success is False
    assert record.progress_percentage == 0


def test_reject_boolean_progress(database, sample_data):
    user1, _, certification = sample_data

    add_to_learning_list(database, user1.id, certification.id)
    record = get_learning_records(database, user1.id)[0]

    success, _ = update_learning_progress(
        database, user1.id, record.id, True
    )

    assert success is False
    assert record.progress_percentage == 0