"""Extended verification for Perspective Fix, Comparison Video, Bulk Posters, Audio DSP, BrokerIQ, and Node-RED/ComfyUI exports."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.main import app


def main():
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@oliveestate.in", "password": "OliveStudio@2026"},
        )
        assert login.status_code == 200
        hdr = {"Authorization": f"Bearer {login.json()['access_token']}"}

        props = client.get("/api/properties", headers=hdr).json()["properties"]
        assert len(props) >= 2
        p1, p2 = props[0], props[1]
        img1 = next(a for a in p1["assets"] if a["media_type"] == "image")

        # 1. Perspective correction + Reality Lock
        persp = client.post(
            "/api/media/perspective",
            headers=hdr,
            json={"asset_id": img1["id"], "vertical_tilt": 0.04, "horizontal_tilt": 0.0},
        )
        assert persp.status_code == 200, persp.text
        assert "reality_lock" in persp.json()

        # 2. Side-by-side Property Comparison Video
        cmp_res = client.post(
            "/api/studio/comparison-video",
            headers=hdr,
            json={"property_a_id": p1["id"], "property_b_id": p2["id"], "duration_sec": 2.0},
        )
        assert cmp_res.status_code == 200, cmp_res.text
        assert cmp_res.json()["file_size_bytes"] > 10000

        # 3. Bulk 3 Posters
        bulk = client.post(
            "/api/studio/bulk-posters",
            headers=hdr,
            json={"property_ids": [p1["id"], p2["id"], props[2]["id"]], "preset": "instagram_portrait", "output_format": "png"},
        )
        assert bulk.status_code == 200, bulk.text
        assert bulk.json()["count"] == 3

        # 4. Voice + FFmpeg Audio Denoise/Normalize
        vo = client.post(
            "/api/studio/voice",
            headers=hdr,
            json={"text": "Olive Estate Gurgaon verified property.", "engine": "sapi5-offline", "property_id": p1["id"]},
        )
        assert vo.status_code == 200, vo.text
        enh_aud = client.post(
            "/api/studio/audio-enhance",
            headers=hdr,
            json={"audio_asset_id": vo.json()["asset_id"], "denoise": True, "normalize": True},
        )
        assert enh_aud.status_code == 200, enh_aud.text

        # 5. BrokerIQ import + verify confidential owner contact is NOT leaked in public property API
        biq = client.post(
            "/api/integrations/brokeriq/import",
            headers=hdr,
            json=[
                {
                    "external_id": "BIQ-9001",
                    "title": "BrokerIQ Verified 3 BHK Sector 57",
                    "sector": "Sector 57",
                    "bhk": "3 BHK",
                    "price_display": "₹58,000 / month",
                    "confidential_owner_contact": "+91-99999-SECRET-OWNER",
                }
            ],
        )
        assert biq.status_code == 200, biq.text
        props_after = client.get("/api/properties?search=BIQ-9001", headers=hdr)
        assert "SECRET-OWNER" not in props_after.text

        # 6. Node-RED & ComfyUI JSON exports
        nr = client.get("/api/workflows/1/nodered-export", headers=hdr)
        assert nr.status_code == 200
        assert isinstance(json.loads(nr.text), list)

        cf = client.get("/api/workflows/1/comfyui-export", headers=hdr)
        assert cf.status_code == 200
        assert "nodes" in cf.json()

        # 7. 360 Panoramic Sweep Tour + 1-Click Employee Campaign Kit
        pano = client.post(
            "/api/studio/panorama-tour",
            headers=hdr,
            json={"asset_id": img1["id"], "duration_sec": 2.0},
        )
        assert pano.status_code == 200, pano.text

        kit = client.post(
            f"/api/properties/{p1['id']}/campaign-kit",
            headers=hdr,
            json={"language": "hinglish", "voice_engine": "sapi5-offline"},
        )
        assert kit.status_code == 200, kit.text
        kit_data = kit.json()
        assert len(kit_data["social_drafts"]) == 3
        assert all(d["approval_status"] == "pending_approval" for d in kit_data["social_drafts"])

        # 8. Backup creation & listing
        bkp = client.post("/api/system/backup", headers=hdr)
        assert bkp.status_code == 200, bkp.text
        bkps = client.get("/api/system/backups", headers=hdr)
        assert bkps.status_code == 200 and len(bkps.json()["backups"]) >= 1

        # 9. Video Editor with crop + stabilize
        vids = client.get("/api/media?media_type=video&limit=5", headers=hdr).json()["assets"]
        if vids:
            ve = client.post(
                "/api/studio/video-edit",
                headers=hdr,
                json={
                    "clip_asset_ids": [vids[0]["id"]],
                    "trim_duration": 1.5,
                    "crop_aspect": "9:16",
                    "stabilize": True,
                    "resolution": "720p",
                    "output_format": "mp4",
                },
            )
            assert ve.status_code == 200, ve.text

        # 10. CPU Object Removal (Inpaint), Royalty-Free BGM Synth, Audio Mix & Bulk Workflow Run
        inp = client.post(
            "/api/media/inpaint",
            headers=hdr,
            json={"asset_id": img1["id"], "x_pct": 0.4, "y_pct": 0.4, "w_pct": 0.12, "h_pct": 0.12},
        )
        assert inp.status_code == 200, inp.text

        bgm = client.post(
            "/api/studio/generate-bgm",
            headers=hdr,
            json={"duration_sec": 6.0, "mood": "warm"},
        )
        assert bgm.status_code == 200, bgm.text

        mix = client.post(
            "/api/studio/audio-mix",
            headers=hdr,
            json={"voice_asset_id": vo.json()["asset_id"], "bgm_asset_id": bgm.json()["asset_id"], "bgm_volume": 0.2},
        )
        assert mix.status_code == 200, mix.text

        bulk_wf = client.post(
            "/api/workflows/1/run-bulk",
            headers=hdr,
            json={"property_ids": [p1["id"], p2["id"]]},
        )
        assert bulk_wf.status_code == 200, bulk_wf.text
        assert bulk_wf.json()["count"] == 2

        print("EXTENDED PIPELINE & SECURITY TESTS PASSED:")
        print(
            json.dumps(
                {
                    "perspective_ms": persp.json()["elapsed_ms"],
                    "comparison_video_bytes": cmp_res.json()["file_size_bytes"],
                    "panorama_bytes": pano.json()["file_size_bytes"],
                    "campaign_kit_drafts": len(kit_data["social_drafts"]),
                    "bulk_posters": bulk.json()["count"],
                    "audio_enhance_ms": enh_aud.json()["elapsed_ms"],
                    "inpaint_ms": inp.json()["elapsed_ms"],
                    "bgm_bytes": bgm.json()["file_size_bytes"],
                    "audio_mix_bytes": mix.json()["file_size_bytes"],
                    "bulk_workflow_runs": bulk_wf.json()["count"],
                    "brokeriq_pii_masked": True,
                    "nodered_comfyui_exports": True,
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
