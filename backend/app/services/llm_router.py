"""Modular Zero-Cost LLM Router with Automatic Quota Failover (Gemini Free, Groq Free, Ollama, Olive Local)."""
from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.security import decrypt_secret, encrypt_secret
from app.models import LLMProviderConfig


def configure_llm_provider(db: Session, slug: str, api_key: str = "", endpoint_url: str = "", default_model: str = "") -> LLMProviderConfig:
    p = db.query(LLMProviderConfig).filter(LLMProviderConfig.slug == slug).first()
    if not p:
        raise ValueError("Unknown LLM provider")
    if p.requires_card or p.status == "Not Eligible":
        raise ValueError(f"Zero-Cost Policy blocks '{p.name}': requires paid balance or billing card.")
    if api_key.strip():
        p.encrypted_api_key = encrypt_secret(api_key.strip())
        p.status = "Available"
        p.quota_remaining_pct = 100.0
        p.last_error = ""
    elif slug in ("gemini-free", "groq-free"):
        p.encrypted_api_key = ""
        p.status = "Offline"
    if endpoint_url.strip():
        p.endpoint_url = endpoint_url.strip()
    if default_model.strip():
        p.default_model = default_model.strip()
    db.commit()
    db.refresh(p)
    return p


async def test_llm_provider(db: Session, slug: str) -> dict[str, Any]:
    p = db.query(LLMProviderConfig).filter(LLMProviderConfig.slug == slug).first()
    if not p:
        raise ValueError("Unknown provider")
    if p.requires_card or p.status == "Not Eligible":
        return {"ok": False, "status": "Not Eligible", "detail": p.notes}
    if slug == "olive-local":
        return {"ok": True, "status": "Available", "detail": "Local offline Hindi/English/Hinglish planner ready."}
    if slug == "ollama-local":
        try:
            async with httpx.AsyncClient(timeout=2.5) as client:
                r = await client.get(f"{p.endpoint_url.rstrip('/')}/api/tags")
                if r.status_code == 200:
                    models = [m.get("name") for m in r.json().get("models", [])]
                    p.status = "Available"
                    p.last_error = ""
                    db.commit()
                    return {"ok": True, "status": "Available", "detail": f"Ollama live ({len(models)} models)"}
        except Exception as exc:
            p.status = "Offline"
            p.last_error = f"Ollama not reachable: {type(exc).__name__}"
            db.commit()
            return {"ok": False, "status": "Offline", "detail": p.last_error}
    if not p.encrypted_api_key:
        return {"ok": False, "status": "Offline", "detail": "No free API key configured."}
    return {"ok": True, "status": p.status, "detail": "Encrypted free API key stored and ready."}


