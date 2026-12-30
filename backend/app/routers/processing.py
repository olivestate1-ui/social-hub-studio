"""Media Processing, Property Reality Lock, Video Editor, Poster Designer, and Voice routes."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException
from PIL import Image
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, log_audit, require_permission
from app.models import BrandKit, IntegrationConfig, MediaAsset, PropertyListing, SocialPost, User
from app.services.media_engine import (
    analyze_property_image,
    correct_perspective_and_lens,
    enhance_audio_ffmpeg,
    enhance_property_image_conservative,
    generate_property_poster,
    generate_royalty_free_bgm,
    inpaint_object_cpu,
    mix_audio_tracks_ffmpeg,
    remove_background_cpu,
    render_comparison_video,
    render_graphic_canvas,
    render_ken_burns_reel,
    render_panorama_tour_video,
    render_video_editor_export,
    synthesize_voice_and_subtitles,
    verify_property_reality_lock,
)

router = APIRouter(prefix="/api", tags=["media-processing"])


class AnalyzeRequest(BaseModel):
    asset_id: int


class EnhanceRequest(BaseModel):
    asset_id: int
    lighting_strength: float = 0.5
    sharpness_strength: float = 0.35
    white_balance: bool = True
    depth_estimate_preview: bool = True


class RealityLockRequest(BaseModel):
    original_asset_id: int
    candidate_asset_id: int
    threshold: float = 0.72


class InpaintRequest(BaseModel):
    asset_id: int
    x_pct: float = 0.4
    y_pct: float = 0.4
    w_pct: float = 0.15
    h_pct: float = 0.15


class PosterRequest(BaseModel):
    asset_id: int
    property_id: int | None = None
    brand_kit_id: int = 1
    title: str = ""
    sector: str = ""
    bhk: str = ""
    price_display: str = ""
    listing_type: str = "Rent"
    preset: str = "instagram_portrait"
    output_format: str = "png"
    is_virtual_staging: bool = False


class DesignCanvasRequest(BaseModel):
    width: int = 1080
    height: int = 1080
    background_color: str = "#f5f7f0"
    layers: list[dict[str, Any]]
    output_format: str = "png"
    title: str = "Olive Graphic Design"


class ReelRequest(BaseModel):
    property_id: int | None = None
    asset_ids: list[int]
    title: str = ""
    subtitle_lines: list[str] = []
    price_display: str = ""
    aspect: str = "9:16"
    seconds_per_slide: float = 2.5
    fps: int = 24
    audio_asset_id: int | None = None
    output_format: str = "mp4"
    is_virtual_staging: bool = False


class VideoEditRequest(BaseModel):
    clip_asset_ids: list[int]
    trim_start: float = 0.0
    trim_duration: float = 0.0
    speed: float = 1.0
    brightness: float = 0.0
    contrast: float = 1.0
    saturation: float = 1.0
    stabilize: bool = False
    crop_aspect: str = "original"
    chroma_key_hex: str = ""
    watermark_text: str = ""
    resolution: str = "720p"
    output_format: str = "mp4"
    audio_asset_id: int | None = None
    title: str = "Edited Timeline Export"


class PerspectiveRequest(BaseModel):
    asset_id: int
    vertical_tilt: float = 0.05
    horizontal_tilt: float = 0.0


class ComparisonVideoRequest(BaseModel):
    property_a_id: int
    property_b_id: int
    duration_sec: float = 5.0


class PanoramaRequest(BaseModel):
    asset_id: int
    duration_sec: float = 5.0


class BulkPosterRequest(BaseModel):
    property_ids: list[int]
    preset: str = "instagram_portrait"
    output_format: str = "png"


class AudioEnhanceRequest(BaseModel):
    audio_asset_id: int
    denoise: bool = True
    normalize: bool = True


class AudioMixRequest(BaseModel):
    voice_asset_id: int
    bgm_asset_id: int
    bgm_volume: float = 0.2


class BGMRequest(BaseModel):
    duration_sec: float = 12.0
    mood: str = "warm"


class VoiceRequest(BaseModel):
    text: str
    voice_id: str = "en-IN-NeerjaNeural"
    rate: str = "+0%"
    engine: str = "edge-tts"
    property_id: int | None = None
    title: str = "Olive Voiceover"


class ScriptRequest(BaseModel):
    property_id: int
    language: str = "hinglish"
    platform: str = "Instagram Reel"


class CampaignKitRequest(BaseModel):
    language: str = "hinglish"
    voice_engine: str = "edge-tts"


def _register_asset(
    db: Session,
    title: str,
    media_type: str,
    category: str,
    file_path: str,
    mime_type: str,
    property_id: int | None = None,
    is_ai_generated: bool = False,
    is_virtual_staging: bool = False,
    reality_lock_score: float | None = None,
    reality_lock_passed: bool | None = None,
    meta: dict[str, Any] | None = None,
) -> MediaAsset:
    p = Path(file_path)
    w, h = 0, 0
    if media_type == "image" and p.exists():
        try:
            with Image.open(p) as im:
                w, h = im.size
        except Exception:
            pass
    a = MediaAsset(
        title=title,
        media_type=media_type,
        category=category,
        file_path=str(p),
        mime_type=mime_type,
        width=w,
        height=h,
        file_size_bytes=p.stat().st_size if p.exists() else 0,
        property_id=property_id,
        is_ai_generated=is_ai_generated,
        is_virtual_staging=is_virtual_staging,
        reality_lock_score=reality_lock_score,
        reality_lock_passed=reality_lock_passed,
        meta=meta or {},
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


@router.post("/media/analyze")
def analyze_media(req: AnalyzeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id).first()
    if not asset or asset.media_type != "image":
        raise HTTPException(status_code=404, detail="Image asset not found")
    return {"asset_id": asset.id, "analysis": analyze_property_image(asset.file_path)}


@router.post("/media/enhance")
def enhance_media(
    req: EnhanceRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id).first()
    if not asset or asset.media_type != "image":
        raise HTTPException(status_code=404, detail="Image asset not found")

    res = enhance_property_image_conservative(
        asset.file_path,
        lighting_strength=req.lighting_strength,
        sharpness_strength=req.sharpness_strength,
        white_balance=req.white_balance,
        depth_estimate_preview=req.depth_estimate_preview,
    )
    lock = res["reality_lock"]
    enhanced_asset = _register_asset(
        db,
        title=f"Enhanced - {asset.title}",
        media_type="image",
        category="render",
        file_path=res["output_path"],
        mime_type="image/jpeg",
        property_id=asset.property_id,
        reality_lock_score=lock["reality_lock_score"],
        reality_lock_passed=lock["passed"],
        meta={"source_asset_id": asset.id, "elapsed_ms": res["elapsed_ms"], "reality_lock": lock},
    )
    depth_asset_id = None
    if res["depth_preview_path"]:
        da = _register_asset(
            db,
            title=f"Depth Map (CPU Proxy) - {asset.title}",
            media_type="image",
            category="render",
            file_path=res["depth_preview_path"],
            mime_type="image/png",
            property_id=asset.property_id,
            meta={"source_asset_id": asset.id, "engine": "cpu-depth-proxy"},
        )
        depth_asset_id = da.id

    log_audit(db, user.id, user.email, "enhance_property_image", "media", str(enhanced_asset.id), lock)
    return {
        "enhanced_asset_id": enhanced_asset.id,
        "depth_asset_id": depth_asset_id,
        "reality_lock": lock,
        "elapsed_ms": res["elapsed_ms"],
    }


@router.post("/media/reality-lock")
def reality_lock_check(req: RealityLockRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orig = db.query(MediaAsset).filter(MediaAsset.id == req.original_asset_id).first()
    cand = db.query(MediaAsset).filter(MediaAsset.id == req.candidate_asset_id).first()
    if not orig or not cand:
        raise HTTPException(status_code=404, detail="Original or candidate asset missing")
    result = verify_property_reality_lock(orig.file_path, cand.file_path, threshold=req.threshold)
    cand.reality_lock_score = result["reality_lock_score"]
    cand.reality_lock_passed = result["passed"]
    db.commit()
    return result


@router.post("/media/remove-bg")
def remove_bg(req: AnalyzeRequest, user: User = Depends(require_permission("edit_media")), db: Session = Depends(get_db)):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id).first()
    if not asset or asset.media_type != "image":
        raise HTTPException(status_code=404, detail="Image asset not found")
    out_path = remove_background_cpu(asset.file_path)
    cutout = _register_asset(
        db,
        title=f"Cutout - {asset.title}",
        media_type="image",
        category="render",
        file_path=out_path,
        mime_type="image/png",
        property_id=asset.property_id,
        meta={"engine": "opencv-grabcut-cpu"},
    )
    return {"asset_id": cutout.id}


@router.post("/media/inpaint")
def inpaint_object(
    req: InpaintRequest,
    user: User = Depends(require_permission("edit_media")),
    db: Session = Depends(get_db),
):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id, MediaAsset.media_type == "image").first()
    if not asset:
        raise HTTPException(status_code=404, detail="Image asset not found")
    res = inpaint_object_cpu(asset.file_path, req.x_pct, req.y_pct, req.w_pct, req.h_pct)
    lock = res["reality_lock"]
    out = _register_asset(
        db,
        title=f"Object Cleaned - {asset.title}",
        media_type="image",
        category="render",
        file_path=res["output_path"],
        mime_type="image/jpeg",
        property_id=asset.property_id,
        reality_lock_score=lock["reality_lock_score"],
        reality_lock_passed=lock["passed"],
        meta=res,
    )
    return {"asset_id": out.id, **res}


@router.post("/media/perspective")
def perspective_correct(
    req: PerspectiveRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id).first()
    if not asset or asset.media_type != "image":
        raise HTTPException(status_code=404, detail="Image asset not found")
    res = correct_perspective_and_lens(asset.file_path, req.vertical_tilt, req.horizontal_tilt)
    lock = res["reality_lock"]
    out = _register_asset(
        db,
        title=f"Perspective Fixed - {asset.title}",
        media_type="image",
        category="render",
        file_path=res["output_path"],
        mime_type="image/jpeg",
        property_id=asset.property_id,
        reality_lock_score=lock["reality_lock_score"],
        reality_lock_passed=lock["passed"],
        meta=res,
    )
    return {"asset_id": out.id, **res}


@router.post("/studio/poster")
def create_poster(
    req: PosterRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Source photo asset not found")
    brand = db.query(BrandKit).filter(BrandKit.id == req.brand_kit_id).first() or db.query(BrandKit).first()
    prop = db.query(PropertyListing).filter(PropertyListing.id == (req.property_id or asset.property_id)).first()

    res = generate_property_poster(
        image_path=asset.file_path,
        title=req.title or (prop.title if prop else "Olive Estate Property"),
        sector=req.sector or (prop.sector if prop else "Gurgaon"),
        bhk=req.bhk or (prop.bhk if prop else "Verified Residence"),
        price_display=req.price_display or (prop.price_display if prop else "Price on Request"),
        listing_type=req.listing_type or (prop.listing_type if prop else "Rent"),
        brand_name="OLIVE ESTATE",
        tagline=brand.tagline if brand else "Your Gateway to Gurgaon Real Estate.",
        primary_color=brand.primary_color if brand else "#42562e",
        secondary_color=brand.secondary_color if brand else "#d4af37",
        contact_phone=brand.contact_phone if brand else "",
        website=brand.website if brand else "",
        preset=req.preset,
        output_format=req.output_format,
        is_virtual_staging=req.is_virtual_staging,
    )
    poster_asset = _register_asset(
        db,
        title=f"Poster ({req.preset}) - {req.title or (prop.title if prop else asset.title)}",
        media_type="image",
        category="virtual_staging" if req.is_virtual_staging else "poster",
        file_path=res["output_path"],
        mime_type=f"image/{'jpeg' if res['format'] in ('jpg','jpeg') else res['format']}",
        property_id=prop.id if prop else asset.property_id,
        is_ai_generated=req.is_virtual_staging,
        is_virtual_staging=req.is_virtual_staging,
        meta=res,
    )
    log_audit(db, user.id, user.email, "generate_poster", "media", str(poster_asset.id), res)
    return {"asset_id": poster_asset.id, **res}


@router.post("/studio/bulk-posters")
def bulk_posters(
    req: BulkPosterRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    brand = db.query(BrandKit).filter(BrandKit.is_default.is_(True)).first()
    results = []
    for pid in req.property_ids[:15]:
        prop = db.query(PropertyListing).filter(PropertyListing.id == pid).first()
        if not prop:
            continue
        img = db.query(MediaAsset).filter(MediaAsset.property_id == prop.id, MediaAsset.media_type == "image").first()
        if not img:
            continue
        res = generate_property_poster(
            image_path=img.file_path,
            title=prop.title,
            sector=prop.sector,
            bhk=prop.bhk,
            price_display=prop.price_display,
            listing_type=prop.listing_type,
            brand_name="OLIVE ESTATE",
            tagline=brand.tagline if brand else "Your Gateway to Gurgaon Real Estate.",
            primary_color=brand.primary_color if brand else "#42562e",
            secondary_color=brand.secondary_color if brand else "#d4af37",
            preset=req.preset,
            output_format=req.output_format,
        )
        asset = _register_asset(
            db,
            title=f"Bulk Poster - {prop.title}",
            media_type="image",
            category="poster",
            file_path=res["output_path"],
            mime_type=f"image/{'jpeg' if res['format'] in ('jpg','jpeg') else res['format']}",
            property_id=prop.id,
            meta=res,
        )
        results.append({"property_id": prop.id, "asset_id": asset.id, "title": prop.title})
    log_audit(db, user.id, user.email, "bulk_posters", "media", str(len(results)), {"count": len(results)})
    return {"generated": results, "count": len(results)}


@router.post("/studio/design-export")
def export_graphic_design(
    req: DesignCanvasRequest,
    user: User = Depends(require_permission("edit_media")),
    db: Session = Depends(get_db),
):
    resolved_layers = []
    for layer in req.layers:
        copy_l = dict(layer)
        if copy_l.get("asset_id"):
            a = db.query(MediaAsset).filter(MediaAsset.id == int(copy_l["asset_id"])).first()
            if a:
                copy_l["file_path"] = a.file_path
        resolved_layers.append(copy_l)

    res = render_graphic_canvas(req.width, req.height, req.background_color, resolved_layers, req.output_format)
    asset = _register_asset(
        db,
        title=req.title,
        media_type="image",
        category="poster",
        file_path=res["output_path"],
        mime_type=f"image/{'jpeg' if res['format'] in ('jpg','jpeg') else res['format']}",
        meta=res,
    )
    return {"asset_id": asset.id, **res}


@router.post("/studio/reel")
def create_property_reel(
    req: ReelRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    assets = db.query(MediaAsset).filter(MediaAsset.id.in_(req.asset_ids)).all()
    if not assets:
        raise HTTPException(status_code=400, detail="Select at least one verified property image")

    prop = db.query(PropertyListing).filter(PropertyListing.id == req.property_id).first() if req.property_id else None
    brand = db.query(BrandKit).filter(BrandKit.is_default.is_(True)).first()
    audio_path = None
    if req.audio_asset_id:
        aud = db.query(MediaAsset).filter(MediaAsset.id == req.audio_asset_id).first()
        if aud:
            audio_path = aud.file_path

    res = render_ken_burns_reel(
        image_paths=[a.file_path for a in assets if a.media_type == "image"],
        title=req.title or (prop.title if prop else "Olive Estate Showcase"),
        subtitle_lines=req.subtitle_lines or [
            f"{prop.bhk} • {prop.sector}, Gurgaon" if prop else "Verified Property Walkthrough",
            f"{prop.furnishing} • {prop.property_type}" if prop else "Actual Property Photography",
        ],
        price_display=req.price_display or (prop.price_display if prop else ""),
        brand_tagline=brand.tagline if brand else "Your Gateway to Gurgaon Real Estate.",
        aspect=req.aspect,
        seconds_per_slide=req.seconds_per_slide,
        fps=req.fps,
        audio_path=audio_path,
        output_format=req.output_format,
        is_virtual_staging=req.is_virtual_staging,
    )
    reel_asset = _register_asset(
        db,
        title=f"Reel ({req.aspect}) - {req.title or (prop.title if prop else 'Showcase')}",
        media_type="video",
        category="virtual_staging" if req.is_virtual_staging else "render",
        file_path=res["output_path"],
        mime_type=f"video/{req.output_format}",
        property_id=prop.id if prop else None,
        is_ai_generated=req.is_virtual_staging,
        is_virtual_staging=req.is_virtual_staging,
        reality_lock_score=1.0 if not req.is_virtual_staging else None,
        reality_lock_passed=True if not req.is_virtual_staging else None,
        meta=res,
    )
    reel_asset.duration_sec = res["duration_sec"]
    db.commit()
    log_audit(db, user.id, user.email, "render_property_reel", "media", str(reel_asset.id), res)
    return {"asset_id": reel_asset.id, **res}


@router.post("/studio/comparison-video")
def comparison_video(
    req: ComparisonVideoRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    pa = db.query(PropertyListing).filter(PropertyListing.id == req.property_a_id).first()
    pb = db.query(PropertyListing).filter(PropertyListing.id == req.property_b_id).first()
    if not pa or not pb:
        raise HTTPException(status_code=404, detail="Both properties must exist")
    ia = db.query(MediaAsset).filter(MediaAsset.property_id == pa.id, MediaAsset.media_type == "image").first()
    ib = db.query(MediaAsset).filter(MediaAsset.property_id == pb.id, MediaAsset.media_type == "image").first()
    if not ia or not ib:
        raise HTTPException(status_code=400, detail="Both properties need at least one photo")
    res = render_comparison_video(
        ia.file_path,
        ib.file_path,
        pa.title,
        pb.title,
        pa.price_display,
        pb.price_display,
        duration_sec=req.duration_sec,
    )
    out = _register_asset(
        db,
        title=f"Comparison: {pa.sector} vs {pb.sector}",
        media_type="video",
        category="render",
        file_path=res["output_path"],
        mime_type="video/mp4",
        meta=res,
    )
    return {"asset_id": out.id, **res}


@router.post("/studio/panorama-tour")
def panorama_tour(
    req: PanoramaRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    asset = db.query(MediaAsset).filter(MediaAsset.id == req.asset_id, MediaAsset.media_type == "image").first()
    if not asset:
        raise HTTPException(status_code=404, detail="Image asset not found")
    prop = db.query(PropertyListing).filter(PropertyListing.id == asset.property_id).first() if asset.property_id else None
    res = render_panorama_tour_video(
        asset.file_path,
        title=prop.title if prop else asset.title,
        subtitle=f"{prop.bhk} • {prop.sector} • Olive Estate" if prop else "Olive Estate Panoramic Walkthrough",
        duration_sec=req.duration_sec,
    )
    out = _register_asset(
        db,
        title=f"360 Sweep - {prop.title if prop else asset.title}",
        media_type="video",
        category="render",
        file_path=res["output_path"],
        mime_type="video/mp4",
        property_id=asset.property_id,
        meta=res,
    )
    return {"asset_id": out.id, **res}


@router.post("/studio/video-edit")
def video_edit_export(
    req: VideoEditRequest,
    user: User = Depends(require_permission("edit_media")),
    db: Session = Depends(get_db),
):
    clips = db.query(MediaAsset).filter(MediaAsset.id.in_(req.clip_asset_ids)).all()
    if not clips:
        raise HTTPException(status_code=404, detail="Video clip asset not found")
    audio_path = None
    if req.audio_asset_id:
        aud = db.query(MediaAsset).filter(MediaAsset.id == req.audio_asset_id).first()
        if aud:
            audio_path = aud.file_path

    res = render_video_editor_export(
        clip_paths=[c.file_path for c in clips],
        trim_start=req.trim_start,
        trim_duration=req.trim_duration,
        speed=req.speed,
        brightness=req.brightness,
        contrast=req.contrast,
        saturation=req.saturation,
        stabilize=req.stabilize,
        crop_aspect=req.crop_aspect,
        chroma_key_hex=req.chroma_key_hex,
        watermark_text=req.watermark_text,
        resolution=req.resolution,
        output_format=req.output_format,
        audio_mix_path=audio_path,
    )
    out_asset = _register_asset(
        db,
        title=req.title,
        media_type="video",
        category="render",
        file_path=res["output_path"],
        mime_type=f"video/{res['format']}",
        meta=res,
    )
    return {"asset_id": out_asset.id, **res}


@router.post("/studio/voice")
async def generate_voiceover(
    req: VoiceRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    res = await synthesize_voice_and_subtitles(req.text, req.voice_id, req.rate, req.engine)
    mime = "audio/mpeg" if res["audio_path"].endswith(".mp3") else "audio/wav"
    audio_asset = _register_asset(
        db,
        title=req.title,
        media_type="audio",
        category="voiceover",
        file_path=res["audio_path"],
        mime_type=mime,
        property_id=req.property_id,
        meta={"voice_id": req.voice_id, "engine_used": res["engine_used"], "srt_path": res["srt_path"]},
    )
    srt_text = Path(res["srt_path"]).read_text(encoding="utf-8") if Path(res["srt_path"]).exists() else ""
    return {"asset_id": audio_asset.id, "srt": srt_text, **res}


@router.post("/studio/generate-bgm")
def generate_bgm(
    req: BGMRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    res = generate_royalty_free_bgm(req.duration_sec, req.mood)
    mime = "audio/mpeg" if res["output_path"].endswith(".mp3") else "audio/wav"
    out = _register_asset(
        db,
        title=f"Royalty-Free BGM ({req.mood}, {int(res['duration_sec'])}s)",
        media_type="audio",
        category="voiceover",
        file_path=res["output_path"],
        mime_type=mime,
        meta={"license": "Royalty-Free CPU Synth", **res},
    )
    return {"asset_id": out.id, **res}


@router.post("/studio/audio-enhance")
def audio_enhance(
    req: AudioEnhanceRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    aud = db.query(MediaAsset).filter(MediaAsset.id == req.audio_asset_id, MediaAsset.media_type == "audio").first()
    if not aud:
        raise HTTPException(status_code=404, detail="Audio asset not found")
    res = enhance_audio_ffmpeg(aud.file_path, req.denoise, req.normalize)
    out = _register_asset(
        db,
        title=f"Denoised & Leveled - {aud.title}",
        media_type="audio",
        category="voiceover",
        file_path=res["output_path"],
        mime_type="audio/mpeg",
        property_id=aud.property_id,
        meta=res,
    )
    return {"asset_id": out.id, **res}


@router.post("/studio/audio-mix")
def audio_mix(
    req: AudioMixRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    vo = db.query(MediaAsset).filter(MediaAsset.id == req.voice_asset_id, MediaAsset.media_type == "audio").first()
    bgm = db.query(MediaAsset).filter(MediaAsset.id == req.bgm_asset_id, MediaAsset.media_type == "audio").first()
    if not vo or not bgm:
        raise HTTPException(status_code=404, detail="Voice and BGM audio assets required")
    res = mix_audio_tracks_ffmpeg(vo.file_path, bgm.file_path, req.bgm_volume)
    out = _register_asset(
        db,
        title=f"Mixed Track - {vo.title}",
        media_type="audio",
        category="voiceover",
        file_path=res["output_path"],
        mime_type="audio/mpeg",
        property_id=vo.property_id,
        meta=res,
    )
    return {"asset_id": out.id, **res}


@router.post("/studio/script")
async def generate_property_script(
    req: ScriptRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prop = db.query(PropertyListing).filter(PropertyListing.id == req.property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")

    ollama = db.query(IntegrationConfig).filter(IntegrationConfig.slug == "ollama").first()
    prompt = (
        f"Write a short, realistic 25-second {req.platform} voice-over script in {req.language} for Olive Estate Gurgaon. "
        f"ONLY mention verified details: {prop.bhk} {prop.property_type} in {prop.sector}, Gurgaon, "
        f"{prop.furnishing}, {prop.price_display}. Do NOT invent swimming pools, gyms, or extra rooms. "
        f"End with tagline: Your Gateway to Gurgaon Real Estate."
    )
    if ollama and ollama.endpoint_url:
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                r = await client.post(
                    f"{ollama.endpoint_url.rstrip('/')}/api/generate",
                    json={"model": "qwen2.5:7b", "prompt": prompt, "stream": False},
                )
                if r.status_code == 200 and r.json().get("response"):
                    return {
                        "script": r.json()["response"].strip(),
                        "engine": "ollama-qwen2.5",
                        "caption": f"{prop.bhk} {prop.property_type} in {prop.sector}, Gurgaon | {prop.price_display}. DM Olive Estate to schedule a verified site visit.",
                        "hashtags": f"#OliveEstate #GurgaonRealEstate #{prop.sector.replace(' ', '')} #GurgaonHomes #PropertyInGurgaon",
                    }
        except Exception:
            pass

    if req.language == "hindi":
        script = (
            f"नमस्ते! Olive Estate आपके लिए लेकर आया है {prop.sector}, गुरुग्राम में एक शानदार {prop.bhk} {prop.property_type}। "
            f"यह {prop.furnishing} प्रॉपर्टी {prop.price_display} पर उपलब्ध है। "
            f"असली फोटो और वेरिफाइड साइट विजिट के लिए आज ही Olive Estate से संपर्क करें। "
            f"Olive Estate — Your Gateway to Gurgaon Real Estate."
        )
    elif req.language == "hinglish":
        script = (
            f"Looking for a verified home in {prop.sector}, Gurgaon? "
            f"Olive Estate present karta hai yeh spacious {prop.bhk} {prop.property_type}, {prop.furnishing} condition mein, sirf {prop.price_display} par. "
            f"Jo aap dekh rahe hain wahi actual layout hai — zero fake edits. "
            f"Aaj hi site visit book karein with Olive Estate — Your Gateway to Gurgaon Real Estate."
        )
    else:
        script = (
            f"Welcome to this verified {prop.bhk} {prop.property_type} in {prop.sector}, Gurgaon, presented by Olive Estate. "
            f"Available in {prop.furnishing} condition at {prop.price_display}, every frame reflects the actual on-site layout. "
            f"Connect with Olive Estate today — Your Gateway to Gurgaon Real Estate."
        )

    return {
        "script": script,
        "engine": "olive-verified-template",
        "caption": f"Verified {prop.bhk} {prop.property_type} in {prop.sector}, Gurgaon • {prop.price_display} • Olive Estate: Your Gateway to Gurgaon Real Estate.",
        "hashtags": f"#OliveEstate #GurgaonRealEstate #{prop.sector.replace(' ', '')} #BuilderFloorGurgaon #VerifiedProperty",
    }


@router.post("/properties/{property_id}/campaign-kit")
async def generate_employee_campaign_kit(
    property_id: int,
    req: CampaignKitRequest,
    user: User = Depends(require_permission("render_cpu")),
    db: Session = Depends(get_db),
):
    """1-Click Employee Workflow: IG Reel, WhatsApp Creative, Poster, Voice-Over, Captions & Approval Drafts."""
    prop = db.query(PropertyListing).filter(PropertyListing.id == property_id).first()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")

    imgs = (
        db.query(MediaAsset)
        .filter(MediaAsset.property_id == prop.id, MediaAsset.media_type == "image")
        .limit(5)
        .all()
    )
    if not imgs:
        raise HTTPException(status_code=400, detail="Property has no verified photos")

    brand = db.query(BrandKit).filter(BrandKit.is_default.is_(True)).first()
    scr = await generate_property_script(ScriptRequest(property_id=prop.id, language=req.language, platform="Instagram Reel"), user, db)

    vo_res = await synthesize_voice_and_subtitles(scr["script"], "en-IN-NeerjaNeural", "+0%", req.voice_engine)
    vo_mime = "audio/mpeg" if vo_res["audio_path"].endswith(".mp3") else "audio/wav"
    vo_asset = _register_asset(
        db,
        title=f"Kit VO - {prop.title}",
        media_type="audio",
        category="voiceover",
        file_path=vo_res["audio_path"],
        mime_type=vo_mime,
        property_id=prop.id,
        meta=vo_res,
    )

    ig_poster = generate_property_poster(
        imgs[0].file_path,
        prop.title,
        prop.sector,
        prop.bhk,
        prop.price_display,
        prop.listing_type,
        tagline=brand.tagline if brand else "Your Gateway to Gurgaon Real Estate.",
        preset="instagram_portrait",
    )
    ig_asset = _register_asset(db, f"Kit IG Poster - {prop.title}", "image", "poster", ig_poster["output_path"], "image/png", prop.id, meta=ig_poster)

    wa_poster = generate_property_poster(
        imgs[0].file_path,
        prop.title,
        prop.sector,
        prop.bhk,
        prop.price_display,
        prop.listing_type,
        tagline=brand.tagline if brand else "Your Gateway to Gurgaon Real Estate.",
        preset="whatsapp_status",
    )
    wa_asset = _register_asset(db, f"Kit WhatsApp - {prop.title}", "image", "poster", wa_poster["output_path"], "image/png", prop.id, meta=wa_poster)

    reel_res = render_ken_burns_reel(
        [i.file_path for i in imgs],
        prop.title,
        [f"{prop.bhk} • {prop.sector}, Gurgaon", prop.price_display],
        prop.price_display,
        aspect="9:16",
        seconds_per_slide=2.0,
        fps=20,
        audio_path=vo_res["audio_path"],
    )
    reel_asset = _register_asset(
        db,
        f"Kit 9:16 Reel - {prop.title}",
        "video",
        "render",
        reel_res["output_path"],
        "video/mp4",
        prop.id,
        reality_lock_score=1.0,
        reality_lock_passed=True,
        meta=reel_res,
    )

    drafts = []
    for plat, media_id in [("Instagram", reel_asset.id), ("Facebook", ig_asset.id), ("YouTube", reel_asset.id)]:
        sp = SocialPost(
            platform=plat,
            title=f"{prop.title} ({plat})",
            caption=scr["caption"],
            hashtags=scr["hashtags"],
            media_asset_id=media_id,
            property_id=prop.id,
            approval_status="pending_approval",
            publish_status="not_published",
        )
        db.add(sp)
        db.flush()
        drafts.append({"id": sp.id, "platform": plat, "approval_status": sp.approval_status})

    db.commit()
    log_audit(db, user.id, user.email, "generate_campaign_kit", "property", str(prop.id), {"reel_asset_id": reel_asset.id})
    return {
        "property_id": prop.id,
        "ig_poster_asset_id": ig_asset.id,
        "whatsapp_asset_id": wa_asset.id,
        "voiceover_asset_id": vo_asset.id,
        "reel_asset_id": reel_asset.id,
        "script": scr["script"],
        "caption": scr["caption"],
        "hashtags": scr["hashtags"],
        "social_drafts": drafts,
    }
