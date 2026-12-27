
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    learning_records = relationship(
        "UserCertification", back_populates="user"
    )
    certificates = relationship("Certificate", back_populates="user")


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    provider = Column(String(150), nullable=False)
    official_url = Column(Text)
    description = Column(Text)
    eligibility = Column(Text)
    estimated_duration = Column(String(100))
    cost_information = Column(String(255))
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    student_records = relationship(
        "UserCertification", back_populates="certification"
    )


class UserCertification(Base):
    __tablename__ = "user_certifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    certification_id = Column(
        Integer, ForeignKey("certifications.id"), nullable=False
    )
    status = Column(String(50), default="Pending")
    progress_percentage = Column(Float, default=0.0)
    started_at = Column(DateTime(timezone=True))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        UniqueConstraint("user_id", "certification_id"),
    )

    user = relationship("User", back_populates="learning_records")
    certification = relationship(
        "Certification", back_populates="student_records"
    )
    certificates = relationship(
        "Certificate", back_populates="user_certification"
    )


class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user_certification_id = Column(
        Integer, ForeignKey("user_certifications.id"), nullable=False
    )
    file_path = Column(Text, nullable=False)
    verification_url = Column(Text)
    uploaded_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    user = relationship("User", back_populates="certificates")
    user_certification = relationship(
        "UserCertification", back_populates="certificates"
    )

