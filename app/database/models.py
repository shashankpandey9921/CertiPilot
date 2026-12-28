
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
    Boolean,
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
        "UserCertification",
        back_populates="user"
    )

    certificates = relationship(
        "Certificate",
        back_populates="user"
    )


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
        "UserCertification",
        back_populates="certification"
    )


class UserCertification(Base):
    __tablename__ = "user_certifications"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    certification_id = Column(
        Integer,
        ForeignKey("certifications.id"),
        nullable=False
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

    user = relationship(
        "User",
        back_populates="learning_records"
    )

    certification = relationship(
        "Certification",
        back_populates="student_records"
    )

    certificates = relationship(
        "Certificate",
        back_populates="user_certification"
    )

    milestones = relationship(
        "LearningMilestone",
        back_populates="learning_record",
        cascade="all, delete-orphan"
    )


class LearningMilestone(Base):
    __tablename__ = "learning_milestones"

    id = Column(Integer, primary_key=True, index=True)

    user_certification_id = Column(
        Integer,
        ForeignKey("user_certifications.id"),
        nullable=False,
        index=True
    )

    title = Column(String(180), nullable=False)
    description = Column(Text)

    is_completed = Column(
        Boolean,
        default=False,
        nullable=False
    )

    completed_at = Column(DateTime(timezone=True))

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        UniqueConstraint(
            "user_certification_id",
            "title",
            name="uq_learning_milestone"
        ),
    )

    learning_record = relationship(
        "UserCertification",
        back_populates="milestones"
    )


class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    user_certification_id = Column(
        Integer,
        ForeignKey("user_certifications.id"),
        nullable=False
    )

    title = Column(String(255), nullable=False)
    issuer = Column(String(255), nullable=False)
    issue_date = Column(DateTime(timezone=True))
    credential_id = Column(String(255))

    file_path = Column(Text, nullable=False)
    verification_url = Column(Text)

    uploaded_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    user = relationship(
        "User",
        back_populates="certificates"
    )

    user_certification = relationship(
        "UserCertification",
        back_populates="certificates"
    )


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)

    # NULL user_id means shared platform knowledge.
    # A non-NULL user_id means private student knowledge.
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    title = Column(String(255), nullable=False)
    source_type = Column(String(50), nullable=False)
    source_url = Column(Text)

    verification_status = Column(
        String(50),
        default="not_independently_verified",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    chunks = relationship(
        "KnowledgeChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(
        Integer,
        ForeignKey("knowledge_documents.id"),
        nullable=False,
        index=True
    )

    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)

    # Embeddings are stored as JSON-encoded numerical vectors.
    embedding = Column(Text, nullable=False)

    embedding_model = Column(
        String(100),
        default="all-minilm",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="uq_document_chunk"
        ),
    )

    document = relationship(
        "KnowledgeDocument",
        back_populates="chunks"
    )

class ChatConversation(Base):
    __tablename__ = "chat_conversations"

    id = Column(Integer, primary_key=True, index=True)

    conversation_id = Column(
        String(36),
        unique=True,
        nullable=False,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    title = Column(String(255), default="New Conversation")

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    messages = relationship(
        "ChatMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="ChatMessage.id"
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)

    conversation_db_id = Column(
        Integer,
        ForeignKey("chat_conversations.id"),
        nullable=False,
        index=True
    )

    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    conversation = relationship(
        "ChatConversation",
        back_populates="messages"
    )
