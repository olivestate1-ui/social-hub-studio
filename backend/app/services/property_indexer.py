"""Read-only scanner & parser for local Olive Estate Gurgaon property folders."""
from __future__ import annotations

import hashlib
import mimetypes
import re
from pathlib import Path
from typing import Any

from PIL import Image
from sqlalchemy.orm import Session

from app.core.config import PROPERTY_SOURCE_DIRS
from app.models import MediaAsset, PropertyListing

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv"}


def _parse_folder_metadata(folder_name: str, parent_name: str) -> dict[str, Any]:
    raw = f"{parent_name} {folder_name}".strip()
    bhk_match = re.search(r"(\d+)\s*BHK", raw, re.IGNORECASE)
    bhk = f"{bhk_match.group(1)} BHK" if bhk_match else ""

    sector_match = re.search(r"sec(?:tor)?\s*[-]?\s*(\d+[A-Za-z]?)", raw, re.IGNORECASE)
    sector = f"Sector {sector_match.group(1)}" if sector_match else "Gurgaon"

    price_match = re.search(r"(\d+(?:\.\d+)?)\s*([kKlLcC]r?)", folder_name)
    price_display = ""
    listing_type = "Rent"
    if price_match:
        num = price_match.group(1)
        unit = price_match.group(2).lower()
        if unit == "k":
            price_display = f"₹{num},000 / month"
            listing_type = "Rent"
        elif unit in ("l", "lac", "lakh"):
            price_display = f"₹{num} Lakhs"
            listing_type = "Sale"
        elif unit in ("cr", "c"):
            price_display = f"₹{num} Cr"
            listing_type = "Sale"

    society = ""
    if "orchid island" in raw.lower():
        society = "Orchid Island"
    elif "raj bhai" in raw.lower():
        society = "Olive Managed Floor"
    else:
        society = f"{sector} Residential"

    prop_type = "Independent Floor"
    if "pg" in raw.lower():
        prop_type = "PG / Co-Living"
    elif "orchid island" in raw.lower():
        prop_type = "Builder Floor / Villa"

    clean_title = folder_name.strip()
    if clean_title.lower().startswith("new folder"):
        clean_title = f"Olive Estate Listing ({clean_title})"

    return {
        "title": clean_title,
        "sector": sector,
        "society": society,
        "property_type": prop_type,
        "listing_type": listing_type,
        "bhk": bhk or "2/3 BHK",
        "price_display": price_display or "Price on Request",
    }


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_local_property_folders(db: Session) -> dict[str, int]:
    """Scan local Desktop Olive Estate property folders read-only and index into SQLite."""
    added_properties = 0
    added_assets = 0

    for root_dir in PROPERTY_SOURCE_DIRS:
        if not root_dir.exists():
            continue

        # Collect directories that directly contain media files
        candidate_dirs: list[Path] = []
        for p in root_dir.rglob("*"):
            if p.is_dir():
                has_media = any(
                    c.is_file() and c.suffix.lower() in (IMAGE_EXTS | VIDEO_EXTS)
                    for c in p.iterdir()
                )
                if has_media:
                    candidate_dirs.append(p)

        for prop_dir in sorted(candidate_dirs):
            ext_id = "OLV-" + hashlib.md5(str(prop_dir).encode("utf-8")).hexdigest()[:8].upper()
            prop = db.query(PropertyListing).filter(PropertyListing.external_id == ext_id).first()
            if not prop:
                meta = _parse_folder_metadata(prop_dir.name, prop_dir.parent.name)
                prop = PropertyListing(
                    external_id=ext_id,
                    title=meta["title"],
                    sector=meta["sector"],
                    society=meta["society"],
                    property_type=meta["property_type"],
                    listing_type=meta["listing_type"],
                    bhk=meta["bhk"],
                    floor="Builder Floor",
                    furnishing="Semi-Furnished",
                    price_display=meta["price_display"],
                    size_sqft="Verified On-Site",
                    availability="Available",
                    amenities=["Verified Original Media", "Balcony", "Parking"],
                    verified_description=(
                        f"{meta['bhk']} {meta['property_type']} in {meta['sector']}, Gurgaon. "
                        f"Indexed from verified Olive Estate media folder '{prop_dir.name}'. "
                        f"All visuals strictly preserve actual room layout and dimensions."
                    ),
                    source_folder=str(prop_dir),
                    reality_lock_enabled=True,
                    confidential_owner_note="Internal BrokerIQ / Owner contact restricted to authorized advisors.",
                )
                db.add(prop)
                db.flush()
                added_properties += 1

            for file_path in sorted(prop_dir.iterdir()):
                if not file_path.is_file():
                    continue
                ext = file_path.suffix.lower()
                if ext not in (IMAGE_EXTS | VIDEO_EXTS):
                    continue
                existing = (
                    db.query(MediaAsset)
                    .filter(MediaAsset.file_path == str(file_path))
                    .first()
                )
                if existing:
                    continue

                media_type = "image" if ext in IMAGE_EXTS else "video"
                width, height = 0, 0
                if media_type == "image":
                    try:
                        with Image.open(file_path) as im:
                            width, height = im.size
                    except Exception:
                        pass

                mime, _ = mimetypes.guess_type(str(file_path))
                asset = MediaAsset(
                    title=file_path.name,
                    media_type=media_type,
                    category="property",
                    file_path=str(file_path),
                    mime_type=mime or ("image/jpeg" if media_type == "image" else "video/mp4"),
                    width=width,
                    height=height,
                    file_size_bytes=file_path.stat().st_size,
                    sha256=_file_sha256(file_path),
                    is_ai_generated=False,
                    is_virtual_staging=False,
                    property_id=prop.id,
                    meta={"source": "olive_desktop_dataset", "folder": prop_dir.name},
                )
                db.add(asset)
                added_assets += 1

    db.commit()
    return {"added_properties": added_properties, "added_assets": added_assets}
