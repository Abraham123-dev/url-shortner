# a small script to initialize the db schema

from pathlib import Path

from app.database import get_connection

schema_path = Path(__file__).with_name("schema.sql")
schema_sql = schema_path.read_text(encoding="utf-8")

with get_connection() as connection:
    connection.execute(schema_sql)

print("Database schema applied.")