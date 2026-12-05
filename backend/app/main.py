from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import Base, engine, get_db
from app.models.project import Project  # noqa: F401
from app.models.schema_version import SchemaVersion  # noqa: F401
from app.models.user import User  # noqa: F401
from app.routers import auth, projects, schemas

if engine is not None:
    Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,https://frontend-chi-sable-37.vercel.app/
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(schemas.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Return service health status and current environment."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.environment,
    }


@app.get("/health/db", tags=["Health"])
def database_health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    """Verify the database connection by running a lightweight query."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database connection failed: {exc}")
