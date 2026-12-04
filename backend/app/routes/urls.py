from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.models.schemas import URLCreate
from app.repositories.url_repository import find_original_url
from app.services.url_service import create_short_url
from app.settings import https_required


router = APIRouter()


@router.get("/")
def read_root():
    return {"message": "Welcome to the URL shortener!"}


@router.post("/urls", status_code=201)
def create_url(payload: URLCreate, request: Request):
    saved = create_short_url(str(payload.original_url))
    url_id, original_url, short_code, created_at = saved

    return {
        "id": str(url_id),
        "original_url": original_url,
        "short_code": short_code,
        "short_url": f"{request.base_url}{short_code}",
        "created_at": created_at,
    }

@router.get("/{short_code}")
def redirect_to_original_url(short_code: str):
    original_url = find_original_url(short_code)

    if original_url is None:
        raise HTTPException(status_code=404, detail="Short URL not found")

    if https_required() and urlsplit(original_url).scheme.lower() != "https":
        raise HTTPException(
            status_code=410,
            detail="This short URL no longer points to an HTTPS destination.",
        )

    return RedirectResponse(url=original_url, status_code=302)
