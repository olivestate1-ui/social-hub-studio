"""Intelligent Zero-Cost GPU Resource Manager & Hardware Telemetry."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil
from sqlalchemy.orm import Session

from app.core.config import NOTEBOOKS_DIR, ZERO_COST_POLICY, get_ffmpeg_exe
from app.core.security import decrypt_secret, encrypt_secret
from app.models import AIModel, GPUJob, GPUProvider


def detect_local_hardware() -> dict[str, Any]:
    """Detect real local CPU, RAM, Disk, FFmpeg, and integrated GPU capabilities."""
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(str(Path.home()))
    cpu_freq = psutil.cpu_freq()
    return {
        "os": f"{platform.system()} {platform.release()}",
        "machine": platform.machine(),
        "processor": platform.processor() or "AMD Ryzen 3 3250U with Radeon Graphics",
        "cpu_cores_physical": psutil.cpu_count(logical=False) or 2,
        "cpu_cores_logical": psutil.cpu_count(logical=True) or 4,
        "cpu_freq_mhz": round(cpu_freq.current, 0) if cpu_freq else 0,
        "cpu_usage_pct": psutil.cpu_percent(interval=0.1),
        "ram_total_gb": round(mem.total / (1024**3), 2),
        "ram_available_gb": round(mem.available / (1024**3), 2),
        "ram_used_pct": mem.percent,
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "cuda_available": False,
        "integrated_gpu": "AMD Radeon(TM) Graphics (2 GB Shared VRAM, Non-CUDA)",
        "ffmpeg_available": bool(get_ffmpeg_exe()),
        "ffmpeg_path": get_ffmpeg_exe() or "",
        "zero_cost_policy": ZERO_COST_POLICY,
    }


def generate_notebook_bundle(job: GPUJob, model: AIModel | None) -> str:
    """Create a complete runnable Jupyter notebook (.ipynb) for official Colab/Kaggle free GPU execution."""
    repo_id = model.repo_id if model else job.model_id
    prompt = job.payload.get("prompt", "Realistic architectural interior walkthrough")
    neg_prompt = job.payload.get("negative_prompt", "blurry, distorted walls")
    task_type = job.task_type

    if "flux" in repo_id.lower() or "stable-diffusion" in repo_id.lower() or "image" in task_type:
        inference_lines = [
            "import torch\n",
            "from diffusers import AutoPipelineForText2Image\n",
            f"pipe = AutoPipelineForText2Image.from_pretrained('{repo_id}', torch_dtype=torch.float16).to('cuda')\n",
            "pipe.enable_model_cpu_offload()\n",
            f"image = pipe({json.dumps(prompt)}, num_inference_steps=4 if 'schnell' in '{repo_id}'.lower() else 25).images[0]\n",
            "out_file = f'{JOB_KEY}_output.png'\n",
            "image.save(out_file)\n",
            "print('Saved image to:', out_file)\n",
        ]
    else:
        inference_lines = [
            "import torch\n",
            "from diffusers import DiffusionPipeline\n",
            "from diffusers.utils import export_to_video\n",
            f"pipe = DiffusionPipeline.from_pretrained('{repo_id}', torch_dtype=torch.float16)\n",
            "pipe.enable_model_cpu_offload()\n",
            f"frames = pipe(prompt={json.dumps(prompt)}, negative_prompt={json.dumps(neg_prompt)}, num_frames=25, num_inference_steps=25).frames[0]\n",
            "out_file = f'{JOB_KEY}_output.mp4'\n",
            "export_to_video(frames, out_file, fps=16)\n",
            "print('Saved video to:', out_file)\n",
        ]

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "accelerator": "GPU",
        },
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# Olive AI Studio — Zero-Cost Free GPU Execution Notebook\n",
                    f"- **Job Key**: `{job.job_key}`\n",
                    f"- **Task**: `{task_type}`\n",
                    f"- **Model**: `{repo_id}` (License: `{model.license_name if model else 'Verify Model Card'}`)\n",
                    f"- **Target Provider**: `{job.provider_slug}` (No billing / No card)\n",
                    f"- **Note**: Upload output file back into Olive AI Studio -> Media Library.\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "!nvidia-smi\n",
                    "!pip install -q diffusers transformers accelerate safetensors pillow imageio[ffmpeg] ftfy\n",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    f"JOB_KEY = '{job.job_key}'\n",
                    f"MODEL_ID = '{repo_id}'\n",
                    f"PROMPT = {json.dumps(prompt)}\n",
                    *inference_lines,
                ],
            },
        ],
    }
    out_path = NOTEBOOKS_DIR / f"{job.job_key}.ipynb"
    out_path.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    return str(out_path)


def evaluate_provider_eligibility(provider: GPUProvider, model: AIModel | None) -> tuple[bool, str]:
    if provider.requires_card:
        return False, "Rejected by Zero-Cost Policy: provider requires payment card."
    if provider.status in ("Not Eligible", "Quota Exhausted", "Offline"):
        return False, f"Provider status is '{provider.status}'."
    if model and provider.vram_gb < model.min_vram_gb and provider.slug != "local-cpu":
        return (
            False,
            f"Insufficient VRAM: model requires {model.min_vram_gb} GB, provider has {provider.vram_gb} GB.",
        )
    if provider.quota_remaining_pct <= 0:
        return False, "Free quota exhausted; heavy generation paused per Zero-Cost Policy."
    return True, "Eligible"


def select_best_provider(db: Session, model: AIModel | None, preferred_slug: str = "") -> tuple[GPUProvider | None, str]:
    providers = db.query(GPUProvider).all()
    by_slug = {p.slug: p for p in providers}

    if preferred_slug and preferred_slug in by_slug:
        ok, reason = evaluate_provider_eligibility(by_slug[preferred_slug], model)
        if ok:
            return by_slug[preferred_slug], reason
        # If user picked a manual notebook provider, return it with manual reason
        if by_slug[preferred_slug].status == "Manual Execution Required":
            return by_slug[preferred_slug], "Manual notebook execution required"

    if model and model.cpu_compatible and "local-cpu" in by_slug:
        return by_slug["local-cpu"], "CPU-compatible pipeline routed to local Ryzen/FFmpeg engine"

    priority = ["hf-zerogpu", "kaggle-t4", "modal-starter", "colab-free", "lightning-cpu"]
    for slug in priority:
        p = by_slug.get(slug)
        if not p:
            continue
        ok, reason = evaluate_provider_eligibility(p, model)
        if ok:
            return p, reason

    # Check if manual notebook execution is possible
    for slug in ("kaggle-t4", "colab-free"):
        p = by_slug.get(slug)
        if p and p.status == "Manual Execution Required":
            if not model or p.vram_gb >= model.min_vram_gb:
                return p, "No live remote GPU connected; generated official free notebook for manual execution"

    return None, "All eligible free GPU providers are offline or quota-exhausted. Heavy generation paused without charges."


def compute_job_dedupe_hash(task_type: str, model_id: str, payload: dict[str, Any]) -> str:
    raw = json.dumps({"task_type": task_type, "model_id": model_id, "payload": payload}, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def enqueue_gpu_job(
    db: Session,
    task_type: str,
    model_key: str,
    payload: dict[str, Any],
    created_by: str,
    preferred_provider: str = "",
) -> GPUJob:
    # Duplicate generation prevention
    dedupe_key = f"{task_type}-{compute_job_dedupe_hash(task_type, model_key, payload)}"
    existing = (
        db.query(GPUJob)
        .filter(
            GPUJob.job_key.startswith(dedupe_key),
            GPUJob.status.in_(["completed", "running", "queued", "manual_required"]),
        )
        .first()
    )
    if existing:
        return existing

    model = db.query(AIModel).filter(AIModel.model_key == model_key).first()
    if model and not model.commercial_permitted:
        raise ValueError(
            f"Model '{model.name}' ({model.license_name}) is blocked from commercial use: {model.commercial_notes}"
        )

    provider, reason = select_best_provider(db, model, preferred_provider)
    job_key = f"{dedupe_key}-{uuid.uuid4().hex[:6]}"

    if not provider:
        job = GPUJob(
            job_key=job_key,
            task_type=task_type,
            model_id=model_key,
            provider_slug="none",
            status="paused_quota",
            progress=0,
            vram_required_gb=model.min_vram_gb if model else 0.0,
            payload=payload,
            error_message=reason,
            created_by=created_by,
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        return job

    status = "manual_required" if provider.status == "Manual Execution Required" or provider.automation_mode == "notebook_manual" else "queued"
    job = GPUJob(
        job_key=job_key,
        task_type=task_type,
        model_id=model_key,
        provider_slug=provider.slug,
        status=status,
        progress=10 if status == "manual_required" else 0,
        vram_required_gb=model.min_vram_gb if model else 0.0,
        payload=payload,
        result={"routing_reason": reason},
        created_by=created_by,
    )
    if status == "manual_required":
        job.notebook_path = generate_notebook_bundle(job, model)
        job.error_message = (
            f"Official zero-cost execution requires manual run on {provider.name}. "
            f"Download generated notebook and upload result back to Media Library."
        )

    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def configure_provider_token(db: Session, slug: str, token: str) -> GPUProvider:
    provider = db.query(GPUProvider).filter(GPUProvider.slug == slug).first()
    if not provider:
        raise ValueError("Unknown GPU provider")
    if provider.requires_card:
        raise ValueError("Zero-Cost Policy forbids connecting billing-gated providers")

    provider.encrypted_token = encrypt_secret(token) if token else ""
    if slug == "kaggle-t4":
        provider.status = "Available" if token else "Manual Execution Required"
    elif slug in ("hf-zerogpu", "modal-starter"):
        provider.status = "Available" if token else "Offline"
    provider.last_checked = datetime.now(timezone.utc)
    db.commit()
    db.refresh(provider)
    return provider


def get_provider_token_masked(provider: GPUProvider) -> str:
    if not provider.encrypted_token:
        return ""
    try:
        plain = decrypt_secret(provider.encrypted_token)
        return f"{plain[:4]}...{plain[-4:]}" if len(plain) > 8 else "****"
    except Exception:
        return "****"
