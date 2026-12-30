"""End-to-end verification for Social Hub Phase 1 Vertical Slice & Safety Rules."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.core.config import get_ffmpeg_exe
from app.main import app


def _make_sample_mp4(dest: Path) -> Path:
    ffmpeg = get_ffmpeg_exe()
    assert ffmpeg, "FFmpeg executable is required for Video Studio test"
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "lavfi",
        "-i",
        "testsrc=duration=4:size=1280x720:rate=24",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=440:duration=4",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-shortest",
        str(dest),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0 and dest.exists(), f"Failed to synthesize test MP4: {proc.stderr[-300:]}"
    return dest


def main():
    tmp_mp4 = Path(__file__).parent / "_tmp_social_hub_test.mp4"
    _make_sample_mp4(tmp_mp4)
    created_test_brand_id = None

    try:
        with TestClient(app) as client:
            # 1. Google Sign-In honesty check (no secret leak, no fake login when unconfigured)
            g_cfg = client.get("/api/auth/google/config")
            assert g_cfg.status_code == 200
            g_data = g_cfg.json()
            assert g_data["identity_only"] is True
            assert "client_secret" not in g_data
            assert "secret_value" not in g_data
            if not g_data["configured"]:
                assert "setup_message" in g_data and g_data["setup_message"]
                assert client.get("/api/auth/google/start").status_code == 503

            # Login as Super Admin (Owner) and Reviewer (Approver)
            adm_login = client.post(
                "/api/auth/login",
                json={"email": "admin@oliveestate.in", "password": "OliveStudio@2026"},
            )
            assert adm_login.status_code == 200
            adm_hdr = {"Authorization": f"Bearer {adm_login.json()['access_token']}"}

            rev_login = client.post(
                "/api/auth/login",
                json={"email": "reviewer@oliveestate.in", "password": "OliveReview@2026"},
            )
            assert rev_login.status_code == 200
            rev_hdr = {"Authorization": f"Bearer {rev_login.json()['access_token']}"}

            # 2. Mode check (Demo or Hybrid when live OAuth connections exist)
            mode = client.get("/api/hub/mode").json()
            assert mode["mode"] in ("demo", "hybrid")
            assert ("nothing is published" in mode["mode_label"].lower()) or ("live oauth" in mode["mode_label"].lower())

            # 3. Initial brands Olive Estate & GoOlivo exist + create 3rd+ brand (unlimited)
            brands = client.get("/api/hub/brands", headers=adm_hdr).json()["brands"]
            brand_names = {b["name"] for b in brands}
            assert "Olive Estate" in brand_names and "GoOlivo" in brand_names
            olive_id = next(b["id"] for b in brands if b["name"] == "Olive Estate")
            goolivo_id = next(b["id"] for b in brands if b["name"] == "GoOlivo")

            new_brand_resp = client.post(
                "/api/hub/brands",
                headers=adm_hdr,
                json={
                    "name": "Test Brand Horizon",
                    "tagline": "Crafted Brand Stories",
                    "primary_color": "#1e3a5f",
                    "secondary_color": "#f59e0b",
                    "website": "https://example.com",
                    "timezone": "Asia/Kolkata",
                    "cta_text": "Learn more today",
                    "brand_voice": "Clear and factual",
                },
            )
            assert new_brand_resp.status_code == 200, new_brand_resp.text
            test_brand_id = new_brand_resp.json()["brand"]["id"]
            created_test_brand_id = test_brand_id

            # Archive & restore check
            assert client.post(f"/api/hub/brands/{test_brand_id}/archive", headers=adm_hdr).status_code == 200
            active_ids = {b["id"] for b in client.get("/api/hub/brands", headers=adm_hdr).json()["brands"]}
            assert test_brand_id not in active_ids
            assert client.post(f"/api/hub/brands/{test_brand_id}/restore", headers=adm_hdr).status_code == 200

            # 4. Media Library & Rights validation
            # Must block when rights_confirmed is False
            with tmp_mp4.open("rb") as f:
                blocked_up = client.post(
                    f"/api/hub/brands/{test_brand_id}/media/upload",
                    headers=adm_hdr,
                    files={"file": ("sample.mp4", f, "video/mp4")},
                    data={
                        "title": "Unconfirmed Video",
                        "commercial_use": "true",
                        "editing_permitted": "true",
                        "rights_confirmed": "false",
                    },
                )
            assert blocked_up.status_code == 400

            # Must block third-party Pinterest URL without commercial + editing permission
            with tmp_mp4.open("rb") as f:
                pin_blocked = client.post(
                    f"/api/hub/brands/{test_brand_id}/media/upload",
                    headers=adm_hdr,
                    files={"file": ("pin.mp4", f, "video/mp4")},
                    data={
                        "title": "Pinterest Clip",
                        "source_url": "https://www.pinterest.com/pin/12345/",
                        "commercial_use": "false",
                        "editing_permitted": "true",
                        "rights_confirmed": "true",
                    },
                )
            assert pin_blocked.status_code == 400

            # Valid licensed video upload
            with tmp_mp4.open("rb") as f:
                up = client.post(
                    f"/api/hub/brands/{test_brand_id}/media/upload",
                    headers=adm_hdr,
                    files={"file": ("licensed_clip.mp4", f, "video/mp4")},
                    data={
                        "title": "Licensed Harvest Clip",
                        "folder": "Campaigns",
                        "tags": "launch,vertical",
                        "product_name": "Olive Oil 500ml",
                        "occasion": "Launch",
                        "source_url": "https://example.com/studio-original",
                        "creator_source": "In-house Camera",
                        "commercial_use": "true",
                        "editing_permitted": "true",
                        "license_expiry": "2028-12-31T00:00:00",
                        "rights_confirmed": "true",
                    },
                )
            assert up.status_code == 200, up.text
            up_data = up.json()
            assert up_data["rights_status"] == "verified"
            orig_asset_id = up_data["id"]

            # Brand isolation check: Olive Estate & GoOlivo must NOT see test_brand_id's asset
            olive_media_ids = {a["id"] for a in client.get(f"/api/hub/brands/{olive_id}/media", headers=adm_hdr).json()["assets"]}
            goolivo_media_ids = {a["id"] for a in client.get(f"/api/hub/brands/{goolivo_id}/media", headers=adm_hdr).json()["assets"]}
            assert orig_asset_id not in olive_media_ids
            assert orig_asset_id not in goolivo_media_ids

            # 5. Video Studio: Trim, 9:16 crop, watermark, subtitle cue, audio fade -> Render & Play check
            render_resp = client.post(
                f"/api/hub/brands/{test_brand_id}/video-studio/render",
                headers=adm_hdr,
                json={
                    "source_asset_id": orig_asset_id,
                    "title": "Vertical Reel v1",
                    "trim_start": 0.5,
                    "trim_end": 3.0,
                    "aspect_ratio": "9:16",
                    "platform_preset": "instagram_reel",
                    "text_overlay": "Brand Launch Reel",
                    "text_position": "top",
                    "text_start": 0.0,
                    "text_end": 2.0,
                    "watermark_text": "TEST BRAND HORIZON",
                    "watermark_opacity": 0.75,
                    "subtitle_cues": [{"start": 0.2, "end": 2.2, "text": "Fresh cold-pressed story"}],
                    "audio_volume": 0.9,
                    "audio_fade_in": 0.3,
                    "audio_fade_out": 0.3,
                    "cover_time_sec": 0.5,
                },
            )
            assert render_resp.status_code == 200, render_resp.text
            r_data = render_resp.json()
            assert r_data["playable"] is True
            assert r_data["width"] == 720 and r_data["height"] == 1280
            assert r_data["file_size_bytes"] > 5000
            rendered_asset_id = r_data["rendered_asset_id"]

            # Confirm rendered MP4 is streamable from /api/media/{id}/file
            stream_resp = client.get(f"/api/media/{rendered_asset_id}/file")
            assert stream_resp.status_code == 200 and len(stream_resp.content) == r_data["file_size_bytes"]

            # 6. Create Multi-Platform Draft + Submit for Review
            post_resp = client.post(
                f"/api/hub/brands/{test_brand_id}/posts",
                headers=adm_hdr,
                json={
                    "title": "Horizon Launch Reel",
                    "caption": "Discover our new launch reel crafted in Social Hub.",
                    "hashtags": "#Launch #SocialHub",
                    "media_asset_id": rendered_asset_id,
                    "scheduled_for": "2026-12-30T11:00:00",
                    "timezone": "Asia/Kolkata",
                    "utm_params": {"utm_source": "instagram", "utm_medium": "reel", "utm_campaign": "launch"},
                    "submit_for_review": True,
                    "targets": [
                        {"platform": "Instagram", "caption": "IG Reel Caption", "media_asset_id": rendered_asset_id},
                        {"platform": "YouTube", "caption": "YT Short Caption", "media_asset_id": rendered_asset_id},
                    ],
                },
            )
            assert post_resp.status_code == 200, post_resp.text
            post_id = post_resp.json()["post"]["id"]
            assert post_resp.json()["post"]["workflow_state"] == "In Review"

            # 7. Approval Gate MUST block scheduling before approval
            blocked_sched = client.post(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}/schedule",
                headers=adm_hdr,
                json={"idempotency_key": f"idem-{post_id}-1", "mode": "demo"},
            )
            assert blocked_sched.status_code == 403

            # Reviewer who is NOT yet a member of test_brand_id must be blocked (brand isolation)
            rev_id = rev_login.json()["user"]["id"]
            unauth_app = client.post(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}/approve",
                headers=rev_hdr,
                json={"comment": "Should fail before brand membership"},
            )
            assert unauth_app.status_code == 403

            # Owner adds Reviewer as Approver for test_brand_id
            add_mem = client.post(
                f"/api/hub/brands/{test_brand_id}/members",
                headers=adm_hdr,
                json={"user_id": rev_id, "role": "Approver"},
            )
            assert add_mem.status_code == 200

            # Now Reviewer approves
            app_resp = client.post(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}/approve",
                headers=rev_hdr,
                json={"comment": "Verified visuals and caption."},
            )
            assert app_resp.status_code == 200, app_resp.text
            assert app_resp.json()["post"]["workflow_state"] == "Approved"

            # Approved post must be read-only unless reopened
            ro_edit = client.patch(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}",
                headers=adm_hdr,
                json={"title": "Sneaky Edit", "caption": "Changed"},
            )
            assert ro_edit.status_code == 409

            # Live mode must refuse cleanly (never fake publish!)
            live_refused = client.post(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}/schedule",
                headers=adm_hdr,
                json={"idempotency_key": f"live-{post_id}", "mode": "live"},
            )
            assert live_refused.status_code == 501

            # Demo schedule with idempotency check
            sched1 = client.post(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}/schedule",
                headers=adm_hdr,
                json={"idempotency_key": f"idem-{post_id}-v1", "mode": "demo"},
            )
            assert sched1.status_code == 200, sched1.text
            assert sched1.json()["job"]["status"] == "demo_scheduled"
            assert "Demo only" in sched1.json()["job"]["notice"]
            assert sched1.json()["idempotent_replay"] is False

            # Retry with same idempotency_key -> must NOT duplicate
            sched2 = client.post(
                f"/api/hub/brands/{test_brand_id}/posts/{post_id}/schedule",
                headers=adm_hdr,
                json={"idempotency_key": f"idem-{post_id}-v1", "mode": "demo"},
            )
            assert sched2.status_code == 200
            assert sched2.json()["idempotent_replay"] is True
            assert sched2.json()["job"]["id"] == sched1.json()["job"]["id"]

            # 8. Provider registry & Phase 2 OAuth vault/webhook checks
            providers_res = client.get("/api/hub/providers", headers=adm_hdr).json()
            providers = providers_res["providers"]
            slugs = {p["slug"] for p in providers}
            for expected in ("demo_mock", "facebook_pages", "instagram_pro", "threads", "youtube", "pinterest_business", "x_twitter", "tiktok", "linkedin", "google_business_profile"):
                assert expected in slugs, f"Missing provider {expected}"

            # X (Twitter) live OAuth must stay blocked under ₹0 policy
            x_oauth = client.post(
                f"/api/hub/brands/{test_brand_id}/social-accounts/oauth/start",
                headers=adm_hdr,
                json={"provider_slug": "x_twitter", "mode": "live"},
            )
            assert x_oauth.status_code == 200 and x_oauth.json()["ok"] is False

            # Webhook verification challenge test
            wh_ok = client.get("/api/hub/webhooks/facebook_pages?hub.mode=subscribe&hub.verify_token=olive_social_hub_verify&hub.challenge=12345")
            assert wh_ok.status_code == 200 and wh_ok.text == "12345"
            wh_bad = client.get("/api/hub/webhooks/facebook_pages?hub.mode=subscribe&hub.verify_token=wrong&hub.challenge=12345")
            assert wh_bad.status_code == 403

            print("SOCIAL HUB VERTICAL SLICE & SAFETY TESTS PASSED:")
            print(
                json.dumps(
                    {
                        "test_brand_id": test_brand_id,
                        "licensed_asset_id": orig_asset_id,
                        "rendered_9_16_asset_id": rendered_asset_id,
                        "rendered_bytes": r_data["file_size_bytes"],
                        "post_id": post_id,
                        "demo_job_notice": sched1.json()["job"]["notice"],
                        "idempotent_replay_verified": True,
                        "approval_gate_verified": True,
                        "rights_blocking_verified": True,
                        "brand_isolation_verified": True,
                        "providers_count": len(providers),
                    },
                    indent=2,
                )
            )
    finally:
        tmp_mp4.unlink(missing_ok=True)
        if created_test_brand_id:
            from app.core.database import SessionLocal
            from app.models import (
                AssetLicense,
                AuditLog,
                Brand,
                BrandMembership,
                MediaAsset,
                MediaVariant,
                PostApproval,
                PostTarget,
                PublishJob,
                SocialAccount,
                SocialPost,
                VideoProject,
                VideoVersion,
            )

            db = SessionLocal()
            try:
                for mdl in (
                    PublishJob,
                    PostApproval,
                    PostTarget,
                    SocialPost,
                    VideoVersion,
                    VideoProject,
                    MediaVariant,
                    AssetLicense,
                    MediaAsset,
                    SocialAccount,
                    BrandMembership,
                    AuditLog,
                ):
                    db.query(mdl).filter(mdl.brand_id == created_test_brand_id).delete()
                db.query(Brand).filter(Brand.id == created_test_brand_id).delete()
                db.commit()
            finally:
                db.close()


if __name__ == "__main__":
    main()
