"""Universal Multi-AI Gateway Router: Providers, Discovery, Intelligent Selection, Collaboration & Custom Plugins."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, log_audit, require_permission
from app.models import UniversalProvider, User
from app.services.universal_gateway import (
    configure_universal_provider,
    discover_provider_models,
    register_custom_provider,
    run_collaborative_task,
    select_best_universal_model,
)

router = APIRouter(prefix="/api/gateway", tags=["universal-ai-gateway"])


class ProviderConfigReq(BaseModel):
    api_key: str = ""
    base_url: str = ""
    default_model: str = ""
    account_id: str = ""
    permissions: dict[str, bool] | None = None


class CustomProviderReq(BaseModel):
    name: str
    vendor: str = "Custom"
    adapter_type: str = "openai_compat"  # openai_compat, ollama, mcp_http
    base_url: str
    default_model: str
    capabilities: list[str] = ["text"]
    api_key: str = ""
    requires_card: bool = False


class CollaborateReq(BaseModel):
    prompt: str
    task_type: str = "text"
    provider_slugs: list[str] = []


@router.get("/providers")
def list_universal_providers(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(UniversalProvider).order_by(UniversalProvider.requires_card.asc(), UniversalProvider.priority_score.desc()).all()
    return {
        "providers": [
            {
                "id": p.id,
                "slug": p.slug,
                "name": p.name,
                "vendor": p.vendor,
                "adapter_type": p.adapter_type,
                "protocol": p.protocol,
                "capabilities": p.capabilities,
                "status": p.status,
                "requires_card": p.requires_card,
                "commercial_permitted": p.commercial_permitted,
                "free_quota_summary": p.free_quota_summary,
                "base_url": p.base_url,
                "default_model": p.default_model,
                "discovered_models": p.discovered_models,
                "has_api_key": bool(p.encrypted_api_key),
                "permissions": p.permissions,
                "priority_score": p.priority_score,
                "avg_latency_ms": p.avg_latency_ms,
                "success_count": p.success_count,
                "failure_count": p.failure_count,
                "notes": p.notes,
                "last_error": p.last_error,
                "is_custom": p.is_custom,
            }
            for p in rows
        ]
    }


@router.post("/providers/{slug}/configure")
def configure_provider(
    slug: str,
    req: ProviderConfigReq,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    try:
        p = configure_universal_provider(db, slug, req.api_key, req.base_url, req.default_model, req.account_id, req.permissions)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_audit(db, user.id, user.email, "configure_universal_provider", "universal_provider", slug)
    return {"slug": p.slug, "status": p.status, "default_model": p.default_model}


@router.post("/providers/custom")
def add_custom_provider(
    req: CustomProviderReq,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    try:
        p = register_custom_provider(
            db, req.name, req.vendor, req.adapter_type, req.base_url, req.default_model, req.capabilities, req.api_key, req.requires_card
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_audit(db, user.id, user.email, "add_custom_provider", "universal_provider", p.slug)
    return {"id": p.id, "slug": p.slug, "status": p.status}


@router.post("/providers/{slug}/discover")
async def discover_models(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return await discover_provider_models(db, slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/select")
def intelligent_select(
    task_type: str = "text",
    commercial_only: bool = True,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return select_best_universal_model(db, task_type=task_type, commercial_only=commercial_only)


@router.post("/collaborate")
async def multi_model_collaborate(
    req: CollaborateReq,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await run_collaborative_task(db, req.prompt, req.task_type, req.provider_slugs or None)
