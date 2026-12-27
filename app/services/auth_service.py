
import re

from sqlalchemy.orm import Session

from app.database.models import User
from app.utils.security import hash_password, verify_password


def validate_email(email: str) -> bool:
    """Basic email format validation."""

    if not isinstance(email, str) or len(email) > 254:
        return False

    pattern = r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"

    return bool(re.fullmatch(pattern, email.strip()))



def register_user(
    database: Session,
    full_name: str,
    email: str,
    password: str
):
    """Register a new student account safely."""

    if not isinstance(full_name, str):
        return False, "Please enter a valid full name."

    normalized_name = full_name.strip()

    if len(normalized_name) < 2:
        return False, "Please enter a valid full name."

    if len(normalized_name) > 150:
        return False, "Name cannot exceed 150 characters."

    if not validate_email(email):
        return False, "Please enter a valid email address."

    if not isinstance(password, str) or len(password) < 10:
        return False, "Password must contain at least 10 characters."

    if len(password) > 128:
        return False, "Password cannot exceed 128 characters."

    normalized_email = email.strip().lower()

    existing_user = (
        database.query(User)
        .filter(User.email == normalized_email)
        .first()
    )

    if existing_user:
        return False, "An account with this email already exists."

    try:
        new_user = User(
            full_name=normalized_name,
            email=normalized_email,
            password_hash=hash_password(password)
        )

        database.add(new_user)
        database.commit()
        database.refresh(new_user)

        return True, "Account created successfully."

    except Exception:
        database.rollback()
        return False, "Registration failed. Please try again."

def login_user(database: Session, email: str, password: str):
    """Authenticate a student."""

    if not isinstance(email, str) or not isinstance(password, str):
        return None

    normalized_email = email.strip().lower()

    user = (
        database.query(User)
        .filter(User.email == normalized_email)
        .first()
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user
