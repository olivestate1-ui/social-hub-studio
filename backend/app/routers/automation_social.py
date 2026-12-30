"""Visual Workflow Automation, Social Media Planner, Approval Gates, BrokerIQ & Integrations."""
from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.localization import get_request_lang, tr
from app.core.security import encrypt_secret, get_current_user, log_audit, require_permission
from app.models import (
    IntegrationConfig,
    MediaAsset,
    PropertyListing,
    SocialPost,
    User,
    WorkflowDefinition,
    WorkflowRun,
)
from app.services.media_engine import enhance_property_image_conservative, generate_property_poster

router = APIRouter(prefix="/api", tags=["automation-social"])


class WorkflowCreate(BaseModel):
    name: str
    description: str = ""
    schedule_cron: str = ""
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]


class WorkflowRunRequest(BaseModel):
    property_id: int | None = None


class SocialPostCreate(BaseModel):
    platform: str
    title: str
    caption: str = ""
    hashtags: str = ""
    media_asset_id: int | None = None
    property_id: int | None = None
    scheduled_for: str | None = None


class IntegrationUpdate(BaseModel):
    endpoint_url: str = ""
    credential: str = ""
    config_json: dict[str, Any] = {}


@router.get("/workflows")
def list_workflows(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wfs = db.query(WorkflowDefinition).order_by(WorkflowDefinition.id.asc()).all()
    return {
        "workflows": [
            {
                "id": w.id,
                "name": w.name,
                "description": w.description,
                "schedule_cron": w.schedule_cron,
                "is_active": w.is_active,
                "nodes": w.nodes,
                "edges": w.edges,
            }
            for w in wfs
        ]
    }


@router.post("/workflows")
def create_workflow(
    req: WorkflowCreate,
    user: User = Depends(require_permission("manage_workflows")),
    db: Session = Depends(get_db),
):
    w = WorkflowDefinition(**req.model_dump())
    db.add(w)
    db.commit()
    db.refresh(w)
    return {"id": w.id, "name": w.name}


@router.post("/workflows/{wf_id}/run")
def run_workflow(
    wf_id: int,
    req: WorkflowRunRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    wf = db.query(WorkflowDefinition).filter(WorkflowDefinition.id == wf_id).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")

    logs: list[str] = [f"Started workflow '{wf.name}' by {user.email}"]
    outputs: dict[str, Any] = {}
    prop = (
        db.query(PropertyListing).filter(PropertyListing.id == req.property_id).first()
        if req.property_id
        else db.query(PropertyListing).first()
    )
    if prop:
        logs.append(f"Loaded verified property: {prop.external_id} ({prop.title})")
        first_img = (
            db.query(MediaAsset)
            .filter(MediaAsset.property_id == prop.id, MediaAsset.media_type == "image")
            .first()
        )
        if first_img:
            enh = enhance_property_image_conservative(first_img.file_path, depth_estimate_preview=False)
            logs.append(f"CPU Enhance + Reality Lock: score={enh['reality_lock']['reality_lock_score']} passed={enh['reality_lock']['passed']}")
            poster = generate_property_poster(
                image_path=enh["output_path"],
                title=prop.title,
                sector=prop.sector,
                bhk=prop.bhk,
                price_display=prop.price_display,
                listing_type=prop.listing_type,
            )
            poster_asset = MediaAsset(
                title=f"Workflow Poster - {prop.title}",
                media_type="image",
                category="poster",
                file_path=poster["output_path"],
                mime_type="image/png",
                width=poster["width"],
                height=poster["height"],
                property_id=prop.id,
            )
            db.add(poster_asset)
            db.flush()
            outputs["poster_asset_id"] = poster_asset.id
            logs.append(f"Generated Olive Estate poster (asset #{poster_asset.id})")

            # Queue social draft waiting for Reviewer approval (never auto-publishes!)
            post = SocialPost(
                platform="Instagram",
                title=f"Auto Campaign: {prop.title}",
                caption=f"Verified {prop.bhk} in {prop.sector}, Gurgaon ({prop.price_display}). Olive Estate — Your Gateway to Gurgaon Real Estate.",
                hashtags=f"#OliveEstate #GurgaonRealEstate #{prop.sector.replace(' ', '')}",
                media_asset_id=poster_asset.id,
                property_id=prop.id,
                approval_status="pending_approval",
                publish_status="not_published",
            )
            db.add(post)
            db.flush()
            outputs["social_post_id"] = post.id
            logs.append(f"Queued social post #{post.id} at Reviewer Approval Gate")

    has_approval_node = any(n.get("type") == "approval" for n in (wf.nodes or []))
    run = WorkflowRun(
        workflow_id=wf.id,
        status="waiting_approval" if has_approval_node else "completed",
        logs=logs,
        outputs=outputs,
        finished_at=datetime.now(timezone.utc),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return {"run_id": run.id, "status": run.status, "logs": run.logs, "outputs": run.outputs}


class BulkWorkflowRunRequest(BaseModel):
    property_ids: list[int] = []


@router.post("/workflows/{wf_id}/run-bulk")
def run_workflow_bulk(
    wf_id: int,
    req: BulkWorkflowRunRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    """Execute workflow across multiple selected properties, pausing all social posts at Approval Gate."""
    wf = db.query(WorkflowDefinition).filter(WorkflowDefinition.id == wf_id).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    props = (
        db.query(PropertyListing).filter(PropertyListing.id.in_(req.property_ids[:5])).all()
        if req.property_ids
        else db.query(PropertyListing).limit(3).all()
    )
    run_ids = []
    for p in props:
        res = run_workflow(wf_id, WorkflowRunRequest(property_id=p.id), user, db)
        run_ids.append({"property_id": p.id, "run_id": res["run_id"], "status": res["status"]})
    return {"workflow_id": wf_id, "runs": run_ids, "count": len(run_ids)}


@router.get("/workflows/runs")
def list_workflow_runs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    runs = db.query(WorkflowRun).order_by(WorkflowRun.id.desc()).limit(50).all()
    return {
        "runs": [
            {
                "id": r.id,
                "workflow_id": r.workflow_id,
                "status": r.status,
                "logs": r.logs,
                "outputs": r.outputs,
                "started_at": r.started_at.isoformat(),
            }
            for r in runs
        ]
    }


@router.get("/social/posts")
def list_social_posts(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    posts = db.query(SocialPost).order_by(SocialPost.id.desc()).all()
    return {
        "posts": [
            {
                "id": s.id,
                "platform": s.platform,
                "title": s.title,
                "caption": s.caption,
                "hashtags": s.hashtags,
                "media_asset_id": s.media_asset_id,
                "property_id": s.property_id,
                "scheduled_for": s.scheduled_for.isoformat() if s.scheduled_for else None,
                "approval_status": s.approval_status,
                "publish_status": s.publish_status,
                "approved_by": s.approved_by,
                "error_detail": s.error_detail,
                "metrics": s.metrics,
                "created_at": s.created_at.isoformat(),
            }
            for s in posts
        ]
    }


@router.post("/social/posts")
def create_social_post(
    req: SocialPostCreate,
    request: Request,
    user: User = Depends(require_permission("submit_approval")),
    db: Session = Depends(get_db),
):
    if req.platform == "X":
        raise HTTPException(
            status_code=400,
            detail=tr("x_disabled", get_request_lang(request)),
        )
    sched = datetime.fromisoformat(req.scheduled_for) if req.scheduled_for else None
    post = SocialPost(
        platform=req.platform,
        title=req.title,
        caption=req.caption,
        hashtags=req.hashtags,
        media_asset_id=req.media_asset_id,
        property_id=req.property_id,
        scheduled_for=sched,
        approval_status="pending_approval",
        publish_status="not_published",
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    log_audit(db, user.id, user.email, "create_social_post", "social_post", str(post.id))
    return {"id": post.id, "approval_status": post.approval_status}


@router.post("/social/posts/{post_id}/approve")
def approve_social_post(
    post_id: int,
    user: User = Depends(require_permission("approve_publish")),
    db: Session = Depends(get_db),
):
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.approval_status = "approved"
    post.approved_by = user.email
    db.commit()
    log_audit(db, user.id, user.email, "approve_social_post", "social_post", str(post.id))
    return {"id": post.id, "approval_status": post.approval_status, "approved_by": post.approved_by}


@router.post("/social/posts/{post_id}/reject")
def reject_social_post(
    post_id: int,
    user: User = Depends(require_permission("approve_publish")),
    db: Session = Depends(get_db),
):
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.approval_status = "rejected"
    post.approved_by = user.email
    db.commit()
    return {"id": post.id, "approval_status": post.approval_status}


@router.post("/social/posts/{post_id}/publish")
def publish_social_post(
    post_id: int,
    request: Request,
    user: User = Depends(require_permission("publish_social")),
    db: Session = Depends(get_db),
):
    lang = get_request_lang(request)
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.approval_status != "approved":
        raise HTTPException(
            status_code=403,
            detail=tr("approval_gate_blocked", lang),
        )

    slug_map = {
        "Instagram": "instagram",
        "Facebook": "facebook",
        "Threads": "threads",
        "YouTube": "youtube",
        "Google Business Profile": "gbp",
        "LinkedIn": "linkedin",
        "Pinterest": "pinterest",
    }
    integ = db.query(IntegrationConfig).filter(IntegrationConfig.slug == slug_map.get(post.platform, "")).first()
    if not integ or not integ.encrypted_credentials:
        post.publish_status = "failed"
        post.error_detail = tr("social_creds_missing", lang, platform=post.platform)
        db.commit()
        return {
            "id": post.id,
            "publish_status": post.publish_status,
            "error_detail": post.error_detail,
        }

    # Note: Actual external OAuth publishing would invoke the official platform REST endpoint here
    post.publish_status = "scheduled"
    db.commit()
    return {"id": post.id, "publish_status": post.publish_status}


@router.get("/social/metricool-csv")
def export_metricool_csv(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    posts = db.query(SocialPost).filter(SocialPost.approval_status == "approved").all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Text", "Date", "Time", "Platform", "ApprovedBy", "Status"])
    for p in posts:
        dt = p.scheduled_for or datetime.now(timezone.utc)
        writer.writerow([f"{p.caption} {p.hashtags}".strip(), dt.strftime("%Y-%m-%d"), dt.strftime("%H:%M"), p.platform, p.approved_by, p.approval_status])
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=olive_estate_metricool_approved.csv"},
    )


@router.get("/integrations")
def list_integrations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(IntegrationConfig).order_by(IntegrationConfig.id.asc()).all()
    return {
        "integrations": [
            {
                "id": i.id,
                "slug": i.slug,
                "name": i.name,
                "category": i.category,
                "status": i.status,
                "free_tier_notes": i.free_tier_notes,
                "endpoint_url": i.endpoint_url,
                "has_credentials": bool(i.encrypted_credentials),
                "config_json": i.config_json,
                "last_error": i.last_error,
            }
            for i in rows
        ]
    }


@router.post("/integrations/{slug}/configure")
def configure_integration(
    slug: str,
    req: IntegrationUpdate,
    request: Request,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    integ = db.query(IntegrationConfig).filter(IntegrationConfig.slug == slug).first()
    if not integ:
        raise HTTPException(status_code=404, detail="Integration not found")
    if integ.status == "Not Eligible":
        raise HTTPException(status_code=400, detail=tr("integration_excluded", get_request_lang(request)))
    if req.endpoint_url:
        integ.endpoint_url = req.endpoint_url.strip()
    if req.credential:
        integ.encrypted_credentials = encrypt_secret(req.credential.strip())
    if req.config_json:
        integ.config_json = req.config_json
    integ.status = "Connected" if (req.credential or integ.encrypted_credentials) else integ.status
    integ.last_error = ""
    db.commit()
    log_audit(db, user.id, user.email, "configure_integration", "integration", slug)
    return {"slug": integ.slug, "status": integ.status}


@router.post("/integrations/{slug}/test")
async def test_integration(
    slug: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    integ = db.query(IntegrationConfig).filter(IntegrationConfig.slug == slug).first()
    if not integ:
        raise HTTPException(status_code=404, detail="Integration not found")
    if integ.status == "Not Eligible":
        return {"ok": False, "status": "Not Eligible", "detail": integ.free_tier_notes}

    # Live HTTP probe for local open-source services (Ollama / ComfyUI / Node-RED)
    if integ.endpoint_url and slug in ("ollama", "comfyui", "nodered"):
        try:
            async with httpx.AsyncClient(timeout=2.5) as client:
                r = await client.get(integ.endpoint_url)
                integ.status = "Connected" if r.status_code < 500 else "Offline"
                integ.last_error = ""
                db.commit()
                return {"ok": True, "status": integ.status, "detail": f"HTTP {r.status_code} from {integ.endpoint_url}"}
        except Exception as exc:
            integ.status = "Offline"
            integ.last_error = f"Local service not reachable at {integ.endpoint_url}: {type(exc).__name__}"
            db.commit()
            return {"ok": False, "status": "Offline", "detail": integ.last_error}

    if not integ.encrypted_credentials:
        return {
            "ok": False,
            "status": integ.status,
            "detail": f"No authorized credentials configured for {integ.name}. Official credentials required.",
        }

    return {"ok": True, "status": integ.status, "detail": "Encrypted credentials present"}


class BrokerIQImportItem(BaseModel):
    external_id: str
    title: str
    sector: str
    society: str = ""
    property_type: str = "Independent Floor"
    listing_type: str = "Rent"
    bhk: str = "3 BHK"
    floor: str = "First Floor"
    furnishing: str = "Semi-Furnished"
    price_display: str = ""
    size_sqft: str = ""
    availability: str = "Available"
    amenities: list[str] = []
    verified_description: str = ""
    confidential_owner_contact: str = ""


@router.post("/integrations/brokeriq/import")
def brokeriq_import(
    items: list[BrokerIQImportItem],
    user: User = Depends(require_permission("create_project")),
    db: Session = Depends(get_db),
):
    """Authorized BrokerIQ property sync (masks confidential owner details from public/social outputs)."""
    imported = 0
    updated = 0
    for item in items:
        existing = db.query(PropertyListing).filter(PropertyListing.external_id == item.external_id).first()
        if existing:
            existing.title = item.title
            existing.sector = item.sector
            existing.society = item.society
            existing.property_type = item.property_type
            existing.listing_type = item.listing_type
            existing.bhk = item.bhk
            existing.floor = item.floor
            existing.furnishing = item.furnishing
            existing.price_display = item.price_display
            existing.size_sqft = item.size_sqft
            existing.availability = item.availability
            existing.amenities = item.amenities
            existing.verified_description = item.verified_description
            if item.confidential_owner_contact:
                existing.confidential_owner_note = f"[MASKED/INTERNAL] {item.confidential_owner_contact}"
            updated += 1
        else:
            db.add(
                PropertyListing(
                    external_id=item.external_id,
                    title=item.title,
                    sector=item.sector,
                    society=item.society,
                    property_type=item.property_type,
                    listing_type=item.listing_type,
                    bhk=item.bhk,
                    floor=item.floor,
                    furnishing=item.furnishing,
                    price_display=item.price_display,
                    size_sqft=item.size_sqft,
                    availability=item.availability,
                    amenities=item.amenities,
                    verified_description=item.verified_description,
                    confidential_owner_note=(
                        f"[MASKED/INTERNAL] {item.confidential_owner_contact}"
                        if item.confidential_owner_contact
                        else "Internal BrokerIQ Record"
                    ),
                )
            )
            imported += 1
    db.commit()
    log_audit(db, user.id, user.email, "brokeriq_import", "property", str(imported + updated), {"imported": imported, "updated": updated})
    return {"imported": imported, "updated": updated}


@router.get("/workflows/{wf_id}/nodered-export")
def export_nodered_flow(wf_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wf = db.query(WorkflowDefinition).filter(WorkflowDefinition.id == wf_id).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    tab_id = f"olive-tab-{wf.id}"
    edges_by_src: dict[str, list[str]] = {}
    for e in wf.edges or []:
        edges_by_src.setdefault(e["from"], []).append(e["to"])

    flow = [{"id": tab_id, "type": "tab", "label": wf.name, "disabled": False, "info": wf.description}]
    for n in wf.nodes or []:
        flow.append(
            {
                "id": f"nr-{wf.id}-{n['id']}",
                "type": "function" if n["type"] != "trigger" else "inject",
                "z": tab_id,
                "name": n["label"],
                "x": n.get("x", 100),
                "y": n.get("y", 100),
                "wires": [[f"nr-{wf.id}-{dst}" for dst in edges_by_src.get(n["id"], [])]],
            }
        )
    import json

    return Response(
        content=json.dumps(flow, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=olive_nodered_{wf.id}.json"},
    )


@router.get("/workflows/{wf_id}/comfyui-export")
def export_comfyui_graph(wf_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wf = db.query(WorkflowDefinition).filter(WorkflowDefinition.id == wf_id).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    comfy = {
        "olive_workflow_id": wf.id,
        "name": wf.name,
        "nodes": [
            {
                "id": idx + 1,
                "type": f"Olive_{n['type'].title().replace('_', '')}",
                "title": n["label"],
                "pos": [n.get("x", 100), n.get("y", 100)],
            }
            for idx, n in enumerate(wf.nodes or [])
        ],
    }
    import json

    return Response(
        content=json.dumps(comfy, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=olive_comfyui_{wf.id}.json"},
    )
