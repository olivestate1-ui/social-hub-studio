"""Core Studio routes: Dashboard, Projects, Brand Kits, Properties, Media Library, Development Logs."""
from __future__ import annotations

import hashlib
import shutil
import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import UPLOADS_DIR, ZERO_COST_POLICY
from app.core.database import get_db
from app.core.security import get_current_user, log_audit, require_permission
from app.models import (
    AIModel,
    BrandKit,
    DevelopmentLogEntry,
    GPUJob,
    GPUProvider,
    MediaAsset,
    Project,
    PropertyListing,
    SocialPost,
    User,
    WorkflowDefinition,
)
from app.services.gpu_manager import detect_local_hardware
from app.services.property_indexer import scan_local_property_folders

router = APIRouter(prefix="/api", tags=["studio-core"])


class ProjectCreate(BaseModel):
    name: str
    module: str = "real-estate"
    description: str = ""
    property_id: int | None = None
    brand_kit_id: int | None = 1


class ProjectUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    timeline_state: dict[str, Any] | None = None
    canvas_state: dict[str, Any] | None = None
    storyboard_state: dict[str, Any] | None = None


class BrandKitCreate(BaseModel):
    name: str
    tagline: str
    primary_color: str = "#42562e"
    secondary_color: str = "#d4af37"
    accent_color: str = "#f5f7f0"
    font_heading: str = "Inter"
    font_body: str = "Inter"
    watermark_text: str = ""
    website: str = ""
    contact_phone: str = ""
    contact_email: str = ""


class DevLogCreate(BaseModel):
    category: str
    title: str
    status: str = "completed"
    details: dict[str, Any] = {}


@router.get("/dashboard/summary")
def dashboard_summary(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    hw = detect_local_hardware()
    providers = db.query(GPUProvider).all()
    available_gpu = [p.name for p in providers if p.status == "Available" and p.slug != "local-cpu"]
    return {
        "zero_cost_policy": ZERO_COST_POLICY,
        "hardware": hw,
        "counts": {
            "properties": db.query(PropertyListing).count(),
            "media_assets": db.query(MediaAsset).count(),
            "projects": db.query(Project).count(),
            "models_commercial": db.query(AIModel).filter(AIModel.commercial_permitted.is_(True)).count(),
            "workflows": db.query(WorkflowDefinition).count(),
            "social_posts": db.query(SocialPost).count(),
            "pending_approvals": db.query(SocialPost).filter(SocialPost.approval_status == "pending_approval").count(),
            "gpu_jobs": db.query(GPUJob).count(),
        },
        "gpu_summary": {
            "local_cpu_ready": True,
            "connected_cloud_gpus": available_gpu,
            "total_providers_tracked": len(providers),
        },
    }


@router.get("/projects")
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Project).order_by(Project.updated_at.desc()).all()
    return {
        "projects": [
            {
                "id": p.id,
                "name": p.name,
                "module": p.module,
                "description": p.description,
                "status": p.status,
                "property_id": p.property_id,
                "brand_kit_id": p.brand_kit_id,
                "timeline_state": p.timeline_state,
                "canvas_state": p.canvas_state,
                "storyboard_state": p.storyboard_state,
                "updated_at": p.updated_at.isoformat(),
            }
            for p in rows
        ]
    }


