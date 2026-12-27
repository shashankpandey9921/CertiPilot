
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database import models
from app.services.auth_service import register_user, login_user
from app.utils.security import hash_password, verify_password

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
def test_password_hash_uses_unique_salts():
    password = "SecurePassword123"

    hash_one = hash_password(password)
    hash_two = hash_password(password)

    assert hash_one != hash_two
    assert verify_password(password, hash_one)
    assert verify_password(password, hash_two)


def test_malformed_password_hash_is_rejected():
    assert verify_password(
        "SecurePassword123",
        "invalid$hash"
    ) is False


def test_modified_scrypt_parameters_are_rejected():
    password_hash = hash_password("SecurePassword123")

    parts = password_hash.split("$")
    parts[1] = "999999999"

    modified_hash = "$".join(parts)

    assert verify_password(
        "SecurePassword123",
        modified_hash
    ) is False


def test_wrong_password_is_rejected():
    password_hash = hash_password("SecurePassword123")

    assert verify_password(
        "DifferentPassword123",
        password_hash
    ) is False


def test_invalid_password_type_is_rejected():
    with pytest.raises(ValueError):
        hash_password(None)

    assert verify_password(None, "invalid") is False


def test_password_over_maximum_length_is_rejected():
    with pytest.raises(ValueError):
        hash_password("A" * 129)

    password_hash = hash_password("SecurePassword123")

    assert verify_password("A" * 129, password_hash) is False

def test_registration_rejects_invalid_name_types(database):
    success, message = register_user(
        database,
        None,
        "student@example.com",
        "SecurePassword123",
    )

    assert success is False
    assert "valid full name" in message


def test_registration_rejects_short_name(database):
    success, message = register_user(
        database,
        "A",
        "student@example.com",
        "SecurePassword123",
    )

    assert success is False


def test_registration_rejects_invalid_email(database):
    success, message = register_user(
        database,
        "Test Student",
        "invalid-email",
        "SecurePassword123",
    )

    assert success is False
    assert "email" in message


def test_registration_normalizes_email(database):
    success, message = register_user(
        database,
        "Test Student",
        "  STUDENT@EXAMPLE.COM  ",
        "SecurePassword123",
    )

    assert success is True

    user = login_user(
        database,
        "student@example.com",
        "SecurePassword123",
    )

    assert user is not None
    assert user.email == "student@example.com"    