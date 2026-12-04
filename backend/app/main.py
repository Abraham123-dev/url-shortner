import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.urls import router as urls_router

allowed_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

frontend_origin = os.getenv("FRONTEND_ORIGIN")
if frontend_origin:
    allowed_origins.append(frontend_origin.rstrip("/"))

app = FastAPI(telemetry={"tracing": False, "metrics": False, "logs": False})
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(urls_router)