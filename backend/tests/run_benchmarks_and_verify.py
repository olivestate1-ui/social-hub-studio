"""Real Property Benchmark (10+ real Gurgaon images + real MP4 video) & Zero-Cost Compliance Suite."""
from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.core.database import Base, SessionLocal, engine
from app.main import app
from app.models import DevelopmentLogEntry, MediaAsset, PropertyListing
from app.seed import seed_database
from app.services.media_engine import (
    analyze_property_image,
    enhance_property_image_conservative,
    generate_property_poster,
    render_ken_burns_reel,
    render_video_editor_export,
    synthesize_voice_and_subtitles,
    verify_property_reality_lock,
)


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)

    # 1. Select 10 representative real property photographs across distinct Gurgaon properties
    props = db.query(PropertyListing).order_by(PropertyListing.id.asc()).all()
    sample_images: list[tuple[PropertyListing, MediaAsset]] = []
    for p in props:
        img = (
            db.query(MediaAsset)
            .filter(MediaAsset.property_id == p.id, MediaAsset.media_type == "image")
            .first()
        )
        if img and Path(img.file_path).exists():
            sample_images.append((p, img))
        if len(sample_images) >= 10:
            break

    sample_video = (
        db.query(MediaAsset)
        .filter(MediaAsset.media_type == "video")
        .first()
    )

    print(f"Benchmarking {len(sample_images)} real Gurgaon property photographs...")
    benchmark_rows = []
    for prop, asset in sample_images:
        pre = analyze_property_image(asset.file_path)
        enh = enhance_property_image_conservative(
            asset.file_path,
            lighting_strength=0.45,
            sharpness_strength=0.35,
            white_balance=True,
            depth_estimate_preview=True,
        )
        post = analyze_property_image(enh["output_path"])
        lock = enh["reality_lock"]
        benchmark_rows.append(
            {
                "property": prop.title,
                "sector": prop.sector,
                "asset": asset.title,
                "orig_quality": pre["quality_score"],
                "post_quality": post["quality_score"],
                "ssim": lock["ssim"],
                "edge_iou": lock["edge_iou"],
                "reality_lock_score": lock["reality_lock_score"],
                "reality_lock_passed": lock["passed"],
                "elapsed_ms": enh["elapsed_ms"],
            }
        )
        assert lock["passed"], f"Reality Lock failed on conservative enhance for {asset.title}: {lock}"

    # 2. Negative Reality Lock test: heavily distorted/corrupted synthetic image MUST be rejected!
    orig_img = cv2.imread(sample_images[0][1].file_path)
    distorted = np.zeros_like(orig_img)
    cv2.circle(distorted, (distorted.shape[1] // 2, distorted.shape[0] // 2), 90, (0, 200, 255), -1)
    bad_path = Path(__file__).parent / "_tmp_distorted.jpg"
    cv2.imwrite(str(bad_path), distorted)
    bad_lock = verify_property_reality_lock(sample_images[0][1].file_path, str(bad_path))
    bad_path.unlink(missing_ok=True)
    assert not bad_lock["passed"], "Reality Lock MUST reject distorted/invented image!"
    print(f"Negative Reality Lock rejection verified: score={bad_lock['reality_lock_score']} passed={bad_lock['passed']}")

    # 3. Benchmark Poster + Voice + Reel on real property data
    p0, a0 = sample_images[0]
    poster = generate_property_poster(
        image_path=a0.file_path,
        title=p0.title,
        sector=p0.sector,
        bhk=p0.bhk,
        price_display=p0.price_display,
        listing_type=p0.listing_type,
    )
    assert Path(poster["output_path"]).exists()

    vo = asyncio.run(
        synthesize_voice_and_subtitles(
            f"Welcome to {p0.title} in {p0.sector}, Gurgaon. Olive Estate — Your Gateway to Gurgaon Real Estate.",
            voice_id="en-IN-NeerjaNeural",
            engine="sapi5-offline",  # test offline zero-network deterministic path
        )
    )
    assert Path(vo["audio_path"]).exists() and Path(vo["srt_path"]).exists()

    reel = render_ken_burns_reel(
        image_paths=[a.file_path for _, a in sample_images[:3]],
        title=p0.title,
        subtitle_lines=[f"{p0.bhk} • {p0.sector}, Gurgaon", p0.price_display],
        price_display=p0.price_display,
        aspect="9:16",
        seconds_per_slide=1.5,
        fps=20,
        audio_path=vo["audio_path"],
    )
    assert Path(reel["output_path"]).exists() and reel["file_size_bytes"] > 10000

    # 4. Real MP4 video editor test if real property video exists
    video_edit_res = None
    if sample_video and Path(sample_video.file_path).exists():
        video_edit_res = render_video_editor_export(
            clip_paths=[sample_video.file_path],
            trim_start=0.0,
            trim_duration=2.0,
            speed=1.0,
            contrast=1.05,
            resolution="720p",
            output_format="mp4",
        )
        assert Path(video_edit_res["output_path"]).exists()

    # 5. API Security, RBAC, Approval Gate, and Zero-Cost Compliance Tests
    with TestClient(app) as client:
        # Unauthenticated blocked
        r = client.get("/api/dashboard/summary")
        assert r.status_code == 401

        # Super Admin login
        login_admin = client.post(
            "/api/auth/login",
            json={"email": "admin@oliveestate.in", "password": "OliveStudio@2026"},
        )
        assert login_admin.status_code == 200
        admin_hdr = {"Authorization": f"Bearer {login_admin.json()['access_token']}"}

        # Viewer login -> RBAC blocked from creating social post or modifying team
        login_viewer = client.post(
            "/api/auth/login",
            json={"email": "viewer@oliveestate.in", "password": "OliveViewer@2026"},
        )
        assert login_viewer.status_code == 200
        viewer_hdr = {"Authorization": f"Bearer {login_viewer.json()['access_token']}"}
        assert client.post(
            "/api/social/posts",
            headers=viewer_hdr,
            json={"platform": "Instagram", "title": "Test"},
        ).status_code == 403

        # Zero-cost compliance: X (paid API) blocked; GCP Vertex blocked
        assert client.post(
            "/api/social/posts",
            headers=admin_hdr,
            json={"platform": "X", "title": "Paid API test"},
        ).status_code == 400
        assert client.post(
            "/api/gpu/providers/gcp-vertex-paid/configure",
            headers=admin_hdr,
            json={"token": "fake"},
        ).status_code == 400

        # Approval gate test: unapproved post CANNOT be published
        post_res = client.post(
            "/api/social/posts",
            headers=admin_hdr,
            json={"platform": "Instagram", "title": "Gate Check", "caption": "Olive Estate Gurgaon"},
        )
        assert post_res.status_code == 200
        post_id = post_res.json()["id"]
        pub_unapproved = client.post(f"/api/social/posts/{post_id}/publish", headers=admin_hdr)
        assert pub_unapproved.status_code == 403

        # GPU job dispatch -> honest Manual Execution Required + notebook download
        job_res = client.post(
            "/api/gpu/jobs",
            headers=admin_hdr,
            json={"task_type": "text_to_video", "model_key": "wan2.1-t2v-1.3b", "payload": {"prompt": "Test Gurgaon balcony"}},
        )
        assert job_res.status_code == 200
        assert job_res.json()["status"] in ("manual_required", "paused_quota", "queued")

    # Record benchmark summary into DevelopmentLogEntry
    avg_ssim = round(sum(r["ssim"] for r in benchmark_rows) / len(benchmark_rows), 4)
    avg_score = round(sum(r["reality_lock_score"] for r in benchmark_rows) / len(benchmark_rows), 4)
    avg_ms = round(sum(r["elapsed_ms"] for r in benchmark_rows) / len(benchmark_rows), 1)
    summary = {
        "photos_benchmarked": len(benchmark_rows),
        "all_reality_lock_passed": True,
        "negative_distortion_rejected": True,
        "avg_ssim": avg_ssim,
        "avg_reality_lock_score": avg_score,
        "avg_enhance_ms": avg_ms,
        "poster_ms": poster["elapsed_ms"],
        "reel_ms": reel["elapsed_ms"],
        "reel_bytes": reel["file_size_bytes"],
        "voice_engine": vo["engine_used"],
        "video_editor_ms": video_edit_res["elapsed_ms"] if video_edit_res else None,
        "rows": benchmark_rows,
    }
    db.add(
        DevelopmentLogEntry(
            category="benchmark",
            title="10-Property Real Gurgaon Media & Zero-Cost Compliance Benchmark",
            status="passed",
            details=summary,
        )
    )
    db.commit()
    db.close()

    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=2))
    print("ALL BENCHMARKS & ZERO-COST COMPLIANCE CHECKS PASSED.")


if __name__ == "__main__":
    main()
