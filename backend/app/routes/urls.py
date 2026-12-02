from fastapi import APIRouter, Request
from app.models.schemas import URLCreate
from app.services.url_service import create_short_url

router = APIRouter()


@router.get("/")
def read_root():
    return {"message": "Welcome to the URL shortener!"}

@router.post("/urls", status_code=201)
def create_url(payload: URLCreate, request: Request):
    saved = create_short_url(str(payload.original_url))
    url_id, original_url, short_code, created_at = saved

    return{
        "id": str(url_id),
        "original_url": original_url,
        "short_code": short_code,
        "short_url": f"{request.base_url}{short_code}",
        "created_at": created_at,
    }