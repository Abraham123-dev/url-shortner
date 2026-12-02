"""Parameterized SQL access to URL records."""

from app.database import get_connection

def insert_url(original_url: str, short_code: str) :
    query = """
    INSERT INTO urls (original_url, short_code)
    VALUES (%s, %s) 
    RETURNING id, original_url, short_code, created_at;
"""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, (original_url, short_code))
            return cursor.fetchone()   #retrieves the row
