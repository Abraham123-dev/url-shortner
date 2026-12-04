import os


def https_required() -> bool:
    return os.getenv("APP_ENV", "production").strip().lower() != "development"
