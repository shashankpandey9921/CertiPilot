
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database import models
from app.services.auth_service import register_user, login_user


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


def test_registration_and_login(database):
    email = "test_certipilot@example.com"

    success, message = register_user(
        database,
        "Test Student",
        email,
        "TestPassword123",
    )

    assert success, message

    user = login_user(
        database,
        email,
        "TestPassword123",
    )

    assert user is not None
    assert user.email == email

    wrong_password = login_user(
        database,
        email,
        "WrongPassword123",
    )

    assert wrong_password is None


def test_duplicate_registration(database):
    email = "duplicate@example.com"

    success, message = register_user(
        database,
        "Test Student",
        email,
        "TestPassword123",
    )

    assert success, message

    success, message = register_user(
        database,
        "Another Student",
        email,
        "AnotherPassword123",
    )

    assert success is False


def test_invalid_password_login(database):
    user = login_user(
        database,
        "unknown@example.com",
        "WrongPassword123",
    )

    assert user is None