@router.post("/projects")
def create_project(
    req: ProjectCreate,
    user: User = Depends(require_permission("create_project")),
    db: Session = Depends(get_db),
):
    p = Project(
        name=req.name,
        module=req.module,
        description=req.description,
        property_id=req.property_id,
        brand_kit_id=req.brand_kit_id,
        owner_id=user.id,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    log_audit(db, user.id, user.email, "create_project", "project", str(p.id), {"name": p.name})
    return {"id": p.id, "name": p.name, "status": p.status}


@router.patch("/projects/{project_id}")
def update_project(
    project_id: int,
    req: ProjectUpdate,
    user: User = Depends(require_permission("edit_media")),
    db: Session = Depends(get_db),
):
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, val in req.model_dump(exclude_none=True).items():
        setattr(p, field, val)
    db.commit()
    db.refresh(p)
    return {"id": p.id, "updated_at": p.updated_at.isoformat(), "status": p.status}


@router.get("/brand-kits")
def list_brand_kits(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    kits = db.query(BrandKit).order_by(BrandKit.id.asc()).all()
    return {
        "brand_kits": [
            {
                "id": b.id,
                "name": b.name,
                "tagline": b.tagline,
                "primary_color": b.primary_color,
                "secondary_color": b.secondary_color,
                "accent_color": b.accent_color,
                "font_heading": b.font_heading,
                "font_body": b.font_body,
                "watermark_text": b.watermark_text,
                "website": b.website,
                "contact_phone": b.contact_phone,
                "contact_email": b.contact_email,
                "social_handles": b.social_handles,
                "is_default": b.is_default,
            }
            for b in kits
        ]
    }


@router.post("/brand-kits")
def create_brand_kit(
    req: BrandKitCreate,
    user: User = Depends(require_permission("manage_brand_kit")),
    db: Session = Depends(get_db),
):
    b = BrandKit(**req.model_dump())
    db.add(b)
    db.commit()
    db.refresh(b)
    return {"id": b.id, "name": b.name}


@router.patch("/brand-kits/{kit_id}")
def update_brand_kit(
    kit_id: int,
    req: BrandKitCreate,
    user: User = Depends(require_permission("manage_brand_kit")),
    db: Session = Depends(get_db),
):
    b = db.query(BrandKit).filter(BrandKit.id == kit_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Brand kit not found")
    for k, v in req.model_dump().items():
        setattr(b, k, v)
    db.commit()
    return {"ok": True, "id": b.id}


@router.get("/properties")
def list_properties(
    sector: str = "",
    search: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(PropertyListing)
    if sector:
        q = q.filter(PropertyListing.sector.ilike(f"%{sector}%"))
    if search:
        q = q.filter(PropertyListing.title.ilike(f"%{search}%"))
    props = q.order_by(PropertyListing.id.asc()).all()
    results = []
    for p in props:
        assets = db.query(MediaAsset).filter(MediaAsset.property_id == p.id).all()
        results.append(
            {
                "id": p.id,
                "external_id": p.external_id,
                "title": p.title,
                "sector": p.sector,
                "society": p.society,
                "property_type": p.property_type,
                "listing_type": p.listing_type,
                "bhk": p.bhk,
                "floor": p.floor,
                "furnishing": p.furnishing,
                "price_display": p.price_display,
                "size_sqft": p.size_sqft,
                "availability": p.availability,
                "amenities": p.amenities,
                "verified_description": p.verified_description,
                "reality_lock_enabled": p.reality_lock_enabled,
                "asset_count": len(assets),
                "preview_asset_id": assets[0].id if assets else None,
                "assets": [
                    {
                        "id": a.id,
                        "title": a.title,
                        "media_type": a.media_type,
                        "category": a.category,
                        "width": a.width,
                        "height": a.height,
                        "file_size_bytes": a.file_size_bytes,
                    }
                    for a in assets[:20]
                ],
            }
        )
    return {"properties": results}


@router.post("/properties/rescan")
def rescan_properties(
    user: User = Depends(require_permission("create_project")),
    db: Session = Depends(get_db),
):
    summary = scan_local_property_folders(db)
    log_audit(db, user.id, user.email, "rescan_properties", "property", "desktop", summary)
    return summary


@router.get("/media")
def list_media(
    media_type: str = "",
    category: str = "",
    property_id: int | None = None,
    limit: int = 120,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(MediaAsset)
    if media_type:
        q = q.filter(MediaAsset.media_type == media_type)
    if category:
        q = q.filter(MediaAsset.category == category)
    if property_id is not None:
        q = q.filter(MediaAsset.property_id == property_id)
    rows = q.order_by(MediaAsset.id.desc()).limit(min(limit, 300)).all()
    return {
        "assets": [
            {
                "id": a.id,
                "title": a.title,
                "media_type": a.media_type,
                "category": a.category,
                "mime_type": a.mime_type,
                "width": a.width,
                "height": a.height,
                "duration_sec": a.duration_sec,
                "file_size_bytes": a.file_size_bytes,
                "is_ai_generated": a.is_ai_generated,
                "is_virtual_staging": a.is_virtual_staging,
                "reality_lock_score": a.reality_lock_score,
                "reality_lock_passed": a.reality_lock_passed,
                "property_id": a.property_id,
                "meta": a.meta,
                "created_at": a.created_at.isoformat(),
            }
            for a in rows
        ]
    }


@router.post("/media/upload")
async def upload_media(
    file: UploadFile = File(...),
    category: str = Form("property"),
    property_id: int | None = Form(None),
    user: User = Depends(require_permission("edit_media")),
    db: Session = Depends(get_db),
):
    ext = Path(file.filename or "upload.bin").suffix.lower()
    dest = UPLOADS_DIR / f"{uuid.uuid4().hex[:12]}{ext}"
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    media_type = "image"
    if ext in (".mp4", ".mov", ".webm", ".mkv"):
        media_type = "video"
    elif ext in (".mp3", ".wav", ".aac", ".ogg"):
        media_type = "audio"

    w, h = 0, 0
    if media_type == "image":
        try:
            with Image.open(dest) as im:
                w, h = im.size
        except Exception:
            pass

    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    asset = MediaAsset(
        title=file.filename or dest.name,
        media_type=media_type,
        category=category,
        file_path=str(dest),
        mime_type=file.content_type or "application/octet-stream",
        width=w,
        height=h,
        file_size_bytes=dest.stat().st_size,
        sha256=sha,
        property_id=property_id,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return {"id": asset.id, "title": asset.title, "media_type": asset.media_type}


@router.get("/media/{asset_id}/file")
def serve_media_file(asset_id: int, db: Session = Depends(get_db)):
    asset = db.query(MediaAsset).filter(MediaAsset.id == asset_id).first()
    if not asset or not Path(asset.file_path).exists():
        raise HTTPException(status_code=404, detail="Media file not found")
    return FileResponse(asset.file_path, media_type=asset.mime_type or "application/octet-stream")


@router.get("/dev-logs")
def list_dev_logs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(DevelopmentLogEntry).order_by(DevelopmentLogEntry.id.desc()).all()
    return {
        "entries": [
            {
                "id": r.id,
                "category": r.category,
                "title": r.title,
                "status": r.status,
                "details": r.details,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.post("/dev-logs")
def add_dev_log(
    req: DevLogCreate,
    user: User = Depends(require_permission("create_project")),
    db: Session = Depends(get_db),
):
    row = DevelopmentLogEntry(**req.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id}
