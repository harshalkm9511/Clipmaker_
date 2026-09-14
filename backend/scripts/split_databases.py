"""Copy owned tables from the legacy shared database into service databases."""

import os
from sqlalchemy import create_engine, MetaData, select


TABLE_GROUPS = {
    "IDENTITY_DATABASE_URL": ["users"],
    "WORKSPACE_DATABASE_URL": ["projects", "videos"],
    "PROCESSING_DATABASE_URL": ["processing_jobs"],
    "MEDIA_INTELLIGENCE_DATABASE_URL": [
        "transcripts",
        "transcript_segments",
        "transcript_words",
    ],
    "RENDERING_DATABASE_URL": ["clips"],
}


def _copy_table(source, source_metadata, target, target_metadata, table_name: str) -> int:
    source_table = source_metadata.tables[table_name]
    target_table = target_metadata.tables[table_name]
    primary_key = list(target_table.primary_key.columns)[0]
    existing_ids = {
        row[0] for row in target.execute(select(primary_key)).all()
    }
    rows = [
        dict(row)
        for row in source.execute(select(source_table)).mappings().all()
        if row[primary_key.name] not in existing_ids
    ]
    if rows:
        target.execute(target_table.insert(), rows)
    return len(rows)


def copy_owned_tables(source_url: str, target_urls: dict[str, str]) -> dict[str, int]:
    source_engine = create_engine(source_url)
    source_metadata = MetaData()
    source_metadata.reflect(bind=source_engine)
    copied = {}
    try:
        for env_name, table_names in TABLE_GROUPS.items():
            target_engine = create_engine(target_urls[env_name])
            target_metadata = MetaData()
            target_metadata.reflect(bind=target_engine)
            try:
                with source_engine.connect() as source_connection, target_engine.begin() as target_connection:
                    for table_name in table_names:
                        copied[table_name] = _copy_table(
                            source_connection,
                            source_metadata,
                            target_connection,
                            target_metadata,
                            table_name,
                        )
            finally:
                target_engine.dispose()
    finally:
        source_engine.dispose()
    return copied


def main() -> None:
    source_url = os.environ.get("SOURCE_DATABASE_URL")
    if not source_url:
        raise SystemExit("SOURCE_DATABASE_URL is required")
    target_urls = {name: os.environ.get(name) for name in TABLE_GROUPS}
    missing = [name for name, value in target_urls.items() if not value]
    if missing:
        raise SystemExit(f"Missing target database URLs: {', '.join(missing)}")
    copied = copy_owned_tables(source_url, target_urls)
    for table_name, count in copied.items():
        print(f"{table_name}: copied {count} rows")


if __name__ == "__main__":
    main()
