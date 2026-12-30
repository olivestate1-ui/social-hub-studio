# Olive AI Studio — Development Log

## Environment & Hardware Baseline (Verified 2026-12-14)
- **Host OS**: Windows (`c:\Users\Lenevo Admin\Desktop`)
- **CPU**: AMD Ryzen 3 3250U with Radeon Graphics (2 cores / 4 logical processors)
- **RAM**: 5.88 GB usable (`6,312,697,856` bytes)
- **Integrated GPU**: AMD Radeon(TM) Graphics (2 GB VRAM, non-CUDA)
- **Runtimes**: Node.js `v20.11.0`, npm `10.2.4`, Python `3.15.2`
- **Real Estate Media Dataset Indexed (Read-Only)**:
  - `42` Gurgaon properties, `506` real property `.jpeg`/`.mp4` assets indexed from `C:\Users\Lenevo Admin\Desktop\Property Details Olive Esatate` and `C:\Users\Lenevo Admin\Desktop\Property Image`.

## Phase Progress
- [x] Phase 1: Free GPU provider verification, AI model license audit, local hardware & media dataset inspection.
- [x] Phase 2: Core Platform (JWT Auth, 7-role RBAC, Dashboard, Projects, Media Library, Olive Estate Brand Kit, Zero-Cost GPU Manager, Model License Ledger).
- [x] Phase 3: Creative Studio (AI Film Studio, FFmpeg CPU Video Editor, Image Studio, Graphic Designer Canvas, Voice Studio + SRT, Avatar Studio).
- [x] Phase 4: Real Estate AI Engine (Property Studio, Property Reality Lock, CPU conservative enhancement, Ken Burns Reels, Branded Posters, Voice-Over).
- [x] Phase 5: Automation & Social Media (Visual DAG Workflow Builder, Approval Gates, BrokerIQ interface, Metricool CSV Bridge, Official Free Social APIs).
- [x] Phase 6: 10-Property Real Gurgaon Media Benchmark, Next.js TypeScript/Production Build, Security & Zero-Cost Compliance Verification.
- [x] Phase 7: Central AI Assistant & 11 Specialized Agents (Conversational + Command Execution, Voice Input, Persistent Memory, 9-Point QC Audit, Safety/RBAC Guardrails).
- [x] Phase 8: Universal Multi-AI Gateway (`30` seeded adapters — `12` Free/Local Eligible, `18` Paid/Card-Gated Blocked, Custom OpenAI-Compat/MCP Plug-and-Play Registry, Multi-Model Collaboration).
- [x] Phase 9: Global Language & Hinglish Localization System (**Hinglish Default** ~50:50 Devanagari+English, **हिंदी**, **English**, global `Hinglish | हिंदी | English` switcher, permanent `User.preferred_language` DB persistence).

## Verified Benchmark Results (10 Real Gurgaon Property Photos + Real MP4 Clip)
Executed via `backend/tests/run_benchmarks_and_verify.py` on local AMD Ryzen 3 3250U CPU (0 GPU credits consumed, ₹0 cost):
- **Photos Benchmarked**: `10` distinct Gurgaon property photographs
- **Reality Lock Pass Rate (Conservative Enhancement)**: `10/10` (`avg_ssim = 0.9836`, `avg_reality_lock_score = 0.9044`)
- **Negative Distortion Rejection**: Verified (`score = 0.0096`, `passed = False`)
- **Average Photo Enhancement Latency**: `764.4 ms`
- **Olive Estate Poster Generation (1080×1350 PNG)**: `403.0 ms`
- **9:16 Ken Burns Property Reel Render (MP4 + Offline Voice-Over)**: `5,375.7 ms` (`598,965` bytes)
- **FFmpeg Video Editor Trim + Color Grade Export (720p MP4)**: `3,507.3 ms`
- **Zero-Cost & RBAC Compliance Tests**: Passed (unauthenticated `401`, Viewer write `403`, X/GCP billing-gated routes `400`, unapproved publish `403`, honest GPU `manual_required` `.ipynb` export `200`).

## Known Technical Constraints & Mitigations
1. **Python 3.15.2 Wheel Availability**: `onnxruntime` does not yet publish cp315 binary wheels on PyPI. Local CPU pipelines use `opencv-python-headless`, `pillow`, `numpy`, `imageio-ffmpeg` (native cp315 wheels), while PyTorch/ONNX GPU models (`FLUX.1-schnell`, `Wan2.1`, `Depth Anything V2 Small`, `LivePortrait`, `Kokoro-82M`) route through official free GPU notebook/remote adapters (`Kaggle`, `Colab`, `Modal`, `HF ZeroGPU`).
2. **Metricool API Restriction**: Metricool's free tier covers the web dashboard (1 brand, 20 posts/month) while direct API access requires a paid plan. Olive AI Studio implements direct free official APIs plus Metricool-compatible CSV export without requiring any paid Metricool upgrade.
3. **X (Twitter) API Restriction**: X removed its free write tier in favor of pay-per-use credits. X adapter is marked `Not Eligible (Zero-Cost Policy)` and blocked from creating paid requests.
