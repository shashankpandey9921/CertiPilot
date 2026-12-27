
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database.models import User
from app.services.knowledge_base_service import store_knowledge_document
from app.services.rag_service import answer_with_knowledge_base


def test_live_rag_workflow():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(bind=engine)
    database = TestingSession()

    try:
        user = User(
            full_name="RAG Test Student",
            email="ragtest@example.com",
            password_hash="test_hash",
        )

        database.add(user)
        database.commit()

        content = """
        Python is a high-level, general-purpose programming language.
        Python supports procedural, object-oriented, and functional
        programming.
        Machine learning uses algorithms to learn patterns from data.
        Python libraries such as NumPy, Pandas, and Scikit-learn
        are commonly used in machine learning.
        """

        stored, result = store_knowledge_document(
            database=database,
            title="Python and Machine Learning Guide",
            content=content,
            source_type="manual",
            user_id=user.id,
        )

        assert stored is True, result

        success, response = answer_with_knowledge_base(
            database=database,
            user_id=user.id,
            question="Which Python libraries are used in machine learning?",
        )

        assert success is True, response
        assert response["retrieval_used"] is True
        assert len(response["sources"]) > 0
        assert isinstance(response["answer"], str)
        assert len(response["answer"]) > 0

        print("\nGenerated Answer:")
        print(response["answer"])

        print("\nRetrieved Sources:")
        for source in response["sources"]:
            print(source["document_title"])

    finally:
        database.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
