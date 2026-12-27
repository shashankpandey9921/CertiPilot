
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database import models
from app.services.certification_service import (
    add_certification,
    get_all_certifications,
    get_certification_by_id,
    search_certifications,
)


@pytest.fixture
def database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
    )

    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_add_certification(database):
    success, message = add_certification(
        database,
        "Python Certification",
        "Python Institute",
        "https://example.com/python",
    )

    assert success is True
    assert message == "Certification added successfully."


def test_prevent_duplicate_certification(database):
    add_certification(
        database,
        "Python Certification",
        "Python Institute",
        "https://example.com/python",
    )

    success, message = add_certification(
        database,
        "Python Certification",
        "Python Institute",
        "https://example.com/python",
    )

    assert success is False
    assert message == "This certification already exists."


def test_get_all_certifications(database):
    add_certification(
        database,
        "Python Certification",
        "Python Institute",
        "https://example.com/python",
    )

    records = get_all_certifications(database)

    assert len(records) == 1
    assert records[0].title == "Python Certification"


def test_search_certifications(database):
    add_certification(
        database,
        "Python Certification",
        "Python Institute",
        "https://example.com/python",
    )

    results = search_certifications(
        database,
        keyword="Python",
    )

    assert len(results) == 1


def test_get_certification_by_id(database):
    add_certification(
        database,
        "Python Certification",
        "Python Institute",
        "https://example.com/python",
    )

    records = get_all_certifications(database)

    result = get_certification_by_id(
        database,
        records[0].id,
    )

    assert result is not None
    assert result.title == "Python Certification"


def test_reject_empty_certification_details(database):
    success, message = add_certification(
        database,
        "",
        "Python Institute",
        "https://example.com/python",
    )

    assert success is False
    assert "required" in message.lower()
