"""FastAPI application factory for Paytm Bahi-Sakshi."""

from __future__ import annotations

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from urllib.parse import quote
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import BASE_DIR, settings
from backend.app.db import get_connection, init_db
from backend.app.dossier.permits import SESSION_COOKIE
from backend.app.ledger.service import reset_and_seed_demo
from backend.app.routers.api import router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db(settings.db_path)
    conn = get_connection(settings.db_path)
    try:
        existing = conn.execute("SELECT COUNT(*) AS c FROM merchants").fetchone()["c"]
        if existing == 0:
            reset_and_seed_demo(conn)
    finally:
        conn.close()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5174",
            "http://localhost:5176",
            "http://127.0.0.1:5176",
        ],
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )
    app.include_router(router)
    dist = BASE_DIR / "frontend" / "dist"
    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    def workspace():
        if (dist / "index.html").is_file():
            return FileResponse(dist / "index.html", headers={"Cache-Control":"no-store"})
        return RedirectResponse("/docs")

    @app.get("/bahi-mark.svg", include_in_schema=False)
    def brand_mark():
        return FileResponse(BASE_DIR / "frontend/public/bahi-mark.svg", media_type="image/svg+xml")

    @app.get("/counterfoil/{entry_id}/verify", include_in_schema=False)
    def verification_portal(entry_id: str, request: Request):
        if (dist / "index.html").is_file() and (dist / "assets").is_dir():
            return FileResponse(dist / "index.html", headers={"Cache-Control":"no-store"})
        return RedirectResponse(f"/api/v1/counterfoil/{quote(entry_id, safe='')}/verify?{request.url.query}")

    @app.middleware("http")
    async def private_cache_control(request: Request, call_next):
        result = await call_next(request)
        if request.url.path.startswith("/api/"):
            result.headers["Cache-Control"] = "no-store"
        if not request.cookies.get(SESSION_COOKIE):
            result.set_cookie(
                SESSION_COOKIE,
                uuid.uuid4().hex,
                httponly=True,
                samesite="strict",
                path="/api/v1",
            )
        return result
    return app


app = create_app()
