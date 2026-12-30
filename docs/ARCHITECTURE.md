# Olive AI Studio — System Architecture & Zero-Cost Specification

## 1. Overview
Olive AI Studio is a modular, free-first AI creative, video editing, graphic design, voice/avatar, workflow automation, and real estate marketing platform built for **Olive Estate** (*"Your Gateway to Gurgaon Real Estate"*) and extensible to general-purpose content creation.

## 2. Core Design Mandates
1. **Zero-Cost Policy (₹0 Spend Limit)**:
   - Zero payment UI, zero billing/subscription/wallet/upgrade screens.
   - Zero paid API calls or card-gated cloud trials.
   - Heavy GPU jobs pause automatically when free quotas are exhausted; all CPU editing, Real Estate enhancement, Ken Burns reels, poster design, audio mixing, subtitles, and workflow orchestration remain 100% operational offline/locally.
2. **Property Reality Lock**:
   - Real property photographs and videos are analyzed for room structure, geometry, brightness/white balance, aspect ratio, and edge fidelity.
   - Virtual staging is strictly isolated as a clearly labeled AI visualization mode and never alters verified actual property reels.
   - Post-generation structural verification computes SSIM/ORB structural similarity and rejects outputs that distort architecture or invent unverified amenities.
3. **Honest Integration Reporting**:
   - Every GPU provider, social channel, BrokerIQ endpoint, and Metricool bridge reports live verified state (`Available`, `Busy`, `Offline`, `Quota Exhausted`, `Manual Execution Required`, `Not Eligible`). Unconfigured integrations never fake success.

## 3. Technical Stack
- **Frontend (`frontend/`)**: Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, Lucide Icons.
  - Supports Dark & Light themes, collapsible navigation across all 19 studio modules, resizable panels, drag-and-drop media/timeline/canvas/workflow nodes, and keyboard shortcuts.
- **Backend (`backend/`)**: Python FastAPI + SQLite (SQLAlchemy async/sync) + Fernet-encrypted credential vault + JWT RBAC authentication.
- **Media & CPU Engine**: OpenCV (`opencv-python-headless`), Pillow, NumPy, FFmpeg (`imageio-ffmpeg` bundled binary + optional system `Gyan.FFmpeg`).
- **Voice & Audio**:
  - Offline local Windows SAPI5 (`pyttsx3`) — always available offline, zero external cost.
  - Free Neural TTS (`edge-tts`) — Hindi (`hi-IN-SwaraNeural`, `hi-IN-MadhurNeural`), Indian English (`en-IN-NeerjaNeural`, `en-IN-PrabhatNeural`), clearly marked with commercial advisory.
  - Open-weight commercial adapters (`Kokoro-82M` Apache 2.0, `Chatterbox` MIT, `AI4Bharat IndicParler-TTS` Apache 2.0) dispatchable to free GPU workers/notebooks.
- **Real Estate Property Indexer**:
  - Read-only scanner for local Olive Estate Gurgaon property folders (`Property Details Olive Esatate`, `Property Image`), automatically extracting Sector, BHK, Price/Rent, Society, verified photos, and source videos without altering original files.
- **Database Schema (`olive_studio.db`)**:
  - `users`, `sessions`, `audit_logs`, `brand_kits`, `projects`, `properties`, `media_assets`, `gpu_providers`, `gpu_jobs`, `ai_models`, `workflows`, `workflow_runs`, `social_posts`, `integrations`, `development_logs`.
