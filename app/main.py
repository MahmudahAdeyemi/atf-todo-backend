"""App entry point.

Run locally:   alembic upgrade head   then   uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, items, lists
from app.core.config import get_settings
from app.core.error_handlers import register_exception_handlers

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Safety check: never run on a real database with the placeholder secret.
    if settings.jwt_secret == "change-me-in-.env" and not settings.database_url.startswith("sqlite"):
        raise RuntimeError("Set JWT_SECRET before running with a production database.")
    # Tables are created and updated by Alembic migrations, not here.
    yield


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,  # we use a Bearer token, not cookies
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    register_exception_handlers(app)

    @app.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    app.include_router(auth.router)
    app.include_router(lists.router)
    app.include_router(items.router)
    return app


app = create_app()
