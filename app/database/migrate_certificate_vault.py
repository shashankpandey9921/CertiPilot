from sqlalchemy import inspect, text

from app.database.db import engine


def migrate_certificate_vault():
    inspector = inspect(engine)

    if "certificates" not in inspector.get_table_names():
        raise RuntimeError(
            "Certificates table does not exist. "
            "Initialize the database first."
        )

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("certificates")
    }

    migrations = {
        "title": "ALTER TABLE certificates ADD COLUMN title VARCHAR(255)",
        "issuer": "ALTER TABLE certificates ADD COLUMN issuer VARCHAR(255)",
        "issue_date": (
            "ALTER TABLE certificates ADD COLUMN "
            "issue_date DATETIME"
        ),
        "credential_id": (
            "ALTER TABLE certificates ADD COLUMN "
            "credential_id VARCHAR(255)"
        ),
    }

    with engine.begin() as connection:
        for column_name, migration_sql in migrations.items():
            if column_name not in existing_columns:
                connection.execute(text(migration_sql))
                print(f"Added column: {column_name}")
            else:
                print(f"Already exists: {column_name}")

    print("Certificate Vault migration completed.")


if __name__ == "__main__":
    migrate_certificate_vault()
    