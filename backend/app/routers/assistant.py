"""Central AI Assistant, Free LLM Router, 11 Specialized Agents, Memory & Safety routes."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, log_audit, require_permission
from app.models import (
    AssistantConversation,
    AssistantMemory,
    AssistantMessage,
    LLMProviderConfig,
    Project,
    SocialPost,
    User,
)
from app.services.agent_orchestrator import SPECIALIZED_AGENTS, orchestrate_assistant_command
from app.services.llm_router import configure_llm_provider, test_llm_provider

router = APIRouter(prefix="/api/assistant", tags=["central-ai-assistant"])


class LLMConfigRequest(BaseModel):
    api_key: str = ""
    endpoint_url: str = ""
    default_model: str = ""


class CreateConversationRequest(BaseModel):
    title: str = "New Studio Session"
    project_id: int | None = None
    language: str = "hinglish"


class ChatRequest(BaseModel):
    conversation_id: int | None = None
    message: str
    property_id: int | None = None
    asset_id: int | None = None
    project_id: int | None = None
    preferred_llm: str = ""
    language: str = "hinglish"


class MemoryUpsertRequest(BaseModel):
    scope: str = "user"
    memory_key: str
    memory_value: str
    project_id: int | None = None


@router.get("/agents")
def list_agents(user: User = Depends(get_current_user)):
    return {"agents": SPECIALIZED_AGENTS}


@router.get("/providers")
def list_llm_providers(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(LLMProviderConfig).order_by(LLMProviderConfig.id.asc()).all()
    return {
        "providers": [
            {
                "id": p.id,
                "slug": p.slug,
                "name": p.name,
                "status": p.status,
                "requires_card": p.requires_card,
                "default_model": p.default_model,
                "models_supported": p.models_supported,
                "endpoint_url": p.endpoint_url,
                "has_key": bool(p.encrypted_api_key),
                "quota_remaining_pct": p.quota_remaining_pct,
                "success_count": p.success_count,
                "failure_count": p.failure_count,
                "notes": p.notes,
                "last_error": p.last_error,
            }
            for p in rows
        ]
    }


@router.post("/providers/{slug}/configure")
def configure_provider(
    slug: str,
    req: LLMConfigRequest,
    user: User = Depends(require_permission("manage_integrations")),
    db: Session = Depends(get_db),
):
    try:
        p = configure_llm_provider(db, slug, req.api_key, req.endpoint_url, req.default_model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"slug": p.slug, "status": p.status, "has_key": bool(p.encrypted_api_key)}


@router.post("/providers/{slug}/test")
async def test_provider(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return await test_llm_provider(db, slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/conversations")
def list_conversations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(AssistantConversation)
        .filter(AssistantConversation.user_id == user.id)
        .order_by(AssistantConversation.updated_at.desc())
        .limit(40)
        .all()
    )
    return {
        "conversations": [
            {
                "id": c.id,
                "title": c.title,
                "project_id": c.project_id,
                "language": c.language,
                "updated_at": c.updated_at.isoformat(),
            }
            for c in rows
        ]
    }


@router.post("/conversations")
def create_conversation(req: CreateConversationRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = AssistantConversation(user_id=user.id, title=req.title, project_id=req.project_id, language=req.language)
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "title": c.title}


@router.get("/conversations/{conv_id}/messages")
def get_messages(conv_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(AssistantConversation).filter(AssistantConversation.id == conv_id, AssistantConversation.user_id == user.id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    msgs = db.query(AssistantMessage).filter(AssistantMessage.conversation_id == conv.id).order_by(AssistantMessage.id.asc()).all()
    return {
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "agent_plan": m.agent_plan,
                "execution_steps": m.execution_steps,
                "qc_report": m.qc_report,
                "generated_assets": m.generated_assets,
                "provider_used": m.provider_used,
                "requires_confirmation": m.requires_confirmation,
                "confirmed": m.confirmed,
                "created_at": m.created_at.isoformat(),
            }
            for m in msgs
        ]
    }


@router.post("/chat")
async def assistant_chat(req: ChatRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = None
    if req.conversation_id:
        conv = db.query(AssistantConversation).filter(AssistantConversation.id == req.conversation_id, AssistantConversation.user_id == user.id).first()
    if not conv:
        conv = AssistantConversation(
            user_id=user.id,
            project_id=req.project_id,
            title=req.message[:48].strip() or "Studio Assistant",
            language=req.language if req.language in ("hinglish", "hindi", "english") else "hinglish",
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)

    user_msg = AssistantMessage(conversation_id=conv.id, role="user", content=req.message)
    db.add(user_msg)
    db.commit()

    result = await orchestrate_assistant_command(
        db=db,
        user=user,
        message_text=req.message,
        property_id=req.property_id,
        asset_id=req.asset_id,
        project_id=req.project_id,
        preferred_llm=req.preferred_llm,
        language=req.language,
    )

    ai_msg = AssistantMessage(
        conversation_id=conv.id,
        role="assistant",
        content=result["reply"],
        agent_plan=result["agent_plan"],
        execution_steps=result["execution_steps"],
        qc_report=result["qc_report"],
        generated_assets=result["generated_assets"],
        provider_used=result["provider_used"],
        requires_confirmation=result.get("requires_confirmation", False),
        pending_action=result.get("pending_action", {}),
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    return {
        "conversation_id": conv.id,
        "message": {
            "id": ai_msg.id,
            "role": ai_msg.role,
            "content": ai_msg.content,
            "agent_plan": ai_msg.agent_plan,
            "execution_steps": ai_msg.execution_steps,
            "qc_report": ai_msg.qc_report,
            "generated_assets": ai_msg.generated_assets,
            "provider_used": ai_msg.provider_used,
            "requires_confirmation": ai_msg.requires_confirmation,
            "confirmed": ai_msg.confirmed,
        },
    }


@router.post("/confirm/{message_id}")
def confirm_sensitive_action(
    message_id: int,
    user: User = Depends(require_permission("approve_publish")),
    db: Session = Depends(get_db),
):
    msg = db.query(AssistantMessage).filter(AssistantMessage.id == message_id).first()
    if not msg or not msg.requires_confirmation:
        raise HTTPException(status_code=404, detail="Pending confirmation message not found")
    if msg.confirmed:
        return {"ok": True, "detail": "Already confirmed"}
    msg.confirmed = True
    action_type = (msg.pending_action or {}).get("action_type", "")
    log_audit(db, user.id, user.email, f"confirm_assistant_{action_type}", "assistant_message", str(msg.id))
    db.commit()
    return {"ok": True, "action_type": action_type, "detail": f"Authorized '{action_type}' confirmed by {user.email}."}


@router.get("/memory")
def list_memory(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(AssistantMemory).order_by(AssistantMemory.updated_at.desc()).all()
    return {
        "memories": [
            {
                "id": m.id,
                "scope": m.scope,
                "memory_key": m.memory_key,
                "memory_value": m.memory_value,
                "project_id": m.project_id,
                "approved_count": m.approved_count,
                "updated_at": m.updated_at.isoformat(),
            }
            for m in rows
        ]
    }


@router.post("/memory")
def upsert_memory(
    req: MemoryUpsertRequest,
    user: User = Depends(require_permission("create_project")),
    db: Session = Depends(get_db),
):
    existing = db.query(AssistantMemory).filter(AssistantMemory.memory_key == req.memory_key).first()
    if existing:
        existing.scope = req.scope
        existing.memory_value = req.memory_value
        existing.project_id = req.project_id
        db.commit()
        return {"id": existing.id, "updated": True}
    m = AssistantMemory(**req.model_dump())
    db.add(m)
    db.commit()
    db.refresh(m)
    return {"id": m.id, "updated": False}


@router.delete("/memory/{memory_id}")
def delete_memory(
    memory_id: int,
    user: User = Depends(require_permission("create_project")),
    db: Session = Depends(get_db),
):
    m = db.query(AssistantMemory).filter(AssistantMemory.id == memory_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Memory item not found")
    db.delete(m)
    db.commit()
    return {"ok": True}
