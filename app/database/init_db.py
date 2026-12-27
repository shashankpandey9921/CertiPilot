
from app.database.db import Base, engine
from app.database import models


def create_tables():
    """Create all registered database tables."""
    Base.metadata.create_all(bind=engine)
    print("CertiPilot AI database initialized successfully.")

    print("Created tables:")
    for table_name in Base.metadata.tables:
        print(f"- {table_name}")


if __name__ == "__main__":
    create_tables()
