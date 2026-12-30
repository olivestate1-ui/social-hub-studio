"""Authentication, RBAC permissions, Fernet encryption, and audit logging."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt
from cryptography.fernet import Fernet
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import JWT_ALGORITHM, JWT_EXPIRE_HOURS, JWT_SECRET, get_fernet_key
from app.core.database import get_db

bearer_scheme = HTTPBearer(auto_error=False)

ROLES = [
    "Super Admin",
    "Admin",
    "Content Manager",
    "Video Editor",
    "Property Advisor",
    "Reviewer",
    "Viewer",
]

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "Super Admin": {
        "view",
        "create_project",
        "edit_media",
        "render_cpu",
        "dispatch_gpu",
        "submit_approval",
        "approve_publish",
        "publish_social",
        "manage_brand_kit",
        "manage_workflows",
        "manage_integrations",
        "manage_team",
        "backup_restore",
        "export_data",
        "view_audit",
    },
    "Admin": {
        "view",
        "create_project",
        "edit_media",
        "render_cpu",
        "dispatch_gpu",
        "submit_approval",
        "approve_publish",
        "publish_social",
        "manage_brand_kit",
        "manage_workflows",
        "manage_integrations",
        "manage_team",
        "export_data",
        "view_audit",
    },
    "Content Manager": {
        "view",
        "create_project",
        "edit_media",
        "render_cpu",
        "dispatch_gpu",
        "submit_approval",
        "manage_brand_kit",
        "manage_workflows",
        "export_data",
    },
    "Video Editor": {
        "view",
        "create_project",
        "edit_media",
        "render_cpu",
        "dispatch_gpu",
        "submit_approval",
        "export_data",
    },
    "Property Advisor": {
        "view",
        "create_project",
        "render_cpu",
        "submit_approval",
        "export_data",
    },
    "Reviewer": {
        "view",
        "approve_publish",
        "view_audit",
        "export_data",
    },
    "Viewer": {
        "view",
    },
}


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def encrypt_secret(plaintext: str) -> str:
    if not plaintext:
        return ""
    f = Fernet(get_fernet_key())
    return f.encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_secret(ciphertext: str) -> str:
    if not ciphertext:
        return ""
    f = Fernet(get_fernet_key())
    return f.decrypt(ciphertext.encode("utf-8")).decode("utf-8")


def create_access_token(user_id: int, email: str, role: str, jti: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=JWT_EXPIRE_HOURS)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
        ) from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    from app.models import SessionRecord, User

    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    payload = decode_token(credentials.credentials)
    jti = payload.get("jti")
    session_rec = (
        db.query(SessionRecord)
        .filter(SessionRecord.jti == jti, SessionRecord.revoked.is_(False))
        .first()
    )
    if not session_rec:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session revoked or expired",
        )
    user = db.query(User).filter(User.id == int(payload["sub"]), User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account inactive or missing",
        )
    return user


def require_permission(permission: str):
    def _checker(user=Depends(get_current_user)):
        perms = ROLE_PERMISSIONS.get(user.role, set())
        if permission not in perms:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role}' lacks required permission '{permission}'",
            )
        return user

    return _checker


def log_audit(
    db: Session,
    user_id: int | None,
    user_email: str,
    action: str,
    resource_type: str,
    resource_id: str = "",
    details: dict[str, Any] | None = None,
    brand_id: int | None = None,
) -> None:
    from app.models import AuditLog

    entry = AuditLog(
        brand_id=brand_id,
        user_id=user_id,
        user_email=user_email,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id),
        details=details or {},
    )
    db.add(entry)
    db.commit()
