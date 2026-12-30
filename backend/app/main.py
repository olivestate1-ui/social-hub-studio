"""Olive AI Studio — FastAPI Application Entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.core.config import ZERO_COST_POLICY
from app.core.database import Base, SessionLocal, engine
from app.routers import assistant, auth, automation_social, gateway, gpu_and_models, processing, social_hub, studio
from app.seed import seed_database


def _ensure_sqlite_migrations():
    migrations: dict[str, list[tuple[str, str]]] = {
        "users": [
            ("preferred_language", "VARCHAR(20) NOT NULL DEFAULT 'hinglish'"),
        ],
        "audit_logs": [
            ("brand_id", "INTEGER"),
        ],
        "projects": [
            ("brand_id", "INTEGER DEFAULT 1"),
        ],
        "media_assets": [
            ("brand_id", "INTEGER DEFAULT 1"),
            ("folder", "VARCHAR(120) DEFAULT 'General'"),
            ("tags", "JSON DEFAULT '[]'"),
            ("product_name", "VARCHAR(140) DEFAULT ''"),
            ("occasion", "VARCHAR(120) DEFAULT ''"),
            ("campaign_name", "VARCHAR(140) DEFAULT ''"),
            ("is_original", "BOOLEAN NOT NULL DEFAULT 1"),
            ("parent_asset_id", "INTEGER"),
        ],
        "social_posts": [
            ("brand_id", "INTEGER DEFAULT 1"),
            ("campaign_id", "INTEGER"),
            ("timezone", "VARCHAR(80) DEFAULT 'Asia/Kolkata'"),
            ("workflow_state", "VARCHAR(40) DEFAULT 'Draft'"),
            ("utm_params", "JSON DEFAULT '{}'"),
            ("tags_meta", "JSON DEFAULT '{}'"),
            ("created_by", "VARCHAR(180) DEFAULT ''"),
        ],
        "social_accounts": [
            ("discovered_targets", "JSON DEFAULT '[]'"),
        ],
    }
    with engine.connect() as conn:
        for table, cols_to_add in migrations.items():
            existing = {row[1] for row in conn.execute(text(f"PRAGMA table_info({table})")).fetchall()}
            if not existing:
                continue
            for col_name, col_def in cols_to_add:
                if col_name not in existing:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def}"))
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_migrations()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Olive AI Studio API",
    version="1.0.0",
    description="Zero-cost, real-estate-first AI Creative Studio for Olive Estate Gurgaon.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(studio.router)
app.include_router(processing.router)
app.include_router(gpu_and_models.router)
app.include_router(automation_social.router)
app.include_router(assistant.router)
app.include_router(gateway.router)
app.include_router(social_hub.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "olive-ai-studio", "zero_cost_policy": ZERO_COST_POLICY}


_FRONTEND_OUT = Path(__file__).resolve().parents[2] / "frontend" / "out"
if _FRONTEND_OUT.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_OUT), html=True), name="olive_frontend")
