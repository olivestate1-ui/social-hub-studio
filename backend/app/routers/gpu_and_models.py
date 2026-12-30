"""Free GPU Manager & Verified Open-Source AI Model Registry routes."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, log_audit, require_permission
from app.models import AIModel, GPUJob, GPUProvider, User
from app.services.gpu_manager import (
    configure_provider_token,
    detect_local_hardware,
    enqueue_gpu_job,
    get_provider_token_masked,
)

router = APIRouter(prefix="/api", tags=["gpu-models"])


class ProviderTokenRequest(BaseModel):
    token: str = ""


class EnqueueJobRequest(BaseModel):
    task_type: str
    model_key: str
    payload: dict = {}
    preferred_provider: str = ""


class ModelToggleRequest(BaseModel):
    enabled: bool


@router.get("/hardware")
def hardware_status(user: User = Depends(get_current_user)):
    return detect_local_hardware()


@router.get("/gpu/providers")
def list_gpu_providers(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(GPUProvider).order_by(GPUProvider.id.asc()).all()
    return {
        "providers": [
            {
                "id": p.id,
                "slug": p.slug,
                "name": p.name,
                "status": p.status,
                "gpu_model": p.gpu_model,
                "vram_gb": p.vram_gb,
                "requires_card": p.requires_card,
                "quota_label": p.quota_label,
                "quota_remaining_pct": p.quota_remaining_pct,
                "session_limit_hours": p.session_limit_hours,
                "commercial_allowed": p.commercial_allowed,
                "automation_mode": p.automation_mode,
                "storage_limit_gb": p.storage_limit_gb,
                "supported_models": p.supported_models,
                "notes": p.notes,
                "has_token": bool(p.encrypted_token),
                "masked_token": get_provider_token_masked(p),
            }
            for p in rows
        ]
    }


@router.post("/gpu/providers/{slug}/configure")
def configure_gpu_provider(
    slug: str,
    req: ProviderTokenRequest,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    try:
        p = configure_provider_token(db, slug, req.token.strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_audit(db, user.id, user.email, "configure_gpu_provider", "gpu_provider", slug, {"status": p.status})
    return {"slug": p.slug, "status": p.status, "has_token": bool(p.encrypted_token)}


@router.get("/gpu/jobs")
def list_gpu_jobs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    jobs = db.query(GPUJob).order_by(GPUJob.id.desc()).limit(100).all()
    return {
        "jobs": [
            {
                "id": j.id,
                "job_key": j.job_key,
                "task_type": j.task_type,
                "model_id": j.model_id,
                "provider_slug": j.provider_slug,
                "status": j.status,
                "progress": j.progress,
                "vram_required_gb": j.vram_required_gb,
                "payload": j.payload,
                "result": j.result,
                "has_notebook": bool(j.notebook_path and Path(j.notebook_path).exists()),
                "error_message": j.error_message,
                "retry_count": j.retry_count,
                "created_by": j.created_by,
                "created_at": j.created_at.isoformat(),
            }
            for j in jobs
        ]
    }


@router.post("/gpu/jobs")
def submit_gpu_job(
    req: EnqueueJobRequest,
    user: User = Depends(require_permission("dispatch_gpu")),
    db: Session = Depends(get_db),
):
    try:
        job = enqueue_gpu_job(
            db,
            task_type=req.task_type,
            model_key=req.model_key,
            payload=req.payload,
            created_by=user.email,
            preferred_provider=req.preferred_provider,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    log_audit(db, user.id, user.email, "enqueue_gpu_job", "gpu_job", job.job_key, {"status": job.status, "provider": job.provider_slug})
    return {
        "id": job.id,
        "job_key": job.job_key,
        "status": job.status,
        "provider_slug": job.provider_slug,
        "has_notebook": bool(job.notebook_path),
        "error_message": job.error_message,
        "result": job.result,
    }


@router.post("/gpu/jobs/{job_id}/retry")
def retry_gpu_job(
    job_id: int,
    user: User = Depends(require_permission("dispatch_gpu")),
    db: Session = Depends(get_db),
):
    j = db.query(GPUJob).filter(GPUJob.id == job_id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Job not found")
    j.retry_count += 1
    j.status = "queued"
    db.commit()
    return {"id": j.id, "status": j.status, "retry_count": j.retry_count}


@router.get("/gpu/jobs/{job_id}/notebook")
def download_job_notebook(job_id: int, db: Session = Depends(get_db)):
    j = db.query(GPUJob).filter(GPUJob.id == job_id).first()
    if not j or not j.notebook_path or not Path(j.notebook_path).exists():
        raise HTTPException(status_code=404, detail="Notebook file not found")
    return FileResponse(j.notebook_path, media_type="application/x-ipynb+json", filename=f"{j.job_key}.ipynb")


@router.get("/models")
def list_models(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(AIModel).order_by(AIModel.id.asc()).all()
    return {
        "models": [
            {
                "id": m.id,
                "model_key": m.model_key,
                "name": m.name,
                "category": m.category,
                "version": m.version,
                "repo_id": m.repo_id,
                "license_name": m.license_name,
                "commercial_permitted": m.commercial_permitted,
                "commercial_notes": m.commercial_notes,
                "min_vram_gb": m.min_vram_gb,
                "cpu_compatible": m.cpu_compatible,
                "quantization": m.quantization,
                "runtime_backend": m.runtime_backend,
                "enabled": m.enabled,
                "benchmark_summary": m.benchmark_summary,
            }
            for m in rows
        ]
    }


@router.patch("/models/{model_id}")
def toggle_model(
    model_id: int,
    req: ModelToggleRequest,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    m = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    m.enabled = req.enabled
    db.commit()
    return {"id": m.id, "enabled": m.enabled}
