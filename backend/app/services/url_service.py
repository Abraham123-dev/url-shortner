
import secrets #this generates random string for short code and chooses a random char from the alphabet
import string  #this generates random string for short code

def generate_short_code(length: int = 6) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))