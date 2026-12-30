"""Core configuration for Olive AI Studio (Zero-Cost Policy enforced)."""
from __future__ import annotations

import os
import secrets
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"


def _load_local_env():
    if not ENV_FILE.exists():
        return
    try:
        from dotenv import load_dotenv

        load_dotenv(ENV_FILE, override=False)
    except Exception:
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


_load_local_env()

STORAGE_DIR = BASE_DIR / "storage"
UPLOADS_DIR = STORAGE_DIR / "uploads"
RENDERS_DIR = STORAGE_DIR / "renders"
POSTERS_DIR = STORAGE_DIR / "posters"
AUDIO_DIR = STORAGE_DIR / "audio"
NOTEBOOKS_DIR = STORAGE_DIR / "notebooks"
BACKUPS_DIR = STORAGE_DIR / "backups"
PROCESSED_DIR = STORAGE_DIR / "processed"

for _d in (
    STORAGE_DIR,
    UPLOADS_DIR,
    RENDERS_DIR,
    POSTERS_DIR,
    AUDIO_DIR,
    NOTEBOOKS_DIR,
    BACKUPS_DIR,
    PROCESSED_DIR,
):
    _d.mkdir(parents=True, exist_ok=True)

DB_PATH = BASE_DIR / "olive_studio.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

SECRET_KEY_FILE = BASE_DIR / ".jwt_secret"
FERNET_KEY_FILE = BASE_DIR / ".fernet_key"


def _load_or_create_secret(path: Path, generator) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    val = generator()
    path.write_text(val, encoding="utf-8")
    return val


JWT_SECRET = os.environ.get("OLIVE_JWT_SECRET") or _load_or_create_secret(
    SECRET_KEY_FILE, lambda: secrets.token_urlsafe(48)
)
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24


def get_fernet_key() -> bytes:
    from cryptography.fernet import Fernet

    env_key = os.environ.get("OLIVE_FERNET_KEY")
    if env_key:
        return env_key.encode("utf-8")
    raw = _load_or_create_secret(
        FERNET_KEY_FILE, lambda: Fernet.generate_key().decode("utf-8")
    )
    return raw.encode("utf-8")


# Mandatory Zero-Cost Policy Constants
ZERO_COST_POLICY = {
    "spending_limit_inr": 0,
    "billing_enabled": False,
    "payment_methods_allowed": False,
    "auto_paid_upgrade": False,
    "hard_stop_on_quota_exhaustion": True,
}

# Real local Olive Estate Gurgaon property folders (read-only indexed)
DESKTOP_DIR = Path(r"C:\Users\Lenevo Admin\Desktop")
PROPERTY_SOURCE_DIRS = [
    DESKTOP_DIR / "Property Details Olive Esatate",
    DESKTOP_DIR / "Property Image",
]


def get_ffmpeg_exe() -> str | None:
    """Locate system ffmpeg or bundled imageio-ffmpeg binary."""
    sys_ffmpeg = shutil.which("ffmpeg")
    if sys_ffmpeg:
        return sys_ffmpeg
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None