async def call_free_llm(
    db: Session,
    system_prompt: str,
    user_prompt: str,
    image_path: str | None = None,
    preferred_slug: str = "",
) -> dict[str, Any]:
    """Try eligible free providers in priority order; auto-switch on 429 quota exhaustion."""
    providers = db.query(LLMProviderConfig).all()
    by_slug = {p.slug: p for p in providers}

    order = ["gemini-free", "groq-free", "ollama-local"]
    if preferred_slug and preferred_slug in by_slug and preferred_slug not in ("olive-local", "mistral-paid", "hf-serverless-paid"):
        order = [preferred_slug] + [s for s in order if s != preferred_slug]

    errors: list[str] = []

    for slug in order:
        p = by_slug.get(slug)
        if not p or p.requires_card or p.status in ("Not Eligible", "Quota Exhausted"):
            continue

        if slug == "gemini-free" and p.encrypted_api_key:
            try:
                api_key = decrypt_secret(p.encrypted_api_key)
                parts: list[dict[str, Any]] = [{"text": f"{system_prompt}\n\nUser: {user_prompt}"}]
                if image_path and Path(image_path).exists():
                    img_bytes = Path(image_path).read_bytes()
                    if len(img_bytes) < 4_000_000:
                        parts.append(
                            {
                                "inline_data": {
                                    "mime_type": "image/jpeg",
                                    "data": base64.b64encode(img_bytes).decode("ascii"),
                                }
                            }
                        )
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{p.default_model or 'gemini-2.5-flash'}:generateContent?key={api_key}"
                async with httpx.AsyncClient(timeout=12.0) as client:
                    r = await client.post(url, json={"contents": [{"parts": parts}]})
                if r.status_code == 429:
                    p.status = "Quota Exhausted"
                    p.quota_remaining_pct = 0.0
                    p.failure_count += 1
                    p.last_error = "Free tier 429 rate/quota reached; switched automatically."
                    db.commit()
                    errors.append(f"{slug}: 429 quota exhausted")
                    continue
                if r.status_code == 200:
                    cands = r.json().get("candidates", [])
                    txt = cands[0]["content"]["parts"][0]["text"] if cands else ""
                    if txt:
                        p.success_count += 1
                        p.status = "Available"
                        db.commit()
                        return {"text": txt.strip(), "provider": f"{p.name} ({p.default_model})", "slug": slug}
                p.failure_count += 1
                p.last_error = f"HTTP {r.status_code}"
                db.commit()
                errors.append(f"{slug}: HTTP {r.status_code}")
            except Exception as exc:
                p.failure_count += 1
                p.last_error = str(exc)[:200]
                db.commit()
                errors.append(f"{slug}: {type(exc).__name__}")

        elif slug == "groq-free" and p.encrypted_api_key:
            try:
                api_key = decrypt_secret(p.encrypted_api_key)
                async with httpx.AsyncClient(timeout=10.0) as client:
                    r = await client.post(
                        p.endpoint_url or "https://api.groq.com/openai/v1/chat/completions",
                        headers={"Authorization": f"Bearer {api_key}"},
                        json={
                            "model": p.default_model or "llama-3.3-70b-versatile",
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                            "temperature": 0.4,
                        },
                    )
                if r.status_code == 429:
                    p.status = "Quota Exhausted"
                    p.quota_remaining_pct = 0.0
                    p.failure_count += 1
                    p.last_error = "Groq free RPM/TPM limit reached; switched automatically."
                    db.commit()
                    errors.append(f"{slug}: 429 quota exhausted")
                    continue
                if r.status_code == 200:
                    txt = r.json()["choices"][0]["message"]["content"]
                    p.success_count += 1
                    p.status = "Available"
                    db.commit()
                    return {"text": txt.strip(), "provider": f"{p.name} ({p.default_model})", "slug": slug}
                p.failure_count += 1
                p.last_error = f"HTTP {r.status_code}"
                db.commit()
                errors.append(f"{slug}: HTTP {r.status_code}")
            except Exception as exc:
                p.failure_count += 1
                p.last_error = str(exc)[:200]
                db.commit()
                errors.append(f"{slug}: {type(exc).__name__}")

        elif slug == "ollama-local":
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    r = await client.post(
                        f"{p.endpoint_url.rstrip('/')}/api/chat",
                        json={
                            "model": p.default_model or "qwen2.5:7b",
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                            "stream": False,
                        },
                    )
                if r.status_code == 200 and r.json().get("message", {}).get("content"):
                    p.success_count += 1
                    p.status = "Available"
                    db.commit()
                    return {
                        "text": r.json()["message"]["content"].strip(),
                        "provider": f"Ollama Local ({p.default_model})",
                        "slug": slug,
                    }
            except Exception:
                continue

    # Zero-cost offline deterministic fallback (always succeeds at ₹0)
    olive = by_slug.get("olive-local")
    if olive:
        olive.success_count += 1
        db.commit()
    return {"text": "", "provider": "Olive Local Multilingual Orchestrator (₹0 Offline)", "slug": "olive-local", "failover_notes": errors}
