"""API request and response models."""

#defining my pydantic models for req and res API
#basemodel is a class that provides data validation and serialization for API requests and responses
from pydantic import BaseModel, HttpUrl

class URLCreate(BaseModel):
    original_url: HttpUrl  # validate that the input is a valid URL