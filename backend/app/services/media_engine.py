"""CPU-first Media Processing, Property Reality Lock, FFmpeg Video Editor, Poster Designer, and Voice Engine."""
from __future__ import annotations

import asyncio
import hashlib
import math
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from app.core.config import AUDIO_DIR, POSTERS_DIR, PROCESSED_DIR, RENDERS_DIR, get_ffmpeg_exe


def _get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def analyze_property_image(image_path: str) -> dict[str, Any]:
    """Analyze brightness, contrast, sharpness, white balance, and architectural edge density."""
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image: {image_path}")
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    b_mean, g_mean, r_mean = [float(np.mean(img[:, :, i])) for i in range(3)]
    edges = cv2.Canny(gray, 80, 180)
    edge_density = float(np.count_nonzero(edges)) / float(h * w)

    issues = []
    if brightness < 75:
        issues.append("Underexposed / dark interior")
    elif brightness > 205:
        issues.append("Overexposed highlights")
    if sharpness < 60:
        issues.append("Soft focus / low sharpness")
    if abs(b_mean - r_mean) > 22:
        issues.append("Noticeable warm/cool white-balance cast")

    return {
        "width": w,
        "height": h,
        "aspect_ratio": round(w / max(h, 1), 3),
        "brightness": round(brightness, 2),
        "contrast": round(contrast, 2),
        "sharpness": round(sharpness, 2),
        "rgb_means": {"r": round(r_mean, 1), "g": round(g_mean, 1), "b": round(b_mean, 1)},
        "edge_density": round(edge_density, 4),
        "quality_score": round(
            min(100.0, max(20.0, (min(sharpness, 400) / 4.0) * 0.45 + (100 - abs(brightness - 130)) * 0.55)),
            1,
        ),
        "issues": issues,
    }


def enhance_property_image_conservative(
    image_path: str,
    lighting_strength: float = 0.5,
    sharpness_strength: float = 0.35,
    white_balance: bool = True,
    depth_estimate_preview: bool = False,
) -> dict[str, Any]:
    """Conservatively enhance a real property image without inventing or distorting geometry."""
    t0 = time.perf_counter()
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot load image: {image_path}")

    out = img.copy().astype(np.float32)
    if white_balance:
        means = out.mean(axis=(0, 1))
        gray_val = means.mean()
        scale = np.clip(gray_val / np.maximum(means, 1.0), 0.85, 1.18)
        out = np.clip(out * scale, 0, 255)

    out_u8 = out.astype(np.uint8)
    if lighting_strength > 0:
        lab = cv2.cvtColor(out_u8, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=1.2 + lighting_strength * 1.4, tileGridSize=(8, 8))
        l_eq = clahe.apply(l)
        l_blend = cv2.addWeighted(l, 1.0 - lighting_strength * 0.55, l_eq, lighting_strength * 0.55, 0)
        out_u8 = cv2.cvtColor(cv2.merge([l_blend, a, b]), cv2.COLOR_LAB2BGR)

    if sharpness_strength > 0:
        blur = cv2.GaussianBlur(out_u8, (0, 0), sigmaX=1.2)
        out_u8 = cv2.addWeighted(out_u8, 1.0 + sharpness_strength * 0.65, blur, -sharpness_strength * 0.65, 0)

    out_name = f"enhanced_{uuid.uuid4().hex[:10]}.jpg"
    out_path = PROCESSED_DIR / out_name
    cv2.imwrite(str(out_path), out_u8, [cv2.IMWRITE_JPEG_QUALITY, 94])

    depth_path = ""
    if depth_estimate_preview:
        # Lightweight CPU gradient/perspective depth proxy preview (labelled as CPU proxy; full Depth Anything V2 Small runs on GPU/HF)
        gray = cv2.cvtColor(out_u8, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        y_grad = np.linspace(0.25, 0.95, h, dtype=np.float32)[:, None]
        y_grad = np.repeat(y_grad, w, axis=1)
        blur_luma = cv2.GaussianBlur(gray.astype(np.float32) / 255.0, (31, 31), 0)
        depth_proxy = np.clip((0.65 * y_grad + 0.35 * (1.0 - blur_luma)) * 255.0, 0, 255).astype(np.uint8)
        depth_color = cv2.applyColorMap(depth_proxy, cv2.COLORMAP_INFERNO)
        depth_path = str(PROCESSED_DIR / f"depth_{uuid.uuid4().hex[:8]}.png")
        cv2.imwrite(depth_path, depth_color)

    lock = verify_property_reality_lock(image_path, str(out_path))
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "output_path": str(out_path),
        "depth_preview_path": depth_path,
        "reality_lock": lock,
        "elapsed_ms": elapsed_ms,
    }


def verify_property_reality_lock(original_path: str, candidate_path: str, threshold: float = 0.72) -> dict[str, Any]:
    """Compare candidate image against original property photo for structural & architectural preservation."""
    orig = cv2.imread(original_path)
    cand = cv2.imread(candidate_path)
    if orig is None or cand is None:
        raise ValueError("Both original and candidate images must be readable")

    h, w = orig.shape[:2]
    cand_resized = cv2.resize(cand, (w, h), interpolation=cv2.INTER_AREA)

    g1 = cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY).astype(np.float64)
    g2 = cv2.cvtColor(cand_resized, cv2.COLOR_BGR2GRAY).astype(np.float64)

    # SSIM computation (Wang et al.)
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    mu1 = cv2.GaussianBlur(g1, (11, 11), 1.5)
    mu2 = cv2.GaussianBlur(g2, (11, 11), 1.5)
    sigma1_sq = cv2.GaussianBlur(g1 * g1, (11, 11), 1.5) - mu1 * mu1
    sigma2_sq = cv2.GaussianBlur(g2 * g2, (11, 11), 1.5) - mu2 * mu2
    sigma12 = cv2.GaussianBlur(g1 * g2, (11, 11), 1.5) - mu1 * mu2
    ssim_map = ((2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)) / (
        (mu1 * mu1 + mu2 * mu2 + c1) * (sigma1_sq + sigma2_sq + c2)
    )
    ssim_score = float(np.mean(ssim_map))

    # Architectural edge overlap (dilated Canny IoU)
    e1 = cv2.Canny(g1.astype(np.uint8), 70, 170)
    e2 = cv2.Canny(g2.astype(np.uint8), 70, 170)
    kernel = np.ones((3, 3), np.uint8)
    e1_d = cv2.dilate(e1, kernel) > 0
    e2_d = cv2.dilate(e2, kernel) > 0
    intersection = float(np.logical_and(e1_d, e2_d).sum())
    union = float(np.logical_or(e1_d, e2_d).sum())
    edge_iou = intersection / max(union, 1.0)

    # Combined Reality Lock score
    combined = max(0.0, min(1.0, 0.65 * ssim_score + 0.35 * edge_iou))
    passed = combined >= threshold and ssim_score >= 0.68

    return {
        "ssim": round(ssim_score, 4),
        "edge_iou": round(edge_iou, 4),
        "reality_lock_score": round(combined, 4),
        "threshold": threshold,
        "passed": passed,
        "verdict": (
            "PASS — Actual room geometry, walls, windows, and layout preserved."
            if passed
            else "REJECTED — Structural distortion or unverified feature deviation detected."
        ),
    }


