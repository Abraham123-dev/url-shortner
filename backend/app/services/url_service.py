
import secrets #this generates random selection for short code and chooses a random char from the alphabet
import string  #this generates random string for short code


from psycopg.errors import UniqueViolation
from app.repositories.url_repository import insert_url as save_url 

MAX_CODE_ATTEMPTS = 5


# function to generate a random short code 
def generate_short_code(length: int = 8) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def create_short_url(original_url: str):
    for attempt in range(MAX_CODE_ATTEMPTS):
        short_code = generate_short_code()


        try:
            return save_url(original_url, short_code)
        except UniqueViolation as error:
            if error.diag.constraint_name != "urls_short_code_key":
                raise

            if attempt == MAX_CODE_ATTEMPTS - 1:
                raise RuntimeError(
                    f"Failed to generate a unique short code after {MAX_CODE_ATTEMPTS} attempts."
                ) from error