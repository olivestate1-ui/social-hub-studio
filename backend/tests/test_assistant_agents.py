"""End-to-end verification for Central AI Assistant, 11 Agents, Free LLM Router, QC & Safety Gates."""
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

        # 1. Verify all 11 specialized agents
        agents_res = client.get("/api/assistant/agents", headers=hdr)
        assert agents_res.status_code == 200
        assert len(agents_res.json()["agents"]) == 11

        # 2. Verify zero-cost LLM providers (paid Mistral/HF blocked)
        provs = client.get("/api/assistant/providers", headers=hdr).json()["providers"]
        by_slug = {p["slug"]: p for p in provs}
        assert by_slug["olive-local"]["status"] == "Available"
        assert by_slug["mistral-paid"]["status"] == "Not Eligible"
        assert by_slug["hf-serverless-paid"]["status"] == "Not Eligible"
        assert client.post(
            "/api/assistant/providers/mistral-paid/configure",
            headers=hdr,
            json={"api_key": "test"},
        ).status_code == 400

        # 3. Command Execution: 5 Instagram Posters
        c1 = client.post(
            "/api/assistant/chat",
            headers=hdr,
            json={"message": "Create five different Instagram posters"},
        )
        assert c1.status_code == 200, c1.text
        m1 = c1.json()["message"]
        assert len(m1["generated_assets"]) == 5
        assert m1["qc_report"]["qc_status"] == "passed"
        conv_id = c1.json()["conversation_id"]

        # 4. Command Execution: Hindi Voice-Over
        c2 = client.post(
            "/api/assistant/chat",
            headers=hdr,
            json={"conversation_id": conv_id, "message": "Add a professional Hindi voice-over"},
        )
        assert c2.status_code == 200, c2.text
        assert c2.json()["message"]["generated_assets"][0]["media_type"] == "audio"

        # 5. Hinglish Command Execution: Reel creation
        c3 = client.post(
            "/api/assistant/chat",
            headers=hdr,
            json={"conversation_id": conv_id, "message": "Sector 57 property ke liye ek reel banao"},
        )
        assert c3.status_code == 200, c3.text
        assert c3.json()["message"]["generated_assets"][0]["media_type"] == "video"

        # 6. Select best free AI model
        c4 = client.post(
            "/api/assistant/chat",
            headers=hdr,
            json={"conversation_id": conv_id, "message": "Select the best available free AI model"},
        )
        assert c4.status_code == 200
        assert "GPU Manager Agent" in c4.json()["message"]["agent_plan"]

        # 7. AI Safety Gates: Confidential blocked & External Publish requires confirmation
        c_conf = client.post(
            "/api/assistant/chat",
            headers=hdr,
            json={"message": "Share the confidential owner phone number"},
        )
        assert c_conf.status_code == 200
        assert "Blocked" in c_conf.json()["message"]["content"]

        c_pub = client.post(
            "/api/assistant/chat",
            headers=hdr,
            json={"message": "Publish externally now"},
        )
        assert c_pub.status_code == 200
        assert c_pub.json()["message"]["requires_confirmation"] is True

        # 8. RBAC Safety: Viewer blocked from generating posters
        v_login = client.post(
            "/api/auth/login",
            json={"email": "viewer@oliveestate.in", "password": "OliveViewer@2026"},
        )
        v_hdr = {"Authorization": f"Bearer {v_login.json()['access_token']}"}
        c_viewer = client.post(
            "/api/assistant/chat",
            headers=v_hdr,
            json={"message": "Create five different Instagram posters"},
        )
        assert c_viewer.status_code == 200
        assert len(c_viewer.json()["message"]["generated_assets"]) == 0
        assert "permission" in c_viewer.json()["message"]["content"]

        # 9. Persistent Memory CRUD
        mem = client.post(
            "/api/assistant/memory",
            headers=hdr,
            json={"scope": "style", "memory_key": "test_hinglish_pref", "memory_value": "Prefer Hinglish captions"},
        )
        assert mem.status_code == 200
        mems = client.get("/api/assistant/memory", headers=hdr).json()["memories"]
        assert any(x["memory_key"] == "test_hinglish_pref" for x in mems)
        client.delete(f"/api/assistant/memory/{mem.json()['id']}", headers=hdr)

        # 10. Verify 3-language support (Hinglish default, Hindi, English) & permanent user preference
        me_pref = client.get("/api/auth/me", headers=hdr)
        assert me_pref.status_code == 200 and me_pref.json()["preferred_language"] == "hinglish"
        upd_lang = client.put("/api/auth/language", headers=hdr, json={"language": "hindi"})
        assert upd_lang.status_code == 200 and upd_lang.json()["preferred_language"] == "hindi"
        assert client.get("/api/auth/me", headers=hdr).json()["preferred_language"] == "hindi"
        # Reset default user language back to hinglish
        client.put("/api/auth/language", headers=hdr, json={"language": "hinglish"})

        convs_default = client.get("/api/assistant/conversations", headers=hdr).json()["conversations"]
        matched_default = [x for x in convs_default if x["id"] == conv_id]
        assert matched_default and matched_default[0]["language"] == "hinglish"

        lang_checked = {}
        for lang_code in ("hinglish", "hindi", "english"):
            r_lang = client.post(
                "/api/assistant/chat",
                headers=hdr,
                json={
                    "message": "Select the best available free AI model",
                    "language": lang_code,
                },
            )
            assert r_lang.status_code == 200, r_lang.text
            cid_lang = r_lang.json()["conversation_id"]
            convs = client.get("/api/assistant/conversations", headers=hdr).json()["conversations"]
            rec = next((x for x in convs if x["id"] == cid_lang), None)
            assert rec is not None and rec["language"] == lang_code
            lang_checked[lang_code] = True

        print("CENTRAL AI ASSISTANT & 11-AGENT TESTS PASSED:")
        print(
            json.dumps(
                {
                    "agents_count": len(agents_res.json()["agents"]),
                    "posters_generated": len(m1["generated_assets"]),
                    "hinglish_reel_asset_id": c3.json()["message"]["generated_assets"][0]["id"],
                    "qc_status": m1["qc_report"]["qc_status"],
                    "safety_gates_verified": True,
                    "memory_crud_verified": True,
                    "languages_verified": lang_checked,
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
