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


def find_original_url(short_code: str):
    query = """
          SELECT original_url FROM urls WHERE short_code = %s;
          """

    with get_connection() as connection:  #opens a DB CONNECTION
        with connection.cursor() as cursor:   #THIS SENDS THE SQL STATEMENT TO DB
            cursor.execute(query, (short_code,))
            row = cursor.fetchone()


    if row is None:
        return None

    return row[0]  # Return the original_url from the row