"""API request and response models."""

from pydantic import BaseModel, HttpUrl, field_validator

from app.settings import https_required


class URLCreate(BaseModel):
    original_url: HttpUrl

    @field_validator("original_url")
    @classmethod
    def require_https_outside_development(cls, value: HttpUrl) -> HttpUrl:
        if https_required() and value.scheme != "https":
            raise ValueError("Only HTTPS URLs are allowed outside development.")
        return value