def remove_background_cpu(image_path: str) -> str:
    """CPU GrabCut foreground extraction fallback (for when GPU BiRefNet/Rembg is unavailable)."""
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bg_model = np.zeros((1, 65), np.float64)
    fg_model = np.zeros((1, 65), np.float64)
    rect = (max(4, int(w * 0.06)), max(4, int(h * 0.06)), max(10, int(w * 0.88)), max(10, int(h * 0.88)))
    cv2.grabCut(img, mask, rect, bg_model, fg_model, 4, cv2.GC_INIT_WITH_RECT)
    alpha = np.where((mask == 2) | (mask == 0), 0, 255).astype(np.uint8)
    alpha = cv2.GaussianBlur(alpha, (5, 5), 0)
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = alpha
    out_path = PROCESSED_DIR / f"cutout_{uuid.uuid4().hex[:10]}.png"
    cv2.imwrite(str(out_path), rgba)
    return str(out_path)


def generate_property_poster(
    image_path: str,
    title: str,
    sector: str,
    bhk: str,
    price_display: str,
    listing_type: str = "Rent",
    brand_name: str = "OLIVE ESTATE",
    tagline: str = "Your Gateway to Gurgaon Real Estate.",
    primary_color: str = "#42562e",
    secondary_color: str = "#d4af37",
    contact_phone: str = "",
    website: str = "",
    preset: str = "instagram_portrait",
    output_format: str = "png",
    is_virtual_staging: bool = False,
) -> dict[str, Any]:
    """Render a commercial-grade Olive Estate property poster with verified details."""
    t0 = time.perf_counter()
    sizes = {
        "instagram_portrait": (1080, 1350),
        "reel_cover": (1080, 1920),
        "square_post": (1080, 1080),
        "linkedin_banner": (1200, 628),
        "whatsapp_status": (1080, 1920),
    }
    target_w, target_h = sizes.get(preset, (1080, 1350))

    canvas = Image.new("RGB", (target_w, target_h), "#f5f7f0")
    draw = ImageDraw.Draw(canvas)

    # Top brand header bar
    header_h = int(target_h * 0.13)
    draw.rectangle([0, 0, target_w, header_h], fill=primary_color)
    draw.rectangle([0, header_h - 6, target_w, header_h], fill=secondary_color)

    f_brand = _get_font(max(28, int(target_w * 0.036)), bold=True)
    f_tag = _get_font(max(16, int(target_w * 0.018)), bold=False)
    f_badge = _get_font(max(18, int(target_w * 0.021)), bold=True)
    f_title = _get_font(max(30, int(target_w * 0.038)), bold=True)
    f_meta = _get_font(max(22, int(target_w * 0.025)), bold=False)
    f_price = _get_font(max(32, int(target_w * 0.04)), bold=True)

    draw.text((48, int(header_h * 0.22)), brand_name.upper(), fill="#ffffff", font=f_brand)
    draw.text((48, int(header_h * 0.58)), tagline, fill="#e8ede0", font=f_tag)

    # Listing type pill on top right
    pill_text = f"FOR {listing_type.upper()}"
    pill_w = 180
    pill_h = 46
    pill_x = target_w - pill_w - 44
    pill_y = int((header_h - pill_h) / 2)
    draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=22, fill=secondary_color)
    draw.text((pill_x + 28, pill_y + 10), pill_text, fill="#171f10", font=f_badge)

    # Property photo frame (center)
    photo_top = header_h + 28
    footer_h = int(target_h * 0.27)
    photo_bottom = target_h - footer_h - 24
    photo_box_w = target_w - 88
    photo_box_h = max(240, photo_bottom - photo_top)

    src = Image.open(image_path).convert("RGB")
    src_ratio = src.width / max(src.height, 1)
    box_ratio = photo_box_w / max(photo_box_h, 1)
    if src_ratio > box_ratio:
        new_h = photo_box_h
        new_w = int(new_h * src_ratio)
    else:
        new_w = photo_box_w
        new_h = int(new_w / src_ratio)
    src_resized = src.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = max(0, (new_w - photo_box_w) // 2)
    top = max(0, (new_h - photo_box_h) // 2)
    cropped = src_resized.crop((left, top, left + photo_box_w, top + photo_box_h))

    # Rounded mask for photo
    mask = Image.new("L", (photo_box_w, photo_box_h), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, photo_box_w, photo_box_h], radius=24, fill=255)
    canvas.paste(cropped, (44, photo_top), mask)

    # Reality Lock / Virtual Staging disclosure badge
    badge_txt = (
        "AI VIRTUAL STAGING PREVIEW" if is_virtual_staging else "VERIFIED ACTUAL PROPERTY PHOTO"
    )
    badge_bg = "#b45309" if is_virtual_staging else "#1f2937"
    draw.rounded_rectangle([64, photo_top + 20, 64 + 410, photo_top + 58], radius=12, fill=badge_bg)
    draw.text((80, photo_top + 28), badge_txt, fill="#ffffff", font=f_tag)

    # Footer details card
    footer_y = target_h - footer_h
    draw.rectangle([0, footer_y, target_w, target_h], fill="#171f10")
    draw.rectangle([0, footer_y, target_w, footer_y + 5], fill=secondary_color)

    draw.text((48, footer_y + 26), title[:42], fill="#ffffff", font=f_title)
    draw.text((48, footer_y + 82), f"{bhk}  •  {sector}, Gurgaon", fill="#d2dcc3", font=f_meta)
    draw.text((48, footer_y + 132), price_display, fill=secondary_color, font=f_price)

    contact_line = "  |  ".join(x for x in [contact_phone, website, "Olive Estate Verified"] if x)
    draw.text((48, target_h - 46), contact_line, fill="#b3c59b", font=f_tag)

    ext = output_format.lower()
    if ext not in ("png", "jpg", "jpeg", "webp"):
        ext = "png"
    out_path = POSTERS_DIR / f"poster_{uuid.uuid4().hex[:10]}.{ext}"
    save_fmt = "JPEG" if ext in ("jpg", "jpeg") else ext.upper()
    canvas.save(str(out_path), format=save_fmt, quality=94)

    return {
        "output_path": str(out_path),
        "width": target_w,
        "height": target_h,
        "format": ext,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def render_ken_burns_reel(
    image_paths: list[str],
    title: str,
    subtitle_lines: list[str],
    price_display: str = "",
    brand_tagline: str = "Your Gateway to Gurgaon Real Estate.",
    aspect: str = "9:16",
    seconds_per_slide: float = 3.0,
    fps: int = 24,
    audio_path: str | None = None,
    output_format: str = "mp4",
    is_virtual_staging: bool = False,
) -> dict[str, Any]:
    """Render a smooth CPU Ken Burns cinematic property reel using OpenCV + FFmpeg."""
    t0 = time.perf_counter()
    if not image_paths:
        raise ValueError("At least one verified property image is required")

    if aspect == "9:16":
        out_w, out_h = 720, 1280
    elif aspect == "1:1":
        out_w, out_h = 720, 720
    else:
        out_w, out_h = 1280, 720

    raw_video = RENDERS_DIR / f"raw_{uuid.uuid4().hex[:8]}.mp4"
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(raw_video), fourcc, float(fps), (out_w, out_h))
    if not writer.isOpened():
        raise RuntimeError("Failed to initialize OpenCV VideoWriter")

    frames_per_slide = max(12, int(seconds_per_slide * fps))
    fade_frames = min(8, frames_per_slide // 4)
    prev_last_frame: np.ndarray | None = None

    for idx, img_p in enumerate(image_paths[:10]):
        img = cv2.imread(img_p)
        if img is None:
            continue

        # Pre-fit image cleanly with margin for smooth zoom/pan
        ih, iw = img.shape[:2]
        scale = max((out_w * 1.18) / iw, (out_h * 1.18) / ih)
        resized = cv2.resize(img, (int(iw * scale), int(ih * scale)), interpolation=cv2.INTER_AREA)
        rh, rw = resized.shape[:2]

        zoom_in = idx % 2 == 0
        pan_dir = 1 if idx % 3 == 0 else -1

        for f_idx in range(frames_per_slide):
            p = f_idx / max(frames_per_slide - 1, 1)
            # Smooth cosine easing
            ease = 0.5 - 0.5 * math.cos(math.pi * p)
            z = (1.0 + 0.08 * ease) if zoom_in else (1.08 - 0.08 * ease)
            crop_w = int(out_w / z)
            crop_h = int(out_h / z)

            max_x = max(0, rw - crop_w)
            max_y = max(0, rh - crop_h)
            cx = int(max_x * (0.5 + 0.35 * pan_dir * (ease - 0.5)))
            cy = int(max_y * 0.5)
            cx = max(0, min(cx, max_x))
            cy = max(0, min(cy, max_y))

            crop = resized[cy : cy + crop_h, cx : cx + crop_w]
            frame = cv2.resize(crop, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

            # Subtle dark gradient lower third for verified text
            overlay = frame.copy()
            bar_top = int(out_h * 0.78)
            cv2.rectangle(overlay, (0, bar_top), (out_w, out_h), (23, 31, 16), -1)
            frame = cv2.addWeighted(overlay, 0.72, frame, 0.28, 0)

            # Top badge
            badge = "AI VIRTUAL STAGING" if is_virtual_staging else "OLIVE ESTATE • VERIFIED"
            cv2.rectangle(frame, (24, 24), (350, 58), (46, 59, 35), -1)
            cv2.putText(frame, badge, (36, 47), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (232, 237, 224), 1, cv2.LINE_AA)

            # Lower-third specs
            cv2.putText(frame, title[:36], (28, bar_top + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.78, (255, 255, 255), 2, cv2.LINE_AA)
            sub_txt = subtitle_lines[idx % len(subtitle_lines)] if subtitle_lines else brand_tagline
            cv2.putText(frame, sub_txt[:46], (28, bar_top + 78), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (210, 220, 195), 1, cv2.LINE_AA)
            if price_display:
                cv2.putText(frame, price_display, (28, bar_top + 118), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (88, 193, 229), 2, cv2.LINE_AA)
            cv2.putText(frame, brand_tagline, (28, out_h - 24), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (179, 197, 155), 1, cv2.LINE_AA)

            if prev_last_frame is not None and f_idx < fade_frames:
                alpha = (f_idx + 1) / float(fade_frames + 1)
                frame = cv2.addWeighted(frame, alpha, prev_last_frame, 1.0 - alpha, 0)

            writer.write(frame)
            if f_idx == frames_per_slide - 1:
                prev_last_frame = frame.copy()

    writer.release()

    # Re-encode with FFmpeg for web-compatible H.264 / WebM + mux audio if present
    ffmpeg_exe = get_ffmpeg_exe()
    ext = "webm" if output_format.lower() == "webm" else "mp4"
    final_path = RENDERS_DIR / f"reel_{uuid.uuid4().hex[:10]}.{ext}"

    if ffmpeg_exe:
        cmd = [ffmpeg_exe, "-y", "-i", str(raw_video)]
        if audio_path and Path(audio_path).exists():
            cmd.extend(["-i", audio_path, "-shortest"])
        if ext == "mp4":
            cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
            if audio_path and Path(audio_path).exists():
                cmd.extend(["-c:a", "aac", "-b:a", "128k"])
        else:
            cmd.extend(["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0"])
        cmd.append(str(final_path))
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if proc.returncode == 0 and final_path.exists():
            raw_video.unlink(missing_ok=True)
        else:
            # Fallback to raw mp4 if libx264 unavailable
            final_path = raw_video
    else:
        final_path = raw_video

    duration_sec = round(len(image_paths[:10]) * seconds_per_slide, 2)
    return {
        "output_path": str(final_path),
        "width": out_w,
        "height": out_h,
        "fps": fps,
        "duration_sec": duration_sec,
        "file_size_bytes": final_path.stat().st_size,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def render_video_editor_export(
    clip_paths: list[str],
    trim_start: float = 0.0,
    trim_duration: float = 0.0,
    speed: float = 1.0,
    brightness: float = 0.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    stabilize: bool = False,
    crop_aspect: str = "original",
    chroma_key_hex: str = "",
    watermark_text: str = "",
    subtitle_srt_path: str | None = None,
    resolution: str = "1080p",
    output_format: str = "mp4",
    audio_mix_path: str | None = None,
) -> dict[str, Any]:
    """Real FFmpeg multi-clip concat, crop, stabilize, speed, color-grading, chromakey, watermark, subtitles & audio mix."""
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        raise RuntimeError("FFmpeg binary not found on system or imageio-ffmpeg")
    if not clip_paths:
        raise ValueError("At least one video clip is required")

    t0 = time.perf_counter()
    res_map = {"720p": "scale=1280:-2", "1080p": "scale=1920:-2", "4k": "scale=3840:-2"}
    vf_parts: list[str] = []

    if crop_aspect == "9:16":
        vf_parts.append("crop=ih*9/16:ih:(iw-ih*9/16)/2:0")
    elif crop_aspect == "1:1":
        vf_parts.append("crop=min(iw\\,ih):min(iw\\,ih)")
    elif crop_aspect == "16:9":
        vf_parts.append("crop=iw:iw*9/16:0:(ih-iw*9/16)/2")

    vf_parts.append(res_map.get(resolution.lower(), "scale=1280:-2"))

    if stabilize:
        vf_parts.append("deshake")
    if abs(speed - 1.0) > 0.05:
        vf_parts.append(f"setpts={1.0 / max(0.25, min(speed, 4.0)):.3f}*PTS")
    if abs(brightness) > 0.01 or abs(contrast - 1.0) > 0.01 or abs(saturation - 1.0) > 0.01:
        vf_parts.append(f"eq=brightness={brightness:.2f}:contrast={contrast:.2f}:saturation={saturation:.2f}")
    if chroma_key_hex:
        clean_hex = chroma_key_hex.lstrip("#")
        vf_parts.append(f"chromakey=0x{clean_hex}:0.12:0.15")
    if watermark_text:
        safe_txt = watermark_text.replace(":", r"\:").replace("'", "")
        vf_parts.append(
            f"drawtext=text='{safe_txt}':fontcolor=white@0.85:fontsize=22:box=1:boxcolor=black@0.45:boxborderw=8:x=24:y=h-th-24"
        )
    if subtitle_srt_path and Path(subtitle_srt_path).exists():
        esc_srt = str(Path(subtitle_srt_path)).replace("\\", "/").replace(":", r"\:")
        vf_parts.append(f"subtitles='{esc_srt}'")

    ext = "webm" if output_format.lower() == "webm" else "mp4"
    out_path = RENDERS_DIR / f"edited_{uuid.uuid4().hex[:10]}.{ext}"

    concat_list_file: Path | None = None
    cmd = [ffmpeg_exe, "-y"]
    if len(clip_paths) > 1:
        concat_list_file = RENDERS_DIR / f"concat_{uuid.uuid4().hex[:8]}.txt"
        concat_list_file.write_text(
            "\n".join(f"file '{Path(cp).as_posix()}'" for cp in clip_paths),
            encoding="utf-8",
        )
        cmd.extend(["-f", "concat", "-safe", "0", "-i", str(concat_list_file)])
    else:
        if trim_start > 0:
            cmd.extend(["-ss", str(trim_start)])
        cmd.extend(["-i", clip_paths[0]])
        if trim_duration > 0:
            cmd.extend(["-t", str(trim_duration)])

    if audio_mix_path and Path(audio_mix_path).exists():
        cmd.extend(["-i", audio_mix_path, "-shortest"])

    cmd.extend(["-vf", ",".join(vf_parts)])
    if ext == "mp4":
        cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
        if audio_mix_path and Path(audio_mix_path).exists():
            cmd.extend(["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac"])
    else:
        cmd.extend(["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0"])

    cmd.append(str(out_path))
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    if concat_list_file:
        concat_list_file.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg render failed: {proc.stderr[-500:]}")

    return {
        "output_path": str(out_path),
        "file_size_bytes": out_path.stat().st_size,
        "resolution": resolution,
        "format": ext,
        "clips_merged": len(clip_paths),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


async def synthesize_voice_and_subtitles(
    text: str,
    voice_id: str = "en-IN-NeerjaNeural",
    rate: str = "+0%",
    engine: str = "edge-tts",
) -> dict[str, Any]:
    """Generate voice-over audio + synchronized .srt subtitles."""
    t0 = time.perf_counter()
    uid = uuid.uuid4().hex[:10]
    audio_path = AUDIO_DIR / f"vo_{uid}.mp3"
    srt_path = AUDIO_DIR / f"vo_{uid}.srt"

    used_engine = engine
    if engine == "edge-tts":
        try:
            import edge_tts

            communicate = edge_tts.Communicate(text, voice_id, rate=rate)
            submaker = edge_tts.SubMaker()
            with audio_path.open("wb") as audio_file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_file.write(chunk["data"])
                    elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                        submaker.feed(chunk)
            srt_content = submaker.get_srt()
            if not srt_content.strip():
                srt_content = f"1\n00:00:00,000 --> 00:00:08,000\n{text}\n"
            srt_path.write_text(srt_content, encoding="utf-8")
        except Exception:
            used_engine = "sapi5-offline"

    if used_engine != "edge-tts":
        # Offline Windows SAPI5 fallback (zero network, commercially safe)
        import pyttsx3

        wav_path = AUDIO_DIR / f"vo_{uid}.wav"
        eng = pyttsx3.init()
        eng.save_to_file(text, str(wav_path))
        eng.runAndWait()
        audio_path = wav_path
        words = text.split()
        est_sec = max(2.0, len(words) / 2.3)
        srt_path.write_text(
            f"1\n00:00:00,000 --> 00:00:{int(est_sec):02d},000\n{text}\n",
            encoding="utf-8",
        )

    return {
        "audio_path": str(audio_path),
        "srt_path": str(srt_path),
        "engine_used": used_engine,
        "file_size_bytes": audio_path.stat().st_size if audio_path.exists() else 0,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def render_graphic_canvas(
    width: int,
    height: int,
    background_color: str,
    layers: list[dict[str, Any]],
    output_format: str = "png",
) -> dict[str, Any]:
    """Render Canva-style layered graphic design canvas to PNG/JPEG/WebP."""
    canvas = Image.new("RGBA", (width, height), background_color)
    draw = ImageDraw.Draw(canvas)

    for layer in layers:
        ltype = layer.get("type", "text")
        x = int(layer.get("x", 40))
        y = int(layer.get("y", 40))
        if ltype == "rect":
            w = int(layer.get("width", 200))
            h = int(layer.get("height", 100))
            fill = layer.get("color", "#42562e")
            radius = int(layer.get("radius", 12))
            draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill)
        elif ltype == "image" and layer.get("file_path") and Path(layer["file_path"]).exists():
            im = Image.open(layer["file_path"]).convert("RGBA")
            w = int(layer.get("width", im.width))
            h = int(layer.get("height", im.height))
            im = im.resize((w, h), Image.Resampling.LANCZOS)
            canvas.alpha_composite(im, (x, y))
        elif ltype == "text":
            txt = str(layer.get("text", ""))
            size = int(layer.get("font_size", 36))
            color = layer.get("color", "#171f10")
            bold = bool(layer.get("bold", False))
            draw.text((x, y), txt, fill=color, font=_get_font(size, bold=bold))

    ext = output_format.lower()
    if ext not in ("png", "jpg", "jpeg", "webp"):
        ext = "png"
    out_path = POSTERS_DIR / f"design_{uuid.uuid4().hex[:10]}.{ext}"
    if ext in ("jpg", "jpeg"):
        canvas.convert("RGB").save(str(out_path), format="JPEG", quality=94)
    else:
        canvas.save(str(out_path), format=ext.upper())
    return {"output_path": str(out_path), "width": width, "height": height, "format": ext}


def correct_perspective_and_lens(
    image_path: str,
    vertical_tilt: float = 0.05,
    horizontal_tilt: float = 0.0,
) -> dict[str, Any]:
    """Conservative architectural keystone / perspective correction via OpenCV warpPerspective."""
    t0 = time.perf_counter()
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot load image: {image_path}")
    h, w = img.shape[:2]
    vt = max(-0.14, min(0.14, vertical_tilt))
    ht = max(-0.14, min(0.14, horizontal_tilt))

    src_pts = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dx = w * vt * 0.5
    dy = h * ht * 0.5
    dst_pts = np.float32([
        [max(0.0, dx), max(0.0, dy)],
        [min(float(w), w - dx), max(0.0, -dy)],
        [min(float(w), w + dx * 0.2), min(float(h), h + dy)],
        [max(0.0, -dx * 0.2), min(float(h), h - dy)],
    ])
    matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
    warped = cv2.warpPerspective(img, matrix, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    out_path = PROCESSED_DIR / f"perspective_{uuid.uuid4().hex[:10]}.jpg"
    cv2.imwrite(str(out_path), warped, [cv2.IMWRITE_JPEG_QUALITY, 94])
    lock = verify_property_reality_lock(image_path, str(out_path), threshold=0.60)
    return {
        "output_path": str(out_path),
        "reality_lock": lock,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def render_comparison_video(
    image_a_path: str,
    image_b_path: str,
    title_a: str,
    title_b: str,
    price_a: str,
    price_b: str,
    duration_sec: float = 5.0,
    fps: int = 24,
) -> dict[str, Any]:
    """Render a side-by-side Gurgaon Property Comparison Reel (MP4) on CPU."""
    t0 = time.perf_counter()
    im_a = cv2.imread(image_a_path)
    im_b = cv2.imread(image_b_path)
    if im_a is None or im_b is None:
        raise ValueError("Both property images are required for comparison video")

    out_w, out_h = 1280, 720
    half_w = out_w // 2
    raw_video = RENDERS_DIR / f"cmp_raw_{uuid.uuid4().hex[:8]}.mp4"
    writer = cv2.VideoWriter(str(raw_video), cv2.VideoWriter_fourcc(*"mp4v"), float(fps), (out_w, out_h))

    frames = max(24, int(duration_sec * fps))
    a_fit = cv2.resize(im_a, (int(half_w * 1.1), int(out_h * 1.1)), interpolation=cv2.INTER_AREA)
    b_fit = cv2.resize(im_b, (int(half_w * 1.1), int(out_h * 1.1)), interpolation=cv2.INTER_AREA)

    for f_idx in range(frames):
        p = f_idx / max(frames - 1, 1)
        ease = 0.5 - 0.5 * math.cos(math.pi * p)
        z = 1.0 + 0.06 * ease
        cw, ch = int(half_w / z), int(out_h / z)
        ox_a = max(0, (a_fit.shape[1] - cw) // 2)
        oy_a = max(0, (a_fit.shape[0] - ch) // 2)
        ox_b = max(0, (b_fit.shape[1] - cw) // 2)
        oy_b = max(0, (b_fit.shape[0] - ch) // 2)
        left = cv2.resize(a_fit[oy_a : oy_a + ch, ox_a : ox_a + cw], (half_w, out_h))
        right = cv2.resize(b_fit[oy_b : oy_b + ch, ox_b : ox_b + cw], (half_w, out_h))

        frame = np.hstack([left, right])
        cv2.line(frame, (half_w, 0), (half_w, out_h), (55, 175, 212), 4)
        cv2.rectangle(frame, (0, out_h - 115), (out_w, out_h), (23, 31, 16), -1)
        cv2.putText(frame, "PROPERTY COMPARISON • OLIVE ESTATE", (24, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (232, 237, 224), 2, cv2.LINE_AA)
        cv2.putText(frame, title_a[:28], (24, out_h - 72), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, price_a, (24, out_h - 32), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (88, 193, 229), 2, cv2.LINE_AA)
        cv2.putText(frame, title_b[:28], (half_w + 24, out_h - 72), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, price_b, (half_w + 24, out_h - 32), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (88, 193, 229), 2, cv2.LINE_AA)
        writer.write(frame)

    writer.release()
    ffmpeg_exe = get_ffmpeg_exe()
    final_path = RENDERS_DIR / f"comparison_{uuid.uuid4().hex[:10]}.mp4"
    if ffmpeg_exe:
        proc = subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(raw_video), "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(final_path)],
            capture_output=True,
            text=True,
            timeout=180,
        )
        if proc.returncode == 0 and final_path.exists():
            raw_video.unlink(missing_ok=True)
        else:
            final_path = raw_video
    else:
        final_path = raw_video

    return {
        "output_path": str(final_path),
        "file_size_bytes": final_path.stat().st_size,
        "duration_sec": duration_sec,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def enhance_audio_ffmpeg(audio_path: str, denoise: bool = True, normalize: bool = True) -> dict[str, Any]:
    """Apply real FFmpeg noise reduction (afftdn) and loudness normalization (loudnorm)."""
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        raise RuntimeError("FFmpeg not available")
    t0 = time.perf_counter()
    af = []
    if denoise:
        af.append("afftdn=nf=-25")
    if normalize:
        af.append("loudnorm=I=-16:TP=-1.5:LRA=11")
    out_path = AUDIO_DIR / f"clean_{uuid.uuid4().hex[:10]}.mp3"
    cmd = [ffmpeg_exe, "-y", "-i", audio_path]
    if af:
        cmd.extend(["-af", ",".join(af)])
    cmd.extend(["-c:a", "libmp3lame", "-b:a", "192k", str(out_path)])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if proc.returncode != 0:
        raise RuntimeError(f"Audio enhance failed: {proc.stderr[-300:]}")
    return {
        "output_path": str(out_path),
        "file_size_bytes": out_path.stat().st_size,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def mix_audio_tracks_ffmpeg(voice_path: str, bgm_path: str, bgm_volume: float = 0.2) -> dict[str, Any]:
    """Mix voice-over track with background music using FFmpeg amix."""
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        raise RuntimeError("FFmpeg not available")
    t0 = time.perf_counter()
    out_path = AUDIO_DIR / f"mix_{uuid.uuid4().hex[:10]}.mp3"
    vol = max(0.05, min(0.8, bgm_volume))
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        voice_path,
        "-i",
        bgm_path,
        "-filter_complex",
        f"[1:a]volume={vol:.2f}[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[out]",
        "-map",
        "[out]",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "192k",
        str(out_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if proc.returncode != 0:
        raise RuntimeError(f"Audio mix failed: {proc.stderr[-300:]}")
    return {
        "output_path": str(out_path),
        "file_size_bytes": out_path.stat().st_size,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def render_panorama_tour_video(
    image_path: str,
    title: str,
    subtitle: str = "360 / Wide Architectural Sweep • Olive Estate",
    duration_sec: float = 6.0,
    fps: int = 24,
) -> dict[str, Any]:
    """Render a smooth horizontal 360-style / panoramic sweep tour from wide property media."""
    t0 = time.perf_counter()
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot load image: {image_path}")
    ih, iw = img.shape[:2]
    out_w, out_h = 1280, 720

    # Ensure sufficient horizontal width for panoramic pan
    scale = max(float(out_h) / ih, (out_w * 1.45) / iw)
    resized = cv2.resize(img, (int(iw * scale), int(ih * scale)), interpolation=cv2.INTER_CUBIC)
    rh, rw = resized.shape[:2]
    y_off = max(0, (rh - out_h) // 2)
    max_x = max(1, rw - out_w)

    raw_video = RENDERS_DIR / f"pano_raw_{uuid.uuid4().hex[:8]}.mp4"
    writer = cv2.VideoWriter(str(raw_video), cv2.VideoWriter_fourcc(*"mp4v"), float(fps), (out_w, out_h))
    frames = max(24, int(duration_sec * fps))

    for f_idx in range(frames):
        p = f_idx / max(frames - 1, 1)
        ease = 0.5 - 0.5 * math.cos(math.pi * p)
        x_off = int(max_x * ease)
        frame = resized[y_off : y_off + out_h, x_off : x_off + out_w].copy()
        if frame.shape[0] != out_h or frame.shape[1] != out_w:
            frame = cv2.resize(frame, (out_w, out_h))
        cv2.rectangle(frame, (0, out_h - 86), (out_w, out_h), (23, 31, 16), -1)
        cv2.putText(frame, f"{title[:40]}  |  360 TOUR", (28, out_h - 46), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, subtitle[:62], (28, out_h - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (179, 197, 155), 1, cv2.LINE_AA)
        writer.write(frame)
    writer.release()

    ffmpeg_exe = get_ffmpeg_exe()
    final_path = RENDERS_DIR / f"pano_{uuid.uuid4().hex[:10]}.mp4"
    if ffmpeg_exe:
        proc = subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(raw_video), "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(final_path)],
            capture_output=True,
            text=True,
            timeout=180,
        )
        if proc.returncode == 0 and final_path.exists():
            raw_video.unlink(missing_ok=True)
        else:
            final_path = raw_video
    else:
        final_path = raw_video

    return {
        "output_path": str(final_path),
        "file_size_bytes": final_path.stat().st_size,
        "duration_sec": duration_sec,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def inpaint_object_cpu(
    image_path: str,
    x_pct: float = 0.4,
    y_pct: float = 0.4,
    w_pct: float = 0.15,
    h_pct: float = 0.15,
) -> dict[str, Any]:
    """Conservative CPU object/clutter removal using OpenCV Telea inpainting."""
    t0 = time.perf_counter()
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot load image: {image_path}")
    h, w = img.shape[:2]
    x1 = max(0, min(w - 2, int(x_pct * w)))
    y1 = max(0, min(h - 2, int(y_pct * h)))
    x2 = max(x1 + 2, min(w, int((x_pct + w_pct) * w)))
    y2 = max(y1 + 2, min(h, int((y_pct + h_pct) * h)))

    mask = np.zeros((h, w), dtype=np.uint8)
    mask[y1:y2, x1:x2] = 255
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)

    out_path = PROCESSED_DIR / f"inpaint_{uuid.uuid4().hex[:10]}.jpg"
    cv2.imwrite(str(out_path), cleaned, [cv2.IMWRITE_JPEG_QUALITY, 94])
    lock = verify_property_reality_lock(image_path, str(out_path), threshold=0.72)
    return {
        "output_path": str(out_path),
        "reality_lock": lock,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def generate_royalty_free_bgm(duration_sec: float = 12.0, mood: str = "warm") -> dict[str, Any]:
    """Synthesize 100% copyright-free calm ambient real-estate background music on CPU."""
    import wave

    t0 = time.perf_counter()
    sr = 22050
    dur = max(4.0, min(60.0, duration_sec))
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)

    # Warm major-9th / pentatonic pad chords
    freqs = [220.0, 277.18, 329.63, 415.30] if mood == "warm" else [196.0, 246.94, 293.66, 392.0]
    signal = np.zeros_like(t)
    for idx, f in enumerate(freqs):
        lfo = 0.75 + 0.25 * np.sin(2 * math.pi * (0.18 + idx * 0.05) * t)
        signal += np.sin(2 * math.pi * f * t) * lfo * (0.18 / len(freqs))

    # Gentle fade in/out
    fade_len = min(int(sr * 1.2), len(signal) // 4)
    if fade_len > 0:
        signal[:fade_len] *= np.linspace(0.0, 1.0, fade_len)
        signal[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)

    pcm = np.clip(signal * 32767.0, -32767, 32767).astype(np.int16)
    wav_path = AUDIO_DIR / f"bgm_{uuid.uuid4().hex[:10]}.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    ffmpeg_exe = get_ffmpeg_exe()
    out_path = AUDIO_DIR / f"bgm_{uuid.uuid4().hex[:10]}.mp3"
    if ffmpeg_exe:
        proc = subprocess.run(
            [ffmpeg_exe, "-y", "-i", str(wav_path), "-c:a", "libmp3lame", "-b:a", "128k", str(out_path)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode == 0 and out_path.exists():
            wav_path.unlink(missing_ok=True)
        else:
            out_path = wav_path
    else:
        out_path = wav_path

    return {
        "output_path": str(out_path),
        "duration_sec": dur,
        "file_size_bytes": out_path.stat().st_size,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }


def _sec_to_srt_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        ms = 999
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def probe_video_info(video_path: str) -> dict[str, Any]:
    """Inspect video resolution, fps, frame count, and duration via OpenCV."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return {"playable": False, "width": 0, "height": 0, "fps": 0.0, "duration_sec": 0.0}
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0)
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    ok, _ = cap.read()
    cap.release()
    dur = round(frames / max(fps, 1.0), 2) if frames > 0 else 0.0
    return {
        "playable": bool(ok and w > 0 and h > 0),
        "width": w,
        "height": h,
        "fps": round(fps, 2),
        "duration_sec": dur,
    }


def render_social_hub_video(
    source_paths: list[str],
    trim_start: float = 0.0,
    trim_end: float = 0.0,
    aspect_ratio: str = "9:16",
    platform_preset: str = "instagram_reel",
    text_overlay: str = "",
    text_color: str = "white",
    text_size: int = 34,
    text_position: str = "bottom",
    text_start: float = 0.0,
    text_end: float = 0.0,
    watermark_text: str = "",
    watermark_opacity: float = 0.75,
    watermark_start: float = 0.0,
    watermark_end: float = 0.0,
    subtitle_cues: list[dict[str, Any]] | None = None,
    mute_audio: bool = False,
    audio_volume: float = 1.0,
    audio_fade_in: float = 0.0,
    audio_fade_out: float = 0.0,
    audio_override_path: str | None = None,
    speed: float = 1.0,
    brightness: float = 0.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    cover_time_sec: float = 0.5,
) -> dict[str, Any]:
    """Non-destructive Social Hub Video Studio FFmpeg render with aspect presets, watermark, subtitles, audio fade & cover frame."""
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        raise RuntimeError("FFmpeg binary is not available on this system.")
    if not source_paths:
        raise ValueError("At least one source video file is required.")
    for sp in source_paths:
        if not Path(sp).exists():
            raise FileNotFoundError(f"Source video file not found: {sp}")

    t0 = time.perf_counter()
    aspect_dims = {
        "9:16": (720, 1280),
        "1:1": (720, 720),
        "4:5": (720, 900),
        "16:9": (1280, 720),
    }

    vf_parts: list[str] = []
    if aspect_ratio in aspect_dims:
        tw, th = aspect_dims[aspect_ratio]
        # Scale up to cover target box then center-crop cleanly (always preserves orientation)
        vf_parts.append(
            f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},setsar=1"
        )
    else:
        vf_parts.append("scale=trunc(iw/2)*2:trunc(ih/2)*2")

    spd = max(0.5, min(2.0, float(speed or 1.0)))
    if abs(spd - 1.0) > 0.03:
        vf_parts.append(f"setpts={1.0 / spd:.3f}*PTS")

    if abs(brightness) > 0.01 or abs(contrast - 1.0) > 0.01 or abs(saturation - 1.0) > 0.01:
        vf_parts.append(f"eq=brightness={brightness:.2f}:contrast={contrast:.2f}:saturation={saturation:.2f}")

    # Text overlay with timing & position
    if text_overlay.strip():
        safe_txt = text_overlay.strip().replace("\\", "").replace(":", r"\:").replace("'", "")
        y_expr = "48" if text_position == "top" else ("(h-text_h)/2" if text_position == "center" else "h-text_h-110")
        enable_clause = ""
        if text_end > text_start:
            enable_clause = f":enable='between(t,{max(0.0, text_start):.2f},{text_end:.2f})'"
        clean_color = text_color.lstrip("#") if text_color.startswith("#") else text_color
        if text_color.startswith("#"):
            clean_color = f"0x{clean_color}"
        vf_parts.append(
            f"drawtext=text='{safe_txt}':fontcolor={clean_color}:fontsize={max(16, min(72, int(text_size)))}:"
            f"box=1:boxcolor=black@0.48:boxborderw=10:x=(w-text_w)/2:y={y_expr}{enable_clause}"
        )

    # Brand watermark / logo text with opacity & timing
    if watermark_text.strip():
        safe_wm = watermark_text.strip().replace("\\", "").replace(":", r"\:").replace("'", "")
        op = max(0.1, min(1.0, float(watermark_opacity)))
        wm_enable = ""
        if watermark_end > watermark_start:
            wm_enable = f":enable='between(t,{max(0.0, watermark_start):.2f},{watermark_end:.2f})'"
        vf_parts.append(
            f"drawtext=text='{safe_wm}':fontcolor=white@{op:.2f}:fontsize=20:"
            f"box=1:boxcolor=0x171f10@{op * 0.65:.2f}:boxborderw=8:x=24:y=24{wm_enable}"
        )

    # Editable subtitle cues -> temporary SRT file burned in with FFmpeg subtitles filter
    srt_file: Path | None = None
    if subtitle_cues:
        srt_lines: list[str] = []
        idx = 1
        for cue in subtitle_cues:
            txt = str(cue.get("text", "")).strip()
            if not txt:
                continue
            st = float(cue.get("start", 0.0))
            en = float(cue.get("end", st + 2.5))
            if en <= st:
                en = st + 1.5
            srt_lines.append(f"{idx}\n{_sec_to_srt_ts(st)} --> {_sec_to_srt_ts(en)}\n{txt}\n")
            idx += 1
        if srt_lines:
            srt_file = RENDERS_DIR / f"sub_{uuid.uuid4().hex[:8]}.srt"
            srt_file.write_text("\n".join(srt_lines), encoding="utf-8")
            esc_srt = str(srt_file).replace("\\", "/").replace(":", r"\:")
            vf_parts.append(
                f"subtitles='{esc_srt}':force_style='FontSize=16,PrimaryColour=&H00FFFFFF,OutlineColour=&H00171F10,BorderStyle=3,MarginV=36'"
            )

    out_path = RENDERS_DIR / f"hub_{platform_preset}_{uuid.uuid4().hex[:10]}.mp4"
    cover_path = RENDERS_DIR / f"cover_{uuid.uuid4().hex[:10]}.png"
    concat_file: Path | None = None

    cmd = [ffmpeg_exe, "-y"]
    if len(source_paths) > 1:
        concat_file = RENDERS_DIR / f"hub_concat_{uuid.uuid4().hex[:8]}.txt"
        concat_file.write_text("\n".join(f"file '{Path(p).as_posix()}'" for p in source_paths), encoding="utf-8")
        cmd.extend(["-f", "concat", "-safe", "0", "-i", str(concat_file)])
    else:
        if trim_start > 0:
            cmd.extend(["-ss", f"{trim_start:.2f}"])
        cmd.extend(["-i", source_paths[0]])
        if trim_end > trim_start and trim_end > 0:
            cmd.extend(["-t", f"{trim_end - max(0.0, trim_start):.2f}"])

    has_ext_audio = bool(audio_override_path and Path(audio_override_path).exists())
    if has_ext_audio:
        cmd.extend(["-i", str(audio_override_path), "-shortest"])

    cmd.extend(["-vf", ",".join(vf_parts)])
    cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])

    if mute_audio and not has_ext_audio:
        cmd.append("-an")
    else:
        af_parts: list[str] = []
        vol = max(0.0, min(2.0, float(audio_volume)))
        if abs(vol - 1.0) > 0.02:
            af_parts.append(f"volume={vol:.2f}")
        if audio_fade_in > 0:
            af_parts.append(f"afade=t=in:st=0:d={audio_fade_in:.2f}")
        if audio_fade_out > 0:
            probe_in = probe_video_info(source_paths[0])
            clip_len = (trim_end - trim_start) if (trim_end > trim_start) else probe_in.get("duration_sec", 5.0)
            fade_st = max(0.0, float(clip_len) - float(audio_fade_out))
            af_parts.append(f"afade=t=out:st={fade_st:.2f}:d={audio_fade_out:.2f}")
        if has_ext_audio:
            cmd.extend(["-map", "0:v:0", "-map", "1:a:0"])
        if af_parts:
            cmd.extend(["-af", ",".join(af_parts)])
        cmd.extend(["-c:a", "aac", "-b:a", "128k"])

    cmd.append(str(out_path))
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    finally:
        if concat_file:
            concat_file.unlink(missing_ok=True)

    if proc.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"FFmpeg video render failed: {proc.stderr[-500:] if proc.stderr else 'Unknown error'}")

    info = probe_video_info(str(out_path))
    if not info["playable"]:
        raise RuntimeError("Rendered output failed playability check (zero readable frames).")

    # Extract cover/thumbnail frame
    cover_ts = max(0.0, min(float(cover_time_sec), max(0.0, info["duration_sec"] - 0.1)))
    subprocess.run(
        [ffmpeg_exe, "-y", "-ss", f"{cover_ts:.2f}", "-i", str(out_path), "-vframes", "1", str(cover_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )

    return {
        "output_path": str(out_path),
        "srt_path": str(srt_file) if srt_file and srt_file.exists() else "",
        "cover_path": str(cover_path) if cover_path.exists() else "",
        "width": info["width"],
        "height": info["height"],
        "duration_sec": info["duration_sec"],
        "playable": info["playable"],
        "file_size_bytes": out_path.stat().st_size,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
    }
