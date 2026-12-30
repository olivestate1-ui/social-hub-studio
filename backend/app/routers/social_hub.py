"""Multi-Brand Social Hub API Router (Olive Estate, GoOlivo, Unlimited Brands)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import urllib.parse
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Request, Response, UploadFile
from fastapi.responses import PlainTextResponse, RedirectResponse
from PIL import Image
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import UPLOADS_DIR
from app.core.database import get_db
from app.core.security import encrypt_secret, get_current_user, log_audit, require_permission
from app.models import (
    AnalyticsSnapshot,
    AssetLicense,
    AuditLog,
    Brand,
    BrandMembership,
    Campaign,
    InboxMessage,
    InboxThread,
    MediaAsset,
    MediaVariant,
    OAuthAppConfig,
    OAuthConnection,
    PostApproval,
    PostTarget,
    PublishJob,
    SocialAccount,
    SocialPost,
    User,
    VideoProject,
    VideoVersion,
)
from app.services.media_engine import probe_video_info, render_social_hub_video
from app.services.social_adapters import (
    PROVIDER_GROUP_LABELS,
    PROVIDER_REGISTRY,
    ensure_fresh_account_token,
    exchange_oauth_code,
    get_adapter,
    resolve_app_credentials,
    save_app_credentials,
    serialize_provider_registry,
)

router = APIRouter(prefix="/api/hub", tags=["social-hub"])

HUB_ROLES = ["Owner", "Admin", "Editor", "Creator", "Approver", "Viewer"]

PLATFORM_RULES: dict[str, dict[str, Any]] = {
    "Instagram": {"char_limit": 2200, "aspects": ["9:16", "4:5", "1:1"], "supports_video": True, "supports_image": True},
    "Facebook": {"char_limit": 63206, "aspects": ["9:16", "1:1", "4:5", "16:9"], "supports_video": True, "supports_image": True},
    "Threads": {"char_limit": 500, "aspects": ["9:16", "4:5", "1:1", "16:9"], "supports_video": True, "supports_image": True},
    "YouTube": {"char_limit": 5000, "aspects": ["9:16", "16:9"], "supports_video": True, "supports_image": False},
    "Pinterest": {"char_limit": 500, "aspects": ["9:16", "2:3", "1:1"], "supports_video": True, "supports_image": True},
    "X": {"char_limit": 280, "aspects": ["16:9", "1:1", "9:16"], "supports_video": True, "supports_image": True},
    "TikTok": {"char_limit": 2200, "aspects": ["9:16"], "supports_video": True, "supports_image": False},
    "LinkedIn": {"char_limit": 3000, "aspects": ["16:9", "1:1", "4:5", "9:16"], "supports_video": True, "supports_image": True},
    "Google Business Profile": {"char_limit": 1500, "aspects": ["4:3", "1:1", "16:9"], "supports_video": False, "supports_image": True},
}


def _slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return s or f"brand-{uuid.uuid4().hex[:6]}"


def _require_brand(db: Session, brand_id: int) -> Brand:
    b = db.query(Brand).filter(Brand.id == brand_id).first()
    if not b:
        raise HTTPException(status_code=404, detail=f"Brand #{brand_id} not found")
    return b


def _check_brand_role(db: Session, user: User, brand_id: int, allowed_hub_roles: set[str] | None = None) -> str:
    """Enforce brand-scoped role isolation while honoring Super Admin / Admin bootstrap."""
    membership = (
        db.query(BrandMembership)
        .filter(BrandMembership.brand_id == brand_id, BrandMembership.user_id == user.id)
        .first()
    )
    if membership:
        role = membership.role
    elif user.role in ("Super Admin", "Admin"):
        role = "Owner"
    else:
        raise HTTPException(status_code=403, detail=f"User has no membership access to Brand #{brand_id}")

    if allowed_hub_roles and role not in allowed_hub_roles:
        raise HTTPException(status_code=403, detail=f"Brand role '{role}' cannot perform this action")
    return role


def _serialize_brand(b: Brand) -> dict[str, Any]:
    return {
        "id": b.id,
        "slug": b.slug,
        "name": b.name,
        "tagline": b.tagline,
        "logo_url": b.logo_url,
        "primary_color": b.primary_color,
        "secondary_color": b.secondary_color,
        "accent_color": b.accent_color,
        "website": b.website,
        "timezone": b.timezone,
        "cta_text": b.cta_text,
        "brand_voice": b.brand_voice,
        "watermark_text": b.watermark_text,
        "is_archived": b.is_archived,
        "publishing_paused": b.publishing_paused,
        "require_approval": b.require_approval,
        "created_at": b.created_at.isoformat(),
    }


# ---------------- Mode & Hub Overview ----------------

@router.get("/mode")
def hub_mode(db: Session = Depends(get_db)):
    live_conns = db.query(OAuthConnection).filter(OAuthConnection.status == "connected").count()
    return {
        "mode": "hybrid" if live_conns > 0 else "demo",
        "mode_label": (
            f"Demo + {live_conns} Live OAuth Connection(s) Ready (Live requires explicit Live publish)"
            if live_conns > 0
            else "Demo Mode — files and actions are local; nothing is published"
        ),
        "live_mode_available": live_conns > 0,
        "disclaimers": [
            "Data does not automatically sync across devices in local mode.",
            "Background publishing does not continue when the browser/local server is closed.",
            "Real publishing requires official OAuth consent and provider app permissions/approvals.",
        ],
    }


# ---------------- Brands (Unlimited Workspaces) ----------------

class BrandCreateReq(BaseModel):
    name: str = Field(min_length=2, max_length=140)
    tagline: str = ""
    logo_url: str = ""
    primary_color: str = "#42562e"
    secondary_color: str = "#d4af37"
    accent_color: str = "#f5f7f0"
    website: str = ""
    timezone: str = "Asia/Kolkata"
    cta_text: str = ""
    brand_voice: str = ""
    watermark_text: str = ""
    require_approval: bool = True


class BrandUpdateReq(BaseModel):
    name: str | None = None
    tagline: str | None = None
    logo_url: str | None = None
    primary_color: str | None = None
    secondary_color: str | None = None
    accent_color: str | None = None
    website: str | None = None
    timezone: str | None = None
    cta_text: str | None = None
    brand_voice: str | None = None
    watermark_text: str | None = None
    require_approval: bool | None = None
    publishing_paused: bool | None = None


@router.get("/brands")
def list_brands(include_archived: bool = False, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(Brand)
    if not include_archived:
        q = q.filter(Brand.is_archived.is_(False))
    brands = q.order_by(Brand.id.asc()).all()
    if user.role not in ("Super Admin", "Admin"):
        allowed_ids = {
            m.brand_id
            for m in db.query(BrandMembership).filter(BrandMembership.user_id == user.id).all()
        }
        brands = [b for b in brands if b.id in allowed_ids]
    return {"brands": [_serialize_brand(b) for b in brands]}


@router.post("/brands")
def create_brand(req: BrandCreateReq, user: User = Depends(require_permission("manage_brand_kit")), db: Session = Depends(get_db)):
    base_slug = _slugify(req.name)
    slug = base_slug
    idx = 2
    while db.query(Brand).filter(Brand.slug == slug).first():
        slug = f"{base_slug}-{idx}"
        idx += 1

    b = Brand(
        slug=slug,
        name=req.name.strip(),
        tagline=req.tagline.strip(),
        logo_url=req.logo_url.strip(),
        primary_color=req.primary_color,
        secondary_color=req.secondary_color,
        accent_color=req.accent_color,
        website=req.website.strip(),
        timezone=req.timezone or "Asia/Kolkata",
        cta_text=req.cta_text.strip(),
        brand_voice=req.brand_voice.strip(),
        watermark_text=req.watermark_text.strip() or req.name.strip().upper(),
        require_approval=req.require_approval,
    )
    db.add(b)
    db.commit()
    db.refresh(b)

    # Grant creator Owner membership
    db.add(BrandMembership(brand_id=b.id, user_id=user.id, role="Owner"))
    db.commit()
    log_audit(db, user.id, user.email, "create_brand", "brand", str(b.id), {"name": b.name}, brand_id=b.id)
    return {"brand": _serialize_brand(b)}


@router.patch("/brands/{brand_id}")
def update_brand(brand_id: int, req: BrandUpdateReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    for k, v in req.model_dump(exclude_none=True).items():
        setattr(b, k, v)
    db.commit()
    db.refresh(b)
    log_audit(db, user.id, user.email, "update_brand", "brand", str(b.id), req.model_dump(exclude_none=True), brand_id=b.id)
    return {"brand": _serialize_brand(b)}


@router.post("/brands/{brand_id}/archive")
def archive_brand(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    b.is_archived = True
    db.commit()
    log_audit(db, user.id, user.email, "archive_brand", "brand", str(b.id), brand_id=b.id)
    return {"ok": True, "is_archived": True}


@router.post("/brands/{brand_id}/restore")
def restore_brand(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    b.is_archived = False
    db.commit()
    log_audit(db, user.id, user.email, "restore_brand", "brand", str(b.id), brand_id=b.id)
    return {"ok": True, "is_archived": False}


@router.post("/brands/{brand_id}/pause-publishing")
def toggle_pause_publishing(brand_id: int, paused: bool = True, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    b.publishing_paused = paused
    db.commit()
    log_audit(db, user.id, user.email, "pause_publishing", "brand", str(b.id), {"paused": paused}, brand_id=b.id)
    return {"ok": True, "publishing_paused": b.publishing_paused}


# ---------------- Brand Team Memberships ----------------

class MemberUpsertReq(BaseModel):
    user_id: int
    role: str


@router.get("/brands/{brand_id}/members")
def list_brand_members(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    members = db.query(BrandMembership).filter(BrandMembership.brand_id == brand_id).all()
    users_by_id = {u.id: u for u in db.query(User).all()}
    return {
        "roles": HUB_ROLES,
        "members": [
            {
                "id": m.id,
                "brand_id": m.brand_id,
                "user_id": m.user_id,
                "name": users_by_id[m.user_id].name if m.user_id in users_by_id else "Unknown",
                "email": users_by_id[m.user_id].email if m.user_id in users_by_id else "",
                "role": m.role,
            }
            for m in members
        ],
    }


@router.post("/brands/{brand_id}/members")
def upsert_brand_member(brand_id: int, req: MemberUpsertReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    if req.role not in HUB_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid brand role. Allowed: {HUB_ROLES}")
    target = db.query(User).filter(User.id == req.user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    m = db.query(BrandMembership).filter(BrandMembership.brand_id == brand_id, BrandMembership.user_id == req.user_id).first()
    if m:
        m.role = req.role
    else:
        m = BrandMembership(brand_id=brand_id, user_id=req.user_id, role=req.role)
        db.add(m)
    db.commit()
    log_audit(db, user.id, user.email, "update_brand_member", "membership", str(req.user_id), {"role": req.role}, brand_id=brand_id)
    return {"ok": True, "user_id": req.user_id, "role": req.role}


# ---------------- Brand Dashboard ----------------

@router.get("/brands/{brand_id}/dashboard")
def brand_dashboard(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    return {
        "brand": _serialize_brand(b),
        "counts": {
            "media_assets": db.query(MediaAsset).filter(MediaAsset.brand_id == brand_id).count(),
            "licensed_assets": db.query(AssetLicense).filter(AssetLicense.brand_id == brand_id, AssetLicense.rights_status == "verified").count(),
            "video_projects": db.query(VideoProject).filter(VideoProject.brand_id == brand_id).count(),
            "posts_total": db.query(SocialPost).filter(SocialPost.brand_id == brand_id).count(),
            "pending_approvals": db.query(SocialPost).filter(SocialPost.brand_id == brand_id, SocialPost.workflow_state == "In Review").count(),
            "demo_scheduled": db.query(PublishJob).filter(PublishJob.brand_id == brand_id, PublishJob.status == "demo_scheduled").count(),
            "campaigns": db.query(Campaign).filter(Campaign.brand_id == brand_id).count(),
            "social_accounts": db.query(SocialAccount).filter(SocialAccount.brand_id == brand_id).count(),
            "unread_inbox": db.query(InboxThread).filter(InboxThread.brand_id == brand_id, InboxThread.status == "unread").count(),
        },
    }


# ---------------- Media Library + Rights & Licenses ----------------

def _compute_rights_status(lic: AssetLicense | None) -> str:
    if not lic or not lic.rights_confirmed or not lic.commercial_use or not lic.editing_permitted:
        return "missing"
    if lic.license_expiry:
        exp = lic.license_expiry if lic.license_expiry.tzinfo else lic.license_expiry.replace(tzinfo=timezone.utc)
        if exp < datetime.now(timezone.utc):
            return "expired"
    return "verified"


@router.get("/brands/{brand_id}/media")
def list_brand_media(
    brand_id: int,
    search: str = "",
    folder: str = "",
    media_type: str = "",
    rights_status: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    q = db.query(MediaAsset).filter(MediaAsset.brand_id == brand_id)
    if media_type:
        q = q.filter(MediaAsset.media_type == media_type)
    if folder:
        q = q.filter(MediaAsset.folder == folder)
    if search:
        q = q.filter(MediaAsset.title.ilike(f"%{search}%"))
    assets = q.order_by(MediaAsset.id.desc()).limit(200).all()
    licenses_by_asset = {
        lic.media_asset_id: lic
        for lic in db.query(AssetLicense).filter(AssetLicense.brand_id == brand_id).all()
    }

    rows = []
    for a in assets:
        lic = licenses_by_asset.get(a.id)
        r_status = _compute_rights_status(lic)
        if rights_status and r_status != rights_status:
            continue
        rows.append({
            "id": a.id,
            "brand_id": a.brand_id,
            "title": a.title,
            "media_type": a.media_type,
            "category": a.category,
            "folder": a.folder or "General",
            "tags": a.tags or [],
            "product_name": a.product_name or "",
            "occasion": a.occasion or "",
            "campaign_name": a.campaign_name or "",
            "mime_type": a.mime_type,
            "width": a.width,
            "height": a.height,
            "duration_sec": a.duration_sec,
            "file_size_bytes": a.file_size_bytes,
            "is_original": a.is_original,
            "parent_asset_id": a.parent_asset_id,
            "rights_status": r_status,
            "license": {
                "source_url": lic.source_url,
                "creator_source": lic.creator_source,
                "commercial_use": lic.commercial_use,
                "editing_permitted": lic.editing_permitted,
                "license_expiry": lic.license_expiry.isoformat() if lic and lic.license_expiry else None,
                "rights_confirmed": lic.rights_confirmed,
                "notes": lic.notes,
            } if lic else None,
            "created_at": a.created_at.isoformat(),
        })
    return {"assets": rows}


@router.post("/brands/{brand_id}/media/upload")
async def upload_brand_media(
    brand_id: int,
    file: UploadFile = File(...),
    title: str = Form(""),
    folder: str = Form("General"),
    tags: str = Form(""),
    product_name: str = Form(""),
    occasion: str = Form(""),
    campaign_name: str = Form(""),
    source_url: str = Form(""),
    creator_source: str = Form(""),
    commercial_use: bool = Form(False),
    editing_permitted: bool = Form(False),
    license_expiry: str = Form(""),
    license_notes: str = Form(""),
    rights_confirmed: bool = Form(False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Creator"})

    if not rights_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Rights confirmation required: 'I confirm that I have the right to edit and publish this asset.'",
        )
    if "pinterest.com" in source_url.lower() and not (commercial_use and editing_permitted):
        raise HTTPException(
            status_code=400,
            detail="Third-party Pinterest media is blocked unless valid commercial & editing permissions are explicitly recorded.",
        )

    ext = Path(file.filename or "upload.mp4").suffix.lower() or ".bin"
    dest = UPLOADS_DIR / f"b{brand_id}_{uuid.uuid4().hex[:12]}{ext}"
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    media_type = "image"
    if ext in (".mp4", ".mov", ".webm", ".mkv"):
        media_type = "video"
    elif ext in (".mp3", ".wav", ".aac", ".ogg"):
        media_type = "audio"

    w, h, dur = 0, 0, 0.0
    if media_type == "image":
        try:
            with Image.open(dest) as im:
                w, h = im.size
        except Exception:
            pass
    elif media_type == "video":
        info = probe_video_info(str(dest))
        w, h, dur = info["width"], info["height"], info["duration_sec"]

    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    parsed_tags = [t.strip() for t in tags.split(",") if t.strip()]
    asset = MediaAsset(
        brand_id=brand_id,
        title=title.strip() or (file.filename or dest.name),
        media_type=media_type,
        category="original",
        folder=folder.strip() or "General",
        tags=parsed_tags,
        product_name=product_name.strip(),
        occasion=occasion.strip(),
        campaign_name=campaign_name.strip(),
        file_path=str(dest),
        mime_type=file.content_type or ("video/mp4" if media_type == "video" else "application/octet-stream"),
        width=w,
        height=h,
        duration_sec=dur,
        file_size_bytes=dest.stat().st_size,
        sha256=sha,
        is_original=True,
    )
    db.add(asset)
    db.flush()

    exp_dt = None
    if license_expiry.strip():
        try:
            exp_dt = datetime.fromisoformat(license_expiry.strip())
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid license_expiry ISO date format.")

    lic = AssetLicense(
        brand_id=brand_id,
        media_asset_id=asset.id,
        source_url=source_url.strip(),
        creator_source=creator_source.strip() or "Brand Original",
        commercial_use=commercial_use,
        editing_permitted=editing_permitted,
        license_expiry=exp_dt,
        rights_confirmed=rights_confirmed,
        rights_status="missing",
        notes=license_notes.strip(),
        confirmed_by=user.email,
        confirmed_at=datetime.now(timezone.utc),
    )
    lic.rights_status = _compute_rights_status(lic)
    db.add(lic)
    db.commit()
    db.refresh(asset)
    log_audit(
        db,
        user.id,
        user.email,
        "upload_licensed_media",
        "media",
        str(asset.id),
        {"rights_status": lic.rights_status, "media_type": media_type},
        brand_id=brand_id,
    )
    return {"id": asset.id, "title": asset.title, "media_type": asset.media_type, "rights_status": lic.rights_status, "duration_sec": dur, "width": w, "height": h}


# ---------------- Built-In Non-Destructive Video Studio ----------------

class VideoRenderReq(BaseModel):
    source_asset_id: int
    extra_clip_ids: list[int] = []
    title: str = "Brand Reel Cut"
    trim_start: float = 0.0
    trim_end: float = 0.0
    aspect_ratio: str = "9:16"
    platform_preset: str = "instagram_reel"
    text_overlay: str = ""
    text_color: str = "white"
    text_size: int = 34
    text_position: str = "bottom"
    text_start: float = 0.0
    text_end: float = 0.0
    watermark_text: str = ""
    watermark_opacity: float = 0.75
    watermark_start: float = 0.0
    watermark_end: float = 0.0
    subtitle_cues: list[dict[str, Any]] = []
    mute_audio: bool = False
    audio_volume: float = 1.0
    audio_fade_in: float = 0.0
    audio_fade_out: float = 0.0
    audio_asset_id: int | None = None
    speed: float = 1.0
    brightness: float = 0.0
    contrast: float = 1.0
    saturation: float = 1.0
    cover_time_sec: float = 0.5
    template_name: str = ""
    video_project_id: int | None = None


@router.get("/brands/{brand_id}/video-projects")
def list_video_projects(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    projs = db.query(VideoProject).filter(VideoProject.brand_id == brand_id).order_by(VideoProject.id.desc()).all()
    out = []
    for vp in projs:
        versions = (
            db.query(VideoVersion)
            .filter(VideoVersion.video_project_id == vp.id, VideoVersion.brand_id == brand_id)
            .order_by(VideoVersion.version_number.desc())
            .all()
        )
        out.append({
            "id": vp.id,
            "brand_id": vp.brand_id,
            "source_asset_id": vp.source_asset_id,
            "title": vp.title,
            "current_version": vp.current_version,
            "status": vp.status,
            "template_name": vp.template_name,
            "versions": [
                {
                    "id": v.id,
                    "version_number": v.version_number,
                    "label": v.label,
                    "rendered_asset_id": v.rendered_asset_id,
                    "cover_asset_id": v.cover_asset_id,
                    "render_status": v.render_status,
                    "playable_verified": v.playable_verified,
                    "error_message": v.error_message,
                    "edit_spec": v.edit_spec,
                    "created_at": v.created_at.isoformat(),
                }
                for v in versions
            ],
        })
    return {"video_projects": out}


@router.post("/brands/{brand_id}/video-studio/render")
def render_brand_video(brand_id: int, req: VideoRenderReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    brand = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Creator"})

    src = db.query(MediaAsset).filter(MediaAsset.id == req.source_asset_id, MediaAsset.brand_id == brand_id).first()
    if not src or src.media_type != "video":
        raise HTTPException(status_code=404, detail=f"Video asset #{req.source_asset_id} not found in brand #{brand_id}")

    # Enforce rights check before editing/rendering!
    lic = db.query(AssetLicense).filter(AssetLicense.media_asset_id == src.id, AssetLicense.brand_id == brand_id).first()
    r_status = _compute_rights_status(lic)
    if r_status != "verified":
        raise HTTPException(
            status_code=403,
            detail=f"Media rights check blocked rendering (status={r_status}). Confirm commercial + editing permissions and valid license expiry.",
        )

    clip_paths = [src.file_path]
    for cid in req.extra_clip_ids:
        extra = db.query(MediaAsset).filter(MediaAsset.id == cid, MediaAsset.brand_id == brand_id, MediaAsset.media_type == "video").first()
        if not extra:
            raise HTTPException(status_code=404, detail=f"Extra clip #{cid} not found in brand #{brand_id}")
        clip_paths.append(extra.file_path)

    audio_override = None
    if req.audio_asset_id:
        aud = db.query(MediaAsset).filter(MediaAsset.id == req.audio_asset_id, MediaAsset.brand_id == brand_id).first()
        if aud:
            audio_override = aud.file_path

    if req.video_project_id:
        vp = db.query(VideoProject).filter(VideoProject.id == req.video_project_id, VideoProject.brand_id == brand_id).first()
        if not vp:
            raise HTTPException(status_code=404, detail="VideoProject not found")
        vp.current_version += 1
        vp.status = f"Edit v{vp.current_version}"
    else:
        vp = VideoProject(
            brand_id=brand_id,
            source_asset_id=src.id,
            title=req.title.strip() or f"{brand.name} Video Edit",
            current_version=1,
            status="Edit v1",
            template_name=req.template_name,
            created_by=user.email,
        )
        db.add(vp)
        db.flush()

    wm_text = req.watermark_text if req.watermark_text != "" else (brand.watermark_text or brand.name)
    try:
        res = render_social_hub_video(
            source_paths=clip_paths,
            trim_start=req.trim_start,
            trim_end=req.trim_end,
            aspect_ratio=req.aspect_ratio,
            platform_preset=req.platform_preset,
            text_overlay=req.text_overlay,
            text_color=req.text_color,
            text_size=req.text_size,
            text_position=req.text_position,
            text_start=req.text_start,
            text_end=req.text_end,
            watermark_text=wm_text,
            watermark_opacity=req.watermark_opacity,
            watermark_start=req.watermark_start,
            watermark_end=req.watermark_end,
            subtitle_cues=req.subtitle_cues,
            mute_audio=req.mute_audio,
            audio_volume=req.audio_volume,
            audio_fade_in=req.audio_fade_in,
            audio_fade_out=req.audio_fade_out,
            audio_override_path=audio_override,
            speed=req.speed,
            brightness=req.brightness,
            contrast=req.contrast,
            saturation=req.saturation,
            cover_time_sec=req.cover_time_sec,
        )
    except Exception as exc:
        ver_err = VideoVersion(
            brand_id=brand_id,
            video_project_id=vp.id,
            version_number=vp.current_version,
            label=f"Edit v{vp.current_version}",
            edit_spec=req.model_dump(),
            render_status="failed",
            playable_verified=False,
            error_message=str(exc),
            created_by=user.email,
        )
        db.add(ver_err)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Video render failed: {exc}") from exc

    # Save rendered variant separately (never overwrites original file!)
    rendered_asset = MediaAsset(
        brand_id=brand_id,
        title=f"{vp.title} ({req.aspect_ratio} • v{vp.current_version})",
        media_type="video",
        category="render",
        folder="Renders",
        tags=[req.aspect_ratio, req.platform_preset],
        file_path=res["output_path"],
        mime_type="video/mp4",
        width=res["width"],
        height=res["height"],
        duration_sec=res["duration_sec"],
        file_size_bytes=res["file_size_bytes"],
        is_original=False,
        parent_asset_id=src.id,
        meta={"video_project_id": vp.id, "version": vp.current_version, "preset": req.platform_preset},
    )
    db.add(rendered_asset)
    db.flush()

    # Copy verified license lineage to rendered variant
    db.add(
        AssetLicense(
            brand_id=brand_id,
            media_asset_id=rendered_asset.id,
            source_url=lic.source_url,
            creator_source=lic.creator_source,
            commercial_use=lic.commercial_use,
            editing_permitted=lic.editing_permitted,
            license_expiry=lic.license_expiry,
            rights_confirmed=lic.rights_confirmed,
            rights_status=r_status,
            notes=f"Derived from licensed original asset #{src.id}",
            confirmed_by=user.email,
            confirmed_at=datetime.now(timezone.utc),
        )
    )

    cover_asset_id = None
    if res["cover_path"] and Path(res["cover_path"]).exists():
        cp = Path(res["cover_path"])
        cover_asset = MediaAsset(
            brand_id=brand_id,
            title=f"Cover - {vp.title} v{vp.current_version}",
            media_type="image",
            category="poster",
            folder="Covers",
            file_path=str(cp),
            mime_type="image/png",
            width=res["width"],
            height=res["height"],
            file_size_bytes=cp.stat().st_size,
            is_original=False,
            parent_asset_id=src.id,
        )
        db.add(cover_asset)
        db.flush()
        cover_asset_id = cover_asset.id

    db.add(
        MediaVariant(
            brand_id=brand_id,
            parent_asset_id=src.id,
            rendered_asset_id=rendered_asset.id,
            variant_label=f"Edit v{vp.current_version}",
            aspect_ratio=req.aspect_ratio,
            platform_preset=req.platform_preset,
        )
    )
    ver = VideoVersion(
        brand_id=brand_id,
        video_project_id=vp.id,
        version_number=vp.current_version,
        label=f"Edit v{vp.current_version}",
        edit_spec=req.model_dump(),
        rendered_asset_id=rendered_asset.id,
        cover_asset_id=cover_asset_id,
        render_status="completed",
        playable_verified=res["playable"],
        created_by=user.email,
    )
    db.add(ver)
    db.commit()

    log_audit(
        db,
        user.id,
        user.email,
        "render_video_studio",
        "video_project",
        str(vp.id),
        {"rendered_asset_id": rendered_asset.id, "aspect": req.aspect_ratio, "preset": req.platform_preset},
        brand_id=brand_id,
    )
    return {
        "video_project_id": vp.id,
        "version_number": vp.current_version,
        "rendered_asset_id": rendered_asset.id,
        "cover_asset_id": cover_asset_id,
        "width": res["width"],
        "height": res["height"],
        "duration_sec": res["duration_sec"],
        "playable": res["playable"],
        "file_size_bytes": res["file_size_bytes"],
        "elapsed_ms": res["elapsed_ms"],
    }


@router.post("/brands/{brand_id}/video-studio/ai-plan")
def suggest_video_ai_plan(
    brand_id: int,
    asset_id: int,
    platform: str = "Instagram",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Advisory AI edit plan only (never edits media silently, never invents products/prices/claims)."""
    brand = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    asset = db.query(MediaAsset).filter(MediaAsset.id == asset_id, MediaAsset.brand_id == brand_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found in brand")
    dur = asset.duration_sec or 10.0
    end_t = round(min(dur, 12.0), 1)
    return {
        "mode_notice": "Analysis/edit plan only — review and apply manually in Video Studio. Never auto-publishes or alters original files.",
        "suggested_moments": [{"start": 0.0, "end": end_t, "reason": "Opening 6-15s hook window preserving original visual context"}],
        "suggested_hook": f"{brand.name}: Discover the story behind {asset.title}",
        "suggested_caption": f"{brand.tagline or brand.name}. {brand.cta_text}".strip(),
        "suggested_hashtags": f"#{brand.slug.replace('-', '')} #{platform.lower()}",
        "suggested_cta": brand.cta_text or f"Visit {brand.website or brand.name}",
        "suggested_cover_sec": round(min(dur * 0.25, 1.5), 2),
        "platform_plan": {
            "platform": platform,
            "recommended_aspect": "9:16" if platform in ("Instagram", "Facebook", "YouTube", "TikTok") else "1:1",
            "max_caption_chars": PLATFORM_RULES.get(platform, {}).get("char_limit", 2200),
        },
    }


# ---------------- Campaigns ----------------

class CampaignCreateReq(BaseModel):
    name: str
    product: str = ""
    occasion: str = ""
    location: str = ""
    utm_source: str = "social_hub"
    utm_medium: str = "organic_social"
    utm_campaign: str = ""


@router.get("/brands/{brand_id}/campaigns")
def list_campaigns(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    rows = db.query(Campaign).filter(Campaign.brand_id == brand_id).order_by(Campaign.id.desc()).all()
    return {
        "campaigns": [
            {
                "id": c.id,
                "brand_id": c.brand_id,
                "name": c.name,
                "product": c.product,
                "occasion": c.occasion,
                "location": c.location,
                "utm_source": c.utm_source,
                "utm_medium": c.utm_medium,
                "utm_campaign": c.utm_campaign,
                "status": c.status,
                "created_at": c.created_at.isoformat(),
            }
            for c in rows
        ]
    }


@router.post("/brands/{brand_id}/campaigns")
def create_campaign(brand_id: int, req: CampaignCreateReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Creator"})
    c = Campaign(
        brand_id=brand_id,
        name=req.name.strip(),
        product=req.product.strip(),
        occasion=req.occasion.strip(),
        location=req.location.strip(),
        utm_source=req.utm_source.strip() or "social_hub",
        utm_medium=req.utm_medium.strip() or "organic_social",
        utm_campaign=req.utm_campaign.strip() or _slugify(req.name),
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    log_audit(db, user.id, user.email, "create_campaign", "campaign", str(c.id), {"name": c.name}, brand_id=brand_id)
    return {"id": c.id, "name": c.name}


# ---------------- Composer, Approval State Machine & Demo Schedule ----------------

class TargetDraftReq(BaseModel):
    platform: str
    caption: str = ""
    hashtags: str = ""
    media_asset_id: int | None = None
    utm_url: str = ""


class HubPostCreateReq(BaseModel):
    title: str
    caption: str = ""
    hashtags: str = ""
    media_asset_id: int | None = None
    campaign_id: int | None = None
    scheduled_for: str | None = None
    timezone: str = "Asia/Kolkata"
    utm_params: dict[str, str] = {}
    tags_meta: dict[str, str] = {}
    submit_for_review: bool = False
    targets: list[TargetDraftReq] = []


class ApprovalActionReq(BaseModel):
    comment: str = ""


class ScheduleReq(BaseModel):
    idempotency_key: str = ""
    scheduled_for: str | None = None
    mode: str = "demo"


def _serialize_post(db: Session, p: SocialPost) -> dict[str, Any]:
    targets = db.query(PostTarget).filter(PostTarget.post_id == p.id, PostTarget.brand_id == p.brand_id).all()
    approvals = db.query(PostApproval).filter(PostApproval.post_id == p.id, PostApproval.brand_id == p.brand_id).order_by(PostApproval.id.asc()).all()
    jobs = db.query(PublishJob).filter(PublishJob.post_id == p.id, PublishJob.brand_id == p.brand_id).order_by(PublishJob.id.desc()).all()
    return {
        "id": p.id,
        "brand_id": p.brand_id,
        "campaign_id": p.campaign_id,
        "platform": p.platform,
        "title": p.title,
        "caption": p.caption,
        "hashtags": p.hashtags,
        "media_asset_id": p.media_asset_id,
        "scheduled_for": p.scheduled_for.isoformat() if p.scheduled_for else None,
        "timezone": p.timezone or "Asia/Kolkata",
        "workflow_state": p.workflow_state or "Draft",
        "approval_status": p.approval_status,
        "publish_status": p.publish_status,
        "approved_by": p.approved_by,
        "utm_params": p.utm_params or {},
        "tags_meta": p.tags_meta or {},
        "error_detail": p.error_detail,
        "created_by": p.created_by,
        "created_at": p.created_at.isoformat(),
        "targets": [
            {
                "id": t.id,
                "platform": t.platform,
                "caption": t.caption,
                "hashtags": t.hashtags,
                "media_asset_id": t.media_asset_id,
                "utm_url": t.utm_url,
                "warnings": t.warnings or [],
                "status": t.status,
            }
            for t in targets
        ],
        "approvals": [
            {"id": a.id, "action": a.action, "actor_email": a.actor_email, "comment": a.comment, "created_at": a.created_at.isoformat()}
            for a in approvals
        ],
        "publish_jobs": [
            {
                "id": j.id,
                "idempotency_key": j.idempotency_key,
                "mode": j.mode,
                "status": j.status,
                "notice": j.notice,
                "scheduled_for": j.scheduled_for.isoformat() if j.scheduled_for else None,
                "last_error": j.last_error,
            }
            for j in jobs
        ],
    }


@router.get("/brands/{brand_id}/posts")
def list_brand_posts(
    brand_id: int,
    platform: str = "",
    status_filter: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    q = db.query(SocialPost).filter(SocialPost.brand_id == brand_id)
    if platform:
        q = q.filter(SocialPost.platform.ilike(f"%{platform}%"))
    if status_filter:
        q = q.filter(SocialPost.workflow_state == status_filter)
    posts = q.order_by(SocialPost.id.desc()).all()
    return {"posts": [_serialize_post(db, p) for p in posts]}


@router.post("/brands/{brand_id}/posts")
def create_brand_post(brand_id: int, req: HubPostCreateReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    brand = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Creator"})

    if req.media_asset_id:
        asset = db.query(MediaAsset).filter(MediaAsset.id == req.media_asset_id, MediaAsset.brand_id == brand_id).first()
        if not asset:
            raise HTTPException(status_code=404, detail="Selected media asset does not belong to this brand.")
        lic = db.query(AssetLicense).filter(AssetLicense.media_asset_id == asset.id, AssetLicense.brand_id == brand_id).first()
        if _compute_rights_status(lic) != "verified":
            raise HTTPException(status_code=403, detail="Media rights missing or expired for this asset.")

    sched_dt = None
    duplicate_warning = ""
    if req.scheduled_for:
        try:
            sched_dt = datetime.fromisoformat(req.scheduled_for)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid scheduled_for timestamp.")
        dup = (
            db.query(SocialPost)
            .filter(SocialPost.brand_id == brand_id, SocialPost.scheduled_for == sched_dt)
            .first()
        )
        if dup:
            duplicate_warning = f"Another post (#{dup.id} '{dup.title}') is already scheduled at this slot."

    targets_in = req.targets or [
        TargetDraftReq(platform="Instagram", caption=req.caption, hashtags=req.hashtags, media_asset_id=req.media_asset_id)
    ]
    primary_platform = ", ".join(t.platform for t in targets_in)
    state = "In Review" if req.submit_for_review else "Draft"
    app_status = "pending_approval" if req.submit_for_review else "draft"

    post = SocialPost(
        brand_id=brand_id,
        campaign_id=req.campaign_id,
        platform=primary_platform[:60],
        title=req.title.strip(),
        caption=req.caption,
        hashtags=req.hashtags,
        media_asset_id=req.media_asset_id,
        scheduled_for=sched_dt,
        timezone=req.timezone or brand.timezone or "Asia/Kolkata",
        workflow_state=state,
        approval_status=app_status,
        publish_status="not_published",
        utm_params=req.utm_params,
        tags_meta=req.tags_meta,
        created_by=user.email,
    )
    db.add(post)
    db.flush()

    for t_req in targets_in:
        rule = PLATFORM_RULES.get(t_req.platform, {"char_limit": 2200, "supports_video": True, "supports_image": True})
        cap = t_req.caption or req.caption
        warnings = []
        if len(cap) > rule["char_limit"]:
            warnings.append(f"Exceeds {t_req.platform} character limit ({len(cap)}/{rule['char_limit']})")
        if t_req.platform == "X":
            warnings.append("X requires official API access / paid tier for live publishing.")
        t_media_id = t_req.media_asset_id or req.media_asset_id
        if t_media_id:
            ma = db.query(MediaAsset).filter(MediaAsset.id == t_media_id, MediaAsset.brand_id == brand_id).first()
            if ma and ma.media_type == "video" and not rule["supports_video"]:
                warnings.append(f"{t_req.platform} adapter does not support video uploads.")
            if ma and ma.media_type == "image" and not rule["supports_image"]:
                warnings.append(f"{t_req.platform} requires video media.")
        db.add(
            PostTarget(
                brand_id=brand_id,
                post_id=post.id,
                platform=t_req.platform,
                caption=cap,
                hashtags=t_req.hashtags or req.hashtags,
                media_asset_id=t_media_id,
                utm_url=t_req.utm_url,
                warnings=warnings,
                status=state.lower().replace(" ", "_"),
            )
        )

    if req.submit_for_review:
        db.add(PostApproval(brand_id=brand_id, post_id=post.id, action="submitted", actor_email=user.email, comment="Submitted for review"))

    db.commit()
    db.refresh(post)
    log_audit(db, user.id, user.email, "create_post", "social_post", str(post.id), {"state": state, "platforms": primary_platform}, brand_id=brand_id)
    return {"post": _serialize_post(db, post), "duplicate_warning": duplicate_warning}


@router.patch("/brands/{brand_id}/posts/{post_id}")
def update_brand_post(brand_id: int, post_id: int, req: HubPostCreateReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Creator"})
    post = db.query(SocialPost).filter(SocialPost.id == post_id, SocialPost.brand_id == brand_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.workflow_state == "Approved":
        raise HTTPException(status_code=409, detail="Approved posts are read-only unless reopened by Owner/Admin/Approver.")
    post.title = req.title.strip()
    post.caption = req.caption
    post.hashtags = req.hashtags
    if req.scheduled_for:
        post.scheduled_for = datetime.fromisoformat(req.scheduled_for)
    db.commit()
    return {"post": _serialize_post(db, post)}


@router.post("/brands/{brand_id}/posts/{post_id}/submit")
def submit_post_for_review(brand_id: int, post_id: int, req: ApprovalActionReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Creator"})
    post = db.query(SocialPost).filter(SocialPost.id == post_id, SocialPost.brand_id == brand_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.workflow_state = "In Review"
    post.approval_status = "pending_approval"
    db.add(PostApproval(brand_id=brand_id, post_id=post.id, action="submitted", actor_email=user.email, comment=req.comment))
    db.commit()
    return {"post": _serialize_post(db, post)}


@router.post("/brands/{brand_id}/posts/{post_id}/approve")
def approve_brand_post(brand_id: int, post_id: int, req: ApprovalActionReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Approver"})
    post = db.query(SocialPost).filter(SocialPost.id == post_id, SocialPost.brand_id == brand_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.workflow_state = "Approved"
    post.approval_status = "approved"
    post.approved_by = user.email
    db.add(PostApproval(brand_id=brand_id, post_id=post.id, action="approved", actor_email=user.email, comment=req.comment or "Approved"))
    db.commit()
    log_audit(db, user.id, user.email, "approve_post", "social_post", str(post.id), brand_id=brand_id)
    return {"post": _serialize_post(db, post)}


@router.post("/brands/{brand_id}/posts/{post_id}/request-changes")
def request_post_changes(brand_id: int, post_id: int, req: ApprovalActionReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Approver"})
    post = db.query(SocialPost).filter(SocialPost.id == post_id, SocialPost.brand_id == brand_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.workflow_state = "Changes Requested"
    post.approval_status = "changes_requested"
    db.add(PostApproval(brand_id=brand_id, post_id=post.id, action="changes_requested", actor_email=user.email, comment=req.comment or "Changes requested"))
    db.commit()
    log_audit(db, user.id, user.email, "request_changes", "social_post", str(post.id), {"comment": req.comment}, brand_id=brand_id)
    return {"post": _serialize_post(db, post)}


@router.post("/brands/{brand_id}/posts/{post_id}/reopen")
def reopen_approved_post(brand_id: int, post_id: int, req: ApprovalActionReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Approver"})
    post = db.query(SocialPost).filter(SocialPost.id == post_id, SocialPost.brand_id == brand_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.workflow_state = "Draft"
    post.approval_status = "draft"
    post.approved_by = ""
    db.add(PostApproval(brand_id=brand_id, post_id=post.id, action="reopened", actor_email=user.email, comment=req.comment or "Reopened for edits"))
    db.commit()
    log_audit(db, user.id, user.email, "reopen_post", "social_post", str(post.id), brand_id=brand_id)
    return {"post": _serialize_post(db, post)}


@router.post("/brands/{brand_id}/posts/{post_id}/schedule")
async def schedule_brand_post(brand_id: int, post_id: int, req: ScheduleReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    brand = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Editor", "Approver"})

    if brand.publishing_paused:
        raise HTTPException(status_code=409, detail=f"All publishing is currently paused for {brand.name}.")

    post = db.query(SocialPost).filter(SocialPost.id == post_id, SocialPost.brand_id == brand_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Mandatory approval gate
    if brand.require_approval and post.approval_status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Approval Gate Blocked: Required approval blocks scheduling/publishing until an Approver approves this post.",
        )

    # Media rights verification gate
    media_path = ""
    if post.media_asset_id:
        asset = db.query(MediaAsset).filter(MediaAsset.id == post.media_asset_id, MediaAsset.brand_id == brand_id).first()
        lic = db.query(AssetLicense).filter(AssetLicense.media_asset_id == post.media_asset_id, AssetLicense.brand_id == brand_id).first()
        if _compute_rights_status(lic) != "verified":
            raise HTTPException(status_code=403, detail="Rights Gate Blocked: Media rights are missing or expired.")
        if asset:
            media_path = asset.file_path

    idem_key = (req.idempotency_key or "").strip() or f"{req.mode}-{brand_id}-{post_id}"
    existing_job = db.query(PublishJob).filter(PublishJob.idempotency_key == idem_key).first()
    if existing_job:
        return {
            "idempotent_replay": True,
            "job": {
                "id": existing_job.id,
                "idempotency_key": existing_job.idempotency_key,
                "mode": existing_job.mode,
                "status": existing_job.status,
                "notice": existing_job.notice,
            },
            "post": _serialize_post(db, post),
        }

    if req.mode == "live":
        platform_to_slug = {
            "YouTube": "youtube",
            "Facebook": "facebook_pages",
            "Instagram": "instagram_pro",
            "Threads": "threads",
            "Pinterest": "pinterest_business",
            "LinkedIn": "linkedin",
            "Google Business Profile": "google_business_profile",
            "TikTok": "tiktok",
            "X": "x_twitter",
        }
        first_plat = post.platform.split(",")[0].strip()
        p_slug = platform_to_slug.get(first_plat, "")
        acct = (
            db.query(SocialAccount)
            .filter(
                SocialAccount.brand_id == brand_id,
                SocialAccount.provider_slug == p_slug,
                SocialAccount.mode == "live",
                SocialAccount.status == "Connected",
            )
            .first()
        )
        if not acct or not acct.encrypted_tokens:
            raise HTTPException(
                status_code=501,
                detail=f"Live external publishing for {first_plat} requires a connected Live OAuth account under Social Accounts for {brand.name}.",
            )
        await ensure_fresh_account_token(db, acct)
        adapter = get_adapter(p_slug)
        pub_res = await adapter.publish(
            post.id,
            mode="live",
            title=post.title,
            caption=f"{post.caption}\n{post.hashtags}".strip(),
            media_path=media_path,
            encrypted_tokens=acct.encrypted_tokens,
            external_account_id=acct.external_account_id,
        )
        if not pub_res.get("ok"):
            job_err = PublishJob(
                brand_id=brand_id,
                post_id=post.id,
                idempotency_key=idem_key,
                mode="live",
                status="failed",
                attempts=1,
                last_error=pub_res.get("error", "Live publish failed"),
                notice=pub_res.get("error", "Live publish failed"),
                created_by=user.email,
            )
            db.add(job_err)
            post.publish_status = "failed"
            post.error_detail = pub_res.get("error", "")
            db.commit()
            raise HTTPException(status_code=502, detail=pub_res.get("error", "Live publish failed"))

        job_ok = PublishJob(
            brand_id=brand_id,
            post_id=post.id,
            idempotency_key=idem_key,
            mode="live",
            status="published",
            attempts=1,
            external_post_id=pub_res.get("external_post_id", ""),
            notice=pub_res.get("notice", "Published via official API"),
            created_by=user.email,
        )
        db.add(job_ok)
        post.workflow_state = "Published"
        post.publish_status = "published"
        db.commit()
        log_audit(db, user.id, user.email, "live_publish_post", "publish_job", str(job_ok.id), {"external_post_id": job_ok.external_post_id}, brand_id=brand_id)
        return {
            "idempotent_replay": False,
            "job": {"id": job_ok.id, "idempotency_key": job_ok.idempotency_key, "mode": "live", "status": "published", "notice": job_ok.notice},
            "post": _serialize_post(db, post),
        }

    sched_dt = post.scheduled_for
    if req.scheduled_for:
        sched_dt = datetime.fromisoformat(req.scheduled_for)
        post.scheduled_for = sched_dt

    adapter = get_adapter("demo_mock")
    res = adapter.schedule(post.id, sched_dt.isoformat() if sched_dt else None, mode="demo")

    job = PublishJob(
        brand_id=brand_id,
        post_id=post.id,
        idempotency_key=idem_key,
        mode="demo",
        status="demo_scheduled",
        scheduled_for=sched_dt,
        attempts=1,
        notice=res["notice"],
        created_by=user.email,
    )
    db.add(job)
    post.workflow_state = "Scheduled"
    post.publish_status = "demo_scheduled"
    db.commit()
    db.refresh(job)

    log_audit(db, user.id, user.email, "demo_schedule_post", "publish_job", str(job.id), {"notice": job.notice}, brand_id=brand_id)
    return {
        "idempotent_replay": False,
        "job": {
            "id": job.id,
            "idempotency_key": job.idempotency_key,
            "mode": job.mode,
            "status": job.status,
            "notice": job.notice,
        },
        "post": _serialize_post(db, post),
    }


# ---------------- Provider Registry & Brand Social Accounts ----------------

class AppCredentialsReq(BaseModel):
    client_id: str
    client_secret: str


@router.get("/providers")
def list_provider_registry(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    groups = []
    for grp_key, grp_label in PROVIDER_GROUP_LABELS.items():
        # Find representative slug for group
        rep_slug = next((s for s, sp in PROVIDER_REGISTRY.items() if sp.provider_group == grp_key), "")
        creds = resolve_app_credentials(db, rep_slug) if rep_slug else {"configured": False, "source": "unconfigured"}
        groups.append({
            "provider_group": grp_key,
            "label": grp_label,
            "configured": creds["configured"],
            "source": creds["source"],
        })
    return {"providers": serialize_provider_registry(db), "provider_groups": groups}


@router.post("/providers/{provider_group}/app-credentials")
def configure_provider_app_credentials(
    provider_group: str,
    req: AppCredentialsReq,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    """Store Developer App Client ID & Client Secret encrypted server-side (never exposed back to browser)."""
    try:
        save_app_credentials(db, provider_group, req.client_id, req.client_secret, user.email)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_audit(db, user.id, user.email, "configure_oauth_app", "oauth_app_config", provider_group)
    return {"ok": True, "provider_group": provider_group, "configured": True}


class ConnectSocialReq(BaseModel):
    provider_slug: str
    account_name: str = ""
    handle: str = ""
    mode: str = "demo"


@router.get("/brands/{brand_id}/social-accounts")
def list_brand_social_accounts(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    accts = db.query(SocialAccount).filter(SocialAccount.brand_id == brand_id).order_by(SocialAccount.id.asc()).all()
    return {
        "accounts": [
            {
                "id": a.id,
                "brand_id": a.brand_id,
                "provider_slug": a.provider_slug,
                "account_name": a.account_name,
                "handle": a.handle,
                "external_account_id": a.external_account_id,
                "auth_method": a.auth_method,
                "mode": a.mode,
                "status": a.status,
                "capabilities": a.capabilities,
                "discovered_targets": a.discovered_targets or [],
                "last_error": a.last_error,
                "last_tested_at": a.last_tested_at.isoformat() if a.last_tested_at else None,
            }
            for a in accts
        ]
    }


@router.post("/brands/{brand_id}/social-accounts/connect")
def connect_brand_social_account(brand_id: int, req: ConnectSocialReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    brand = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    if req.provider_slug not in PROVIDER_REGISTRY:
        raise HTTPException(status_code=404, detail="Unknown social provider")
    adapter = get_adapter(req.provider_slug)
    result = adapter.connect(brand_id, mode=req.mode, db=db, user_email=user.email)
    if req.mode == "live":
        return {"connected": False, **result}

    acct = SocialAccount(
        brand_id=brand_id,
        provider_slug=req.provider_slug,
        account_name=req.account_name.strip() or f"{brand.name} ({adapter.spec.provider_name})",
        handle=req.handle.strip() or f"@{brand.slug}.{req.provider_slug}",
        auth_method=adapter.spec.auth_method,
        mode="demo",
        status=result["status"],
        capabilities=adapter.spec.capabilities,
    )
    db.add(acct)
    db.commit()
    db.refresh(acct)
    log_audit(db, user.id, user.email, "connect_social_account", "social_account", str(acct.id), {"provider": req.provider_slug, "mode": acct.mode}, brand_id=brand_id)
    return {"connected": True, "account_id": acct.id, **result}


@router.post("/brands/{brand_id}/social-accounts/oauth/start")
def start_brand_social_oauth(brand_id: int, req: ConnectSocialReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    if req.provider_slug not in PROVIDER_REGISTRY:
        raise HTTPException(status_code=404, detail="Unknown social provider")
    adapter = get_adapter(req.provider_slug)
    return adapter.connect(brand_id, mode="live", db=db, user_email=user.email)


@router.get("/oauth/callback/{provider_slug}")
async def social_oauth_callback(
    provider_slug: str,
    code: str = "",
    state: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    if error:
        return RedirectResponse(url=f"/?oauth_error={urllib.parse.quote(provider_slug + ': ' + error)}")
    if provider_slug not in PROVIDER_REGISTRY:
        raise HTTPException(status_code=404, detail="Unknown provider")
    try:
        res = await exchange_oauth_code(db, provider_slug, code, state)
    except Exception as exc:
        return RedirectResponse(url=f"/?oauth_error={urllib.parse.quote(str(exc))}")

    brand_id = res["brand_id"]
    adapter = get_adapter(provider_slug)
    targets = res.get("targets", [])
    primary = targets[0] if targets else {}

    token_bundle = {
        "access_token": res["access_token"],
        "refresh_token": res["refresh_token"],
        "page_access_token": primary.get("page_access_token", ""),
    }
    enc_bundle = encrypt_secret(json.dumps(token_bundle))

    acct = SocialAccount(
        brand_id=brand_id,
        provider_slug=provider_slug,
        account_name=primary.get("name") or adapter.spec.provider_name,
        handle=primary.get("handle") or "",
        external_account_id=primary.get("external_id", ""),
        auth_method=adapter.spec.auth_method,
        mode="live",
        status="Connected" if targets else "Pending Selection",
        capabilities=adapter.spec.capabilities,
        encrypted_tokens=enc_bundle,
        discovered_targets=[{k: v for k, v in t.items() if k != "page_access_token"} for t in targets],
        last_tested_at=datetime.now(timezone.utc),
    )
    db.add(acct)
    db.flush()

    conn = OAuthConnection(
        brand_id=brand_id,
        social_account_id=acct.id,
        provider_slug=provider_slug,
        external_account_id=acct.external_account_id,
        account_name=acct.account_name,
        scopes=adapter.spec.scopes,
        encrypted_access_token=encrypt_secret(res["access_token"]),
        encrypted_refresh_token=encrypt_secret(res["refresh_token"]) if res.get("refresh_token") else "",
        token_expires_at=res["expires_at"],
        status="connected",
    )
    db.add(conn)
    db.commit()

    log_audit(db, None, res.get("user_email", "oauth"), "oauth_connected", "social_account", str(acct.id), {"provider": provider_slug, "targets": len(targets)}, brand_id=brand_id)
    return RedirectResponse(url=f"/?oauth_connected={urllib.parse.quote(provider_slug)}&brand_id={brand_id}")


class SelectTargetReq(BaseModel):
    external_id: str
    name: str = ""
    handle: str = ""


@router.post("/brands/{brand_id}/social-accounts/{account_id}/select-target")
def select_account_target(brand_id: int, account_id: int, req: SelectTargetReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    acct = db.query(SocialAccount).filter(SocialAccount.id == account_id, SocialAccount.brand_id == brand_id).first()
    if not acct:
        raise HTTPException(status_code=404, detail="Social account not found")
    acct.external_account_id = req.external_id
    if req.name:
        acct.account_name = req.name
    if req.handle:
        acct.handle = req.handle
    acct.status = "Connected"
    db.commit()
    return {"ok": True, "external_account_id": acct.external_account_id, "account_name": acct.account_name}


@router.post("/brands/{brand_id}/social-accounts/{account_id}/test")
async def test_brand_social_account(brand_id: int, account_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    acct = db.query(SocialAccount).filter(SocialAccount.id == account_id, SocialAccount.brand_id == brand_id).first()
    if not acct:
        raise HTTPException(status_code=404, detail="Social account not found in brand")
    await ensure_fresh_account_token(db, acct)
    adapter = get_adapter(acct.provider_slug)
    res = await adapter.testConnection(account_mode=acct.mode, encrypted_tokens=acct.encrypted_tokens)
    acct.status = res["status"]
    acct.last_tested_at = datetime.now(timezone.utc)
    acct.last_error = "" if res["ok"] else res["detail"]
    db.commit()
    return res


@router.post("/brands/{brand_id}/social-accounts/{account_id}/refresh")
async def refresh_brand_social_account(brand_id: int, account_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    acct = db.query(SocialAccount).filter(SocialAccount.id == account_id, SocialAccount.brand_id == brand_id).first()
    if not acct:
        raise HTTPException(status_code=404, detail="Social account not found")
    conn = db.query(OAuthConnection).filter(OAuthConnection.social_account_id == acct.id, OAuthConnection.brand_id == brand_id).first()
    if not conn:
        return {"ok": False, "message": "No live OAuth connection record found for this account."}
    adapter = get_adapter(acct.provider_slug)
    res = await adapter.refreshToken(db, conn.id)
    if res.get("ok"):
        log_audit(db, user.id, user.email, "refresh_oauth_token", "social_account", str(acct.id), brand_id=brand_id)
    return res


@router.post("/brands/{brand_id}/social-accounts/{account_id}/revoke")
def revoke_brand_social_account(brand_id: int, account_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    acct = db.query(SocialAccount).filter(SocialAccount.id == account_id, SocialAccount.brand_id == brand_id).first()
    if not acct:
        raise HTTPException(status_code=404, detail="Social account not found")
    acct.status = "Revoked"
    acct.encrypted_tokens = ""
    acct.discovered_targets = []
    db.query(OAuthConnection).filter(OAuthConnection.social_account_id == acct.id).update({"status": "revoked", "encrypted_access_token": "", "encrypted_refresh_token": ""})
    db.commit()
    log_audit(db, user.id, user.email, "revoke_social_account", "social_account", str(acct.id), brand_id=brand_id)
    return {"ok": True, "status": "Revoked"}


@router.post("/brands/{brand_id}/social-accounts/{account_id}/disconnect")
def disconnect_brand_social_account(brand_id: int, account_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin"})
    acct = db.query(SocialAccount).filter(SocialAccount.id == account_id, SocialAccount.brand_id == brand_id).first()
    if not acct:
        raise HTTPException(status_code=404, detail="Social account not found in brand")
    acct.status = "Disconnected"
    acct.encrypted_tokens = ""
    db.commit()
    log_audit(db, user.id, user.email, "disconnect_social_account", "social_account", str(acct.id), brand_id=brand_id)
    return {"ok": True, "status": "Disconnected"}


# ---------------- Official Webhooks Receiver ----------------

@router.get("/webhooks/{provider_slug}")
def verify_provider_webhook(provider_slug: str, request: Request):
    params = request.query_params
    mode = params.get("hub.mode", "")
    token = params.get("hub.verify_token", "")
    challenge = params.get("hub.challenge", "")
    expected = os.environ.get("META_WEBHOOK_VERIFY_TOKEN", "olive_social_hub_verify")
    if mode == "subscribe" and token == expected and challenge:
        return PlainTextResponse(content=challenge)
    raise HTTPException(status_code=403, detail="Webhook verification token mismatch")


@router.post("/webhooks/{provider_slug}")
async def receive_provider_webhook(provider_slug: str, request: Request, db: Session = Depends(get_db)):
    if provider_slug not in PROVIDER_REGISTRY:
        raise HTTPException(status_code=404, detail="Unknown provider")
    payload = await request.json()
    sig = request.headers.get("X-Hub-Signature-256", "")
    creds = resolve_app_credentials(db, provider_slug)
    adapter = get_adapter(provider_slug)
    return adapter.handleWebhook(payload, signature_header=sig, app_secret=creds.get("client_secret", ""))


# ---------------- Isolated Brand Inbox, Analytics & Audit Log ----------------

@router.get("/brands/{brand_id}/inbox")
def list_brand_inbox(brand_id: int, status_filter: str = "", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    q = db.query(InboxThread).filter(InboxThread.brand_id == brand_id)
    if status_filter:
        q = q.filter(InboxThread.status == status_filter)
    threads = q.order_by(InboxThread.id.desc()).all()
    msgs_by_thread: dict[int, list[dict[str, Any]]] = {}
    for m in db.query(InboxMessage).filter(InboxMessage.brand_id == brand_id).order_by(InboxMessage.id.asc()).all():
        msgs_by_thread.setdefault(m.thread_id, []).append({
            "id": m.id,
            "sender": m.sender,
            "direction": m.direction,
            "body": m.body,
            "created_at": m.created_at.isoformat(),
        })
    return {
        "read_only_notice": "Demo Mode inbox — official provider reply APIs require Phase 2 OAuth connections.",
        "threads": [
            {
                "id": t.id,
                "platform": t.platform,
                "account_handle": t.account_handle,
                "thread_type": t.thread_type,
                "author_name": t.author_name,
                "preview_text": t.preview_text,
                "status": t.status,
                "assigned_to": t.assigned_to,
                "is_demo": t.is_demo,
                "messages": msgs_by_thread.get(t.id, []),
            }
            for t in threads
        ],
    }


@router.get("/brands/{brand_id}/analytics")
def brand_analytics(brand_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    brand = _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id)
    snaps = db.query(AnalyticsSnapshot).filter(AnalyticsSnapshot.brand_id == brand_id).all()
    return {
        "brand": {"id": brand.id, "name": brand.name},
        "isolation_note": "Strictly scoped to this brand. Olive Estate, GoOlivo, and other brand metrics are never merged.",
        "snapshots": [
            {
                "id": s.id,
                "platform": s.platform,
                "metric_quality": s.metric_quality,
                "reach": s.reach,
                "impressions": s.impressions,
                "views": s.views,
                "likes": s.likes,
                "comments": s.comments,
                "shares": s.shares,
                "saves": s.saves,
                "clicks": s.clicks,
                "follower_delta": s.follower_delta,
                "recorded_at": s.recorded_at.isoformat(),
            }
            for s in snaps
        ],
    }


@router.get("/brands/{brand_id}/audit-logs")
def brand_audit_logs(brand_id: int, limit: int = 80, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_brand(db, brand_id)
    _check_brand_role(db, user, brand_id, {"Owner", "Admin", "Approver"})
    rows = (
        db.query(AuditLog)
        .filter(AuditLog.brand_id == brand_id)
        .order_by(AuditLog.id.desc())
        .limit(min(limit, 200))
        .all()
    )
    return {
        "logs": [
            {
                "id": r.id,
                "brand_id": r.brand_id,
                "user_email": r.user_email,
                "action": r.action,
                "resource_type": r.resource_type,
                "resource_id": r.resource_id,
                "details": r.details,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }
