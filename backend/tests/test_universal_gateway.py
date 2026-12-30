"""Tests for Universal Multi-AI Gateway: Catalog, Zero-Cost Blocking, Custom/MCP Plugins, Selection & Collaboration."""
from __future__ import annotations

import json
import sys
import uuid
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

        # 1. Verify full universal provider catalog
        provs = client.get("/api/gateway/providers", headers=hdr).json()["providers"]
        assert len(provs) >= 28
        by_slug = {p["slug"]: p for p in provs}
        for required_slug in (
            "olive-local", "google-gemini", "groq", "openrouter-free", "cloudflare-workers-ai",
            "nvidia-nim", "cohere-trial", "sambanova-free", "sarvam-ai", "ollama",
            "huggingface-zerogpu", "openai", "anthropic", "xai-grok", "perplexity",
            "deepseek-direct", "mistral-direct", "kling-ai", "runway-ml", "minimax", "bytedance", "elevenlabs",
        ):
            assert required_slug in by_slug, f"Missing provider: {required_slug}"

        # 2. Verify paid providers are strictly blocked from activation
        for paid_slug in ("openai", "anthropic", "runway-ml", "elevenlabs"):
            r = client.post(
                f"/api/gateway/providers/{paid_slug}/configure",
                headers=hdr,
                json={"api_key": "sk-test-blocked"},
            )
            assert r.status_code == 400

        # 3. Verify custom provider requiring card is rejected
        r_bad = client.post(
            "/api/gateway/providers/custom",
            headers=hdr,
            json={
                "name": "Paid Custom AI",
                "adapter_type": "openai_compat",
                "base_url": "https://example.com/v1",
                "default_model": "test",
                "requires_card": True,
            },
        )
        assert r_bad.status_code == 400

        # 4. Register dynamic custom MCP/OpenAI-compat free adapter
        suffix = uuid.uuid4().hex[:8]
        r_cust = client.post(
            "/api/gateway/providers/custom",
            headers=hdr,
            json={
                "name": f"Local MCP Test {suffix}",
                "vendor": "MCP",
                "adapter_type": "mcp_http",
                "base_url": "http://127.0.0.1:9999/mcp",
                "default_model": "olive_property_tool",
                "capabilities": ["automation", "text"],
                "requires_card": False,
            },
        )
        assert r_cust.status_code == 200, r_cust.text

        # 5. Provider-specific permission update
        r_perm = client.post(
            "/api/gateway/providers/google-gemini/configure",
            headers=hdr,
            json={"permissions": {"allow_text": True, "allow_vision": True, "allow_automation": False, "allow_property_data": False}},
        )
        assert r_perm.status_code == 200

        # 6. Intelligent model selection
        sel = client.get("/api/gateway/select?task_type=text&commercial_only=true", headers=hdr)
        assert sel.status_code == 200
        assert sel.json()["provider_slug"] in by_slug

        # 7. Multi-model collaboration
        collab = client.post(
            "/api/gateway/collaborate",
            headers=hdr,
            json={"prompt": "Evaluate Sector 57 3 BHK rental positioning", "task_type": "text", "provider_slugs": ["olive-local"]},
        )
        assert collab.status_code == 200
        assert collab.json()["models_participated"] >= 1

        print("UNIVERSAL MULTI-AI GATEWAY TESTS PASSED:")
        print(
            json.dumps(
                {
                    "total_providers_in_catalog": len(provs),
                    "free_eligible": len([p for p in provs if not p["requires_card"]]),
                    "paid_inactive_blocked": len([p for p in provs if p["requires_card"]]),
                    "selected_best_model": sel.json()["model"],
                    "collaboration_responses": collab.json()["models_participated"],
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
