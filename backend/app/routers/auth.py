"""Authentication, RBAC Team Management, Audit Logs, and Backup/Export routes."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import shutil
import urllib.parse
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import BACKUPS_DIR, DB_PATH, JWT_EXPIRE_HOURS
from app.core.database import get_db
from app.core.localization import SUPPORTED_LANGUAGES, get_request_lang, tr
from app.core.security import (
    ROLE_PERMISSIONS,
    ROLES,
    create_access_token,
    get_current_user,
    hash_password,
    log_audit,
    require_permission,
    verify_password,
)
from app.models import AuditLog, SessionRecord, User

router = APIRouter(prefix="/api", tags=["auth-rbac"])


class LoginRequest(BaseModel):
    email: str
    password: str


class CreateUserRequest(BaseModel):
    name: str
    email: str
    password: str = Field(min_length=6)
    role: str


class UpdateUserRequest(BaseModel):
    role: str | None = None
    is_active: bool | None = None


class UpdateLanguageRequest(BaseModel):
    language: str = "hinglish"


@router.post("/auth/login")
def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    lang = get_request_lang(request)
    user = db.query(User).filter(User.email == req.email.strip().lower()).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=tr("invalid_credentials", lang))
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=tr("account_disabled", lang))

    jti = uuid.uuid4().hex
    now = datetime.now(timezone.utc)
    sess = SessionRecord(
        user_id=user.id,
        jti=jti,
        user_agent=request.headers.get("user-agent", "")[:250],
        expires_at=now + timedelta(hours=JWT_EXPIRE_HOURS),
    )
    db.add(sess)
    db.commit()

    token = create_access_token(user.id, user.email, user.role, jti)
    log_audit(db, user.id, user.email, "login", "session", jti)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "preferred_language": getattr(user, "preferred_language", "hinglish") or "hinglish",
            "permissions": sorted(ROLE_PERMISSIONS.get(user.role, set())),
        },
    }


@router.post("/auth/logout")
def logout(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    request: Request = None,
):
    auth_hdr = request.headers.get("authorization", "") if request else ""
    if auth_hdr.startswith("Bearer "):
        from app.core.security import decode_token

        payload = decode_token(auth_hdr.split(" ", 1)[1])
        sess = db.query(SessionRecord).filter(SessionRecord.jti == payload.get("jti")).first()
        if sess:
            sess.revoked = True
            db.commit()
    log_audit(db, user.id, user.email, "logout", "session")
    return {"ok": True}


# Ephemeral in-memory PKCE state store for Google OIDC login (app identity only)
_GOOGLE_OAUTH_STATES: dict[str, dict[str, str]] = {}


def _google_oauth_settings(db: Session | None = None) -> dict[str, Any]:
    client_id = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "").strip()
    if (not client_id or not client_secret) and db is not None:
        from app.core.security import decrypt_secret
        from app.models import OAuthAppConfig

        cfg = db.query(OAuthAppConfig).filter(OAuthAppConfig.provider_group == "google").first()
        if cfg and cfg.encrypted_client_id and cfg.encrypted_client_secret:
            client_id = decrypt_secret(cfg.encrypted_client_id)
            client_secret = decrypt_secret(cfg.encrypted_client_secret)
    redirect_uri = os.environ.get("GOOGLE_OAUTH_REDIRECT_URI", "http://localhost:3000/api/auth/google/callback").strip()
    configured = bool(client_id and client_secret)
    return {
        "configured": configured,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "scopes": ["openid", "email", "profile"],
    }


@router.get("/auth/google/config")
def google_oauth_config(db: Session = Depends(get_db)):
    """Return Google OIDC configuration status without ever exposing client secrets."""
    cfg = _google_oauth_settings(db)
    return {
        "configured": cfg["configured"],
        "redirect_uri": cfg["redirect_uri"],
        "scopes": cfg["scopes"],
        "identity_only": True,
        "note": "Google Sign-In is for Social Hub app identity only (Gmail account selection on Google's official consent screen). Social services like YouTube or Google Business Profile require separate explicit connection.",
        "setup_message": (
            ""
            if cfg["configured"]
            else "Google OAuth is not configured on this local server. Add Google Client ID & Secret in Social Accounts or backend/.env (GOOGLE_OAUTH_CLIENT_ID & GOOGLE_OAUTH_CLIENT_SECRET) to enable Continue with Google."
        ),
    }


@router.get("/auth/google/start")
def google_oauth_start(db: Session = Depends(get_db)):
    """Generate official Google OpenID Connect authorization URL with PKCE."""
    cfg = _google_oauth_settings(db)
    if not cfg["configured"]:
        raise HTTPException(
            status_code=503,
            detail="Google OAuth is not configured. Set GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET on the backend.",
        )
    client_id = cfg["client_id"]
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")
    _GOOGLE_OAUTH_STATES[state] = {"verifier": verifier, "created": datetime.now(timezone.utc).isoformat()}
    params = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": cfg["redirect_uri"],
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "prompt": "select_account",
        }
    )
    return {"authorization_url": f"https://accounts.google.com/o/oauth2/v2/auth?{params}"}


@router.get("/auth/google/callback")
async def google_oauth_callback(
    code: str = "",
    state: str = "",
    error: str = "",
    request: Request = None,
    db: Session = Depends(get_db),
):
    """Server-side Google OIDC authorization code exchange (no secrets or passwords in browser)."""
    if error:
        return RedirectResponse(url=f"/?google_auth_error={urllib.parse.quote(error)}")
    cfg = _google_oauth_settings(db)
    if not cfg["configured"]:
        raise HTTPException(status_code=503, detail="Google OAuth is not configured on backend.")
    st = _GOOGLE_OAUTH_STATES.pop(state, None)
    if not st or not code:
        raise HTTPException(status_code=400, detail="Invalid or expired Google OAuth state.")

    async with httpx.AsyncClient(timeout=15.0) as client:
        token_resp = await client.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": cfg["client_id"],
                "client_secret": cfg["client_secret"],
                "redirect_uri": cfg["redirect_uri"],
                "grant_type": "authorization_code",
                "code_verifier": st["verifier"],
            },
        )
        if token_resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Google OAuth token exchange failed.")
        tokens = token_resp.json()
        access_token = tokens.get("access_token", "")
        userinfo_resp = await client.get(
            "https://openidconnect.googleapis.com/v1/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if userinfo_resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Failed to fetch Google user identity.")
        profile = userinfo_resp.json()

    email = (profile.get("email") or "").strip().lower()
    if not email or not profile.get("email_verified", False):
        raise HTTPException(status_code=403, detail="Verified Gmail / Google email is required.")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            name=profile.get("name") or email.split("@")[0],
            email=email,
            password_hash=hash_password(secrets.token_urlsafe(32)),
            role="Content Manager",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is disabled.")

    jti = uuid.uuid4().hex
    now = datetime.now(timezone.utc)
    sess = SessionRecord(
        user_id=user.id,
        jti=jti,
        user_agent=(request.headers.get("user-agent", "")[:250] if request else "google-oidc"),
        expires_at=now + timedelta(hours=JWT_EXPIRE_HOURS),
    )
    db.add(sess)
    db.commit()
    jwt_token = create_access_token(user.id, user.email, user.role, jti)
    log_audit(db, user.id, user.email, "google_oidc_login", "session", jti, {"identity_only": True})
    return RedirectResponse(url=f"/#google_token={urllib.parse.quote(jwt_token)}")


@router.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "preferred_language": getattr(user, "preferred_language", "hinglish") or "hinglish",
        "permissions": sorted(ROLE_PERMISSIONS.get(user.role, set())),
    }


@router.put("/auth/language")
def update_user_language(
    req: UpdateLanguageRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lang = req.language.strip().lower()
    if lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(status_code=400, detail=tr("invalid_language", get_request_lang(request)))
    user.preferred_language = lang
    db.commit()
    log_audit(db, user.id, user.email, "update_language", "user", str(user.id), {"preferred_language": lang})
    return {"ok": True, "preferred_language": lang}


@router.get("/team/roles")
def list_roles():
    return {
        "roles": [
            {"role": r, "permissions": sorted(ROLE_PERMISSIONS[r])}
            for r in ROLES
        ]
    }


@router.get("/team/users")
def list_users(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.asc()).all()
    return {
        "users": [
            {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat(),
            }
            for u in users
        ]
    }


@router.post("/team/users")
def create_user(
    req: CreateUserRequest,
    actor: User = Depends(require_permission("manage_team")),
    db: Session = Depends(get_db),
):
    if req.role not in ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role. Allowed: {ROLES}")
    email = req.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email already exists")
    u = User(
        name=req.name.strip(),
        email=email,
        password_hash=hash_password(req.password),
        role=req.role,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    log_audit(db, actor.id, actor.email, "create_user", "user", str(u.id), {"role": u.role})
    return {"id": u.id, "name": u.name, "email": u.email, "role": u.role}


@router.patch("/team/users/{user_id}")
def update_user(
    user_id: int,
    req: UpdateUserRequest,
    actor: User = Depends(require_permission("manage_team")),
    db: Session = Depends(get_db),
):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    if req.role is not None:
        if req.role not in ROLES:
            raise HTTPException(status_code=400, detail="Invalid role")
        u.role = req.role
    if req.is_active is not None:
        u.is_active = req.is_active
    db.commit()
    log_audit(db, actor.id, actor.email, "update_user", "user", str(u.id), req.model_dump(exclude_none=True))
    return {"id": u.id, "role": u.role, "is_active": u.is_active}


@router.get("/audit-logs")
def get_audit_logs(
    limit: int = 80,
    user: User = Depends(require_permission("view_audit")),
    db: Session = Depends(get_db),
):
    rows = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(min(limit, 300)).all()
    return {
        "logs": [
            {
                "id": r.id,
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


@router.post("/system/backup")
def create_backup(
    actor: User = Depends(require_permission("backup_restore")),
    db: Session = Depends(get_db),
):
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUPS_DIR / f"olive_studio_backup_{ts}.db"
    shutil.copy2(DB_PATH, backup_path)
    log_audit(db, actor.id, actor.email, "create_backup", "system", backup_path.name)
    return {"backup_file": backup_path.name, "size_bytes": backup_path.stat().st_size}


@router.get("/system/export")
def export_workspace_json(
    actor: User = Depends(require_permission("export_data")),
    db: Session = Depends(get_db),
):
    from app.models import BrandKit, Project, PropertyListing, SocialPost

    data: dict[str, Any] = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "brand_kits": [{"id": b.id, "name": b.name, "tagline": b.tagline} for b in db.query(BrandKit).all()],
        "projects": [{"id": p.id, "name": p.name, "module": p.module, "status": p.status} for p in db.query(Project).all()],
        "properties": [
            {
                "external_id": p.external_id,
                "title": p.title,
                "sector": p.sector,
                "bhk": p.bhk,
                "price_display": p.price_display,
            }
            for p in db.query(PropertyListing).all()
        ],
        "social_posts": [{"id": s.id, "platform": s.platform, "title": s.title, "approval_status": s.approval_status} for s in db.query(SocialPost).all()],
    }
    out = BACKUPS_DIR / f"workspace_export_{uuid.uuid4().hex[:8]}.json"
    out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return FileResponse(str(out), media_type="application/json", filename=out.name)


@router.get("/system/backups")
def list_backups(
    actor: User = Depends(require_permission("backup_restore")),
):
    files = sorted(BACKUPS_DIR.glob("olive_studio_backup_*.db"), reverse=True)
    return {
        "backups": [
            {"filename": f.name, "size_bytes": f.stat().st_size, "modified_at": datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc).isoformat()}
            for f in files
        ]
    }


class RestoreRequest(BaseModel):
    filename: str


@router.post("/system/restore")
def restore_backup(
    req: RestoreRequest,
    actor: User = Depends(require_permission("backup_restore")),
    db: Session = Depends(get_db),
):
    target = (BACKUPS_DIR / req.filename).resolve()
    if target.parent != BACKUPS_DIR.resolve() or not target.exists():
        raise HTTPException(status_code=404, detail="Backup file not found")
    db.close()
    shutil.copy2(target, DB_PATH)
    return {"restored": target.name}
