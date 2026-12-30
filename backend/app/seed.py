"""Database initialization and realistic zero-cost seed data."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import (
    AIModel,
    AnalyticsSnapshot,
    AssistantMemory,
    Brand,
    BrandKit,
    BrandMembership,
    Campaign,
    DevelopmentLogEntry,
    GPUProvider,
    InboxMessage,
    InboxThread,
    IntegrationConfig,
    LLMProviderConfig,
    Project,
    SocialAccount,
    UniversalProvider,
    User,
    WorkflowDefinition,
)
from app.services.gpu_manager import detect_local_hardware
from app.services.property_indexer import scan_local_property_folders


def seed_database(db: Session) -> None:
    # 1. Users (RBAC roles)
    if db.query(User).count() == 0:
        default_users = [
            ("Aarav Mehta (Super Admin)", "admin@oliveestate.in", "OliveStudio@2026", "Super Admin"),
            ("Priya Sharma (Content Manager)", "content@oliveestate.in", "OliveContent@2026", "Content Manager"),
            ("Rohan Verma (Video Editor)", "editor@oliveestate.in", "OliveEditor@2026", "Video Editor"),
            ("Kabir Nair (Property Advisor)", "advisor@oliveestate.in", "OliveAdvisor@2026", "Property Advisor"),
            ("Neha Kapoor (Reviewer)", "reviewer@oliveestate.in", "OliveReview@2026", "Reviewer"),
            ("Guest Viewer", "viewer@oliveestate.in", "OliveViewer@2026", "Viewer"),
        ]
        for name, email, pw, role in default_users:
            db.add(User(name=name, email=email, password_hash=hash_password(pw), role=role))
        db.commit()

    # 2. Olive Estate Brand Kit
    if db.query(BrandKit).count() == 0:
        db.add(
            BrandKit(
                name="Olive Estate (Official)",
                tagline="Your Gateway to Gurgaon Real Estate.",
                primary_color="#42562e",
                secondary_color="#d4af37",
                accent_color="#f5f7f0",
                font_heading="Inter",
                font_body="Inter",
                watermark_text="OLIVE ESTATE  •  GURGAON",
                website="https://oliveestate.in",
                contact_phone="+91-0000-000-000 (Configure Verified Number)",
                contact_email="hello@oliveestate.in",
                social_handles={
                    "instagram": "@oliveestate.gurgaon",
                    "youtube": "@OliveEstateGurgaon",
                    "linkedin": "olive-estate-gurgaon",
                },
                is_default=True,
            )
        )
        db.commit()

    # 3. Free GPU Providers (strictly verified zero-cost policy)
    if db.query(GPUProvider).count() == 0:
        hw = detect_local_hardware()
        providers = [
            GPUProvider(
                slug="local-cpu",
                name="Local CPU & Integrated GPU",
                status="Available",
                gpu_model=f"{hw['processor']} + Radeon 2GB (Non-CUDA)",
                vram_gb=2.0,
                requires_card=False,
                quota_label="Unlimited Local Execution (₹0)",
                quota_remaining_pct=100.0,
                session_limit_hours=0.0,
                commercial_allowed=True,
                automation_mode="local",
                storage_limit_gb=hw["disk_free_gb"],
                supported_models=["opencv-ffmpeg-cpu", "sapi5-tts", "depth-anything-v2-small-cpu"],
                notes="Primary local CPU engine. Handles photo enhancement, Ken Burns reels, video editor, posters, subtitles, and workflows offline.",
            ),
            GPUProvider(
                slug="kaggle-t4",
                name="Kaggle Free GPU (NVIDIA T4 x2)",
                status="Manual Execution Required",
                gpu_model="NVIDIA Tesla T4 x2 (16 GB VRAM each)",
                vram_gb=16.0,
                requires_card=False,
                quota_label="~30 hrs/week (Phone-verified Kaggle account)",
                quota_remaining_pct=100.0,
                session_limit_hours=12.0,
                commercial_allowed=True,
                automation_mode="notebook_manual",
                storage_limit_gb=73.0,
                supported_models=["wan2.1-t2v-1.3b", "ltx-video-2b", "flux.1-schnell", "sdxl-1.0", "kokoro-82m", "musetalk-v1.5"],
                notes="No credit card. Supports official kaggle kernels push when kaggle.json token is added; otherwise exports runnable .ipynb.",
            ),
            GPUProvider(
                slug="colab-free",
                name="Google Colab Free Tier",
                status="Manual Execution Required",
                gpu_model="Dynamic NVIDIA T4 (15–16 GB VRAM)",
                vram_gb=15.0,
                requires_card=False,
                quota_label="Dynamic unannounced free quota; interactive only",
                quota_remaining_pct=100.0,
                session_limit_hours=12.0,
                commercial_allowed=True,
                automation_mode="notebook_manual",
                storage_limit_gb=15.0,
                supported_models=["wan2.1-t2v-1.3b", "ltx-video-2b", "flux.1-schnell", "sdxl-1.0", "kokoro-82m"],
                notes="Interactive notebooks only per Google Colab ToS. Olive AI Studio generates clean .ipynb notebooks without violating automation rules.",
            ),
            GPUProvider(
                slug="hf-zerogpu",
                name="Hugging Face ZeroGPU",
                status="Offline",
                gpu_model="Dynamic Shared NVIDIA RTX PRO 6000 Blackwell",
                vram_gb=48.0,
                requires_card=False,
                quota_label="~5 min/day free active GPU compute (Gradio Spaces)",
                quota_remaining_pct=100.0,
                session_limit_hours=0.08,
                commercial_allowed=True,
                automation_mode="api",
                storage_limit_gb=50.0,
                supported_models=["flux.1-schnell", "wan2.1-t2v-1.3b", "qwen-image-edit-v1", "hunyuan-video-fp8"],
                notes="Configure free Hugging Face read token to call verified commercial Gradio Spaces within daily 300s free limit.",
            ),
            GPUProvider(
                slug="modal-starter",
                name="Modal Starter ($30/mo Free)",
                status="Offline",
                gpu_model="Serverless T4 / L4 / A10G / A100",
                vram_gb=24.0,
                requires_card=False,
                quota_label="$30/month free compute credits (No card; hard-stop at $0)",
                quota_remaining_pct=100.0,
                session_limit_hours=24.0,
                commercial_allowed=True,
                automation_mode="api",
                storage_limit_gb=50.0,
                supported_models=["wan2.2-14b-fp8", "hunyuan-video-fp8", "flux.1-schnell", "liveportrait-mediapipe", "musetalk-v1.5"],
                notes="Requires free Modal token (no card). Hard-stops automatically before any chargeable usage.",
            ),
            GPUProvider(
                slug="lightning-cpu",
                name="Lightning AI Studios",
                status="Offline",
                gpu_model="Free 24/7 CPU Studio (4h sleep) + Promo Credits",
                vram_gb=16.0,
                requires_card=False,
                quota_label="1 Free CPU Studio + ~15-30 starter GPU credits",
                quota_remaining_pct=100.0,
                session_limit_hours=4.0,
                commercial_allowed=True,
                automation_mode="api",
                storage_limit_gb=15.0,
                supported_models=["sdxl-1.0", "kokoro-82m", "real-esrgan-x4"],
                notes="Once promotional credits reach 0, GPU tasks stop automatically.",
            ),
            GPUProvider(
                slug="paperspace-free",
                name="Paperspace Gradient Free",
                status="Not Eligible",
                gpu_model="NVIDIA Quadro M4000 (8 GB VRAM)",
                vram_gb=8.0,
                requires_card=False,
                quota_label="6h session cap; PUBLIC notebooks only",
                quota_remaining_pct=0.0,
                session_limit_hours=6.0,
                commercial_allowed=False,
                automation_mode="blocked",
                storage_limit_gb=5.0,
                supported_models=[],
                notes="Marked Not Eligible for private Olive Estate property data because free-tier notebooks are public by default and verification varies.",
            ),
            GPUProvider(
                slug="gcp-vertex-paid",
                name="GCP Vertex AI / Cloud Paid GPUs",
                status="Not Eligible",
                gpu_model="Excluded by Zero-Cost Policy",
                vram_gb=0.0,
                requires_card=True,
                quota_label="Requires billing card; GPUs blocked on free trial",
                quota_remaining_pct=0.0,
                session_limit_hours=0.0,
                commercial_allowed=False,
                automation_mode="blocked",
                storage_limit_gb=0.0,
                supported_models=[],
                notes="Blocked permanently under ₹0 Zero-Cost Policy.",
            ),
        ]
        db.add_all(providers)
        db.commit()

    # 4. Verified Open-Source AI Model Registry
    if db.query(AIModel).count() == 0:
        models = [
            AIModel(
                model_key="opencv-ffmpeg-cpu",
                name="Olive CPU Real Estate Engine (OpenCV + Pillow + FFmpeg)",
                category="Video & Photo Engine",
                version="OpenCV 5.1 / FFmpeg 9.x",
                repo_id="local/olive-cpu-engine",
                license_name="Apache 2.0 / HPND / LGPL",
                commercial_permitted=True,
                commercial_notes="100% locally verified commercial-safe stack.",
                min_vram_gb=0.0,
                cpu_compatible=True,
                quantization="Native CPU",
                runtime_backend="local-cpu",
            ),
            AIModel(
                model_key="wan2.1-t2v-1.3b",
                name="Wan 2.1 (1.3B T2V / I2V)",
                category="Text-to-Video",
                version="Wan2.1-T2V-1.3B",
                repo_id="Wan-AI/Wan2.1-T2V-1.3B-Diffusers",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="Permissive Apache 2.0 commercial weights.",
                min_vram_gb=10.0,
                cpu_compatible=False,
                quantization="FP16 / FP8",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="wan2.2-14b-fp8",
                name="Wan 2.2 (14B FP8 Quantized)",
                category="Image-to-Video",
                version="Wan2.2-14B-FP8",
                repo_id="Wan-AI/Wan2.2-I2V-A14B",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="Apache 2.0; requires 16-24GB VRAM with CPU offload.",
                min_vram_gb=16.0,
                cpu_compatible=False,
                quantization="FP8 + CPU Offload",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="ltx-video-2b",
                name="LTX-Video (Speed Optimized)",
                category="Text-to-Video",
                version="LTX-Video-0.9.5 / 2B",
                repo_id="Lightricks/LTX-Video",
                license_name="Apache 2.0 / Open Weights",
                commercial_permitted=True,
                commercial_notes="Fastest T4-compatible open video generator.",
                min_vram_gb=12.0,
                cpu_compatible=False,
                quantization="FP8",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="hunyuan-video-fp8",
                name="HunyuanVideo (13B FP8)",
                category="Text-to-Video",
                version="HunyuanVideo-FP8",
                repo_id="tencent/HunyuanVideo",
                license_name="Tencent Open-Weights Community License",
                commercial_permitted=True,
                commercial_notes="Requires >=24GB VRAM; excluded from 16GB T4 to prevent OOM.",
                min_vram_gb=24.0,
                cpu_compatible=False,
                quantization="FP8",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="flux.1-schnell",
                name="FLUX.1 [schnell]",
                category="Image Generation",
                version="FLUX.1-schnell (NF4/FP8)",
                repo_id="black-forest-labs/FLUX.1-schnell",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="Commercially free Apache 2.0 (FLUX.1-dev is excluded due to non-commercial license).",
                min_vram_gb=12.0,
                cpu_compatible=False,
                quantization="NF4 / FP8",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="sdxl-1.0",
                name="Stable Diffusion XL 1.0",
                category="Image Generation",
                version="SDXL-Base-1.0",
                repo_id="stabilityai/stable-diffusion-xl-base-1.0",
                license_name="CreativeML Open RAIL++-M",
                commercial_permitted=True,
                commercial_notes="Commercially permitted with standard RAIL use restrictions.",
                min_vram_gb=8.0,
                cpu_compatible=False,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="qwen-image-edit-v1",
                name="Qwen-Image-Edit (20B v1)",
                category="Image Editing",
                version="Qwen-Image-Edit (v1)",
                repo_id="Qwen/Qwen-Image-Edit",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="v1 20B is Apache 2.0. Newer v2.1 non-commercial weights are excluded.",
                min_vram_gb=24.0,
                cpu_compatible=False,
                quantization="FP8",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="depth-anything-v2-small",
                name="Depth Anything V2 Small",
                category="Depth Estimation",
                version="Small (ViT-S)",
                repo_id="depth-anything/Depth-Anything-V2-Small",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="Only Small checkpoint is Apache 2.0; Base/Large/Giant are CC-BY-NC-4.0 and excluded.",
                min_vram_gb=2.0,
                cpu_compatible=True,
                quantization="FP32/FP16",
                runtime_backend="local-cpu",
            ),
            AIModel(
                model_key="real-esrgan-x4",
                name="Real-ESRGAN x4plus",
                category="Image Enhancement",
                version="v0.3.0",
                repo_id="xinntao/Real-ESRGAN",
                license_name="BSD 3-Clause",
                commercial_permitted=True,
                commercial_notes="BSD 3-Clause commercial safe.",
                min_vram_gb=4.0,
                cpu_compatible=True,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="rife-v4",
                name="Practical-RIFE Frame Interpolation",
                category="Frame Interpolation",
                version="v4.25",
                repo_id="hzwer/Practical-RIFE",
                license_name="MIT",
                commercial_permitted=True,
                commercial_notes="Permissive MIT license.",
                min_vram_gb=4.0,
                cpu_compatible=True,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="rembg-birefnet",
                name="Rembg + BiRefNet (Commercial MIT)",
                category="Background Removal",
                version="BiRefNet-general",
                repo_id="ZhengPeng7/BiRefNet",
                license_name="MIT",
                commercial_permitted=True,
                commercial_notes="Configured strictly with MIT BiRefNet weights; non-commercial RMBG-2.0 excluded.",
                min_vram_gb=4.0,
                cpu_compatible=True,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="liveportrait-mediapipe",
                name="LivePortrait (MediaPipe Detector Swap)",
                category="AI Avatars",
                version="v1.0-commercial-safe",
                repo_id="KwaiVGI/LivePortrait",
                license_name="MIT (InsightFace Removed)",
                commercial_permitted=True,
                commercial_notes="Core MIT weights enabled only with MediaPipe detector replacing non-commercial InsightFace.",
                min_vram_gb=8.0,
                cpu_compatible=False,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="musetalk-v1.5",
                name="MuseTalk Lip Sync",
                category="Lip Synchronization",
                version="v1.5",
                repo_id="TMElyralab/MuseTalk",
                license_name="MIT",
                commercial_permitted=True,
                commercial_notes="MIT core; verify Whisper/DWPose sub-component compliance.",
                min_vram_gb=8.0,
                cpu_compatible=False,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="kokoro-82m",
                name="Kokoro-82M TTS",
                category="Voice Generation",
                version="v1.0",
                repo_id="hexgrad/Kokoro-82M",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="Lightweight 82M Apache 2.0 neural TTS.",
                min_vram_gb=2.0,
                cpu_compatible=True,
                quantization="FP32/ONNX",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="chatterbox-tts",
                name="Chatterbox Multilingual TTS",
                category="Voice Generation",
                version="Multilingual v3",
                repo_id="ResembleAI/chatterbox",
                license_name="MIT",
                commercial_permitted=True,
                commercial_notes="MIT open-source TTS.",
                min_vram_gb=6.0,
                cpu_compatible=False,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="ai4bharat-indic-parler",
                name="AI4Bharat IndicParler-TTS (Hindi / Indian)",
                category="Indian Language Voice",
                version="v1.0",
                repo_id="ai4bharat/indic-parler-tts",
                license_name="Apache 2.0",
                commercial_permitted=True,
                commercial_notes="Commercially permitted Hindi, Hinglish, and Indic speech synthesis.",
                min_vram_gb=6.0,
                cpu_compatible=False,
                quantization="FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="whisper-small",
                name="OpenAI Whisper Small (ASR)",
                category="Speech Recognition",
                version="whisper-small",
                repo_id="openai/whisper-small",
                license_name="MIT",
                commercial_permitted=True,
                commercial_notes="Permissive MIT ASR.",
                min_vram_gb=2.0,
                cpu_compatible=True,
                quantization="INT8/FP16",
                runtime_backend="remote-gpu",
            ),
            AIModel(
                model_key="qwen2.5-7b-ollama",
                name="Qwen 2.5 7B / DeepSeek-R1 (Ollama Local)",
                category="Script Generation",
                version="Qwen2.5-7B-Instruct-Q4",
                repo_id="ollama/qwen2.5:7b",
                license_name="Apache 2.0 / MIT",
                commercial_permitted=True,
                commercial_notes="7B Apache 2.0 model (avoiding 3B Research-only checkpoints).",
                min_vram_gb=0.0,
                cpu_compatible=True,
                quantization="Q4_K_M",
                runtime_backend="ollama",
            ),
        ]
        db.add_all(models)
        db.commit()

    # 5. Integrations (Honest status — never simulated as connected without credentials)
    if db.query(IntegrationConfig).count() == 0:
        integrations = [
            IntegrationConfig(
                slug="brokeriq",
                name="BrokerIQ Real Estate Sync",
                category="crm",
                status="Offline",
                free_tier_notes="Connect authorized BrokerIQ API endpoint + read-only token. Owner contact fields remain hidden from social exports.",
                config_json={"sync_mode": "authorized_api_or_csv", "mask_owner_pii": True},
            ),
            IntegrationConfig(
                slug="metricool",
                name="Metricool (Olive Estate Bridge)",
                category="social_bridge",
                status="Manual Bridge",
                free_tier_notes="Metricool Free Plan supports web planner (1 brand, 20 posts/mo); direct Metricool API requires a paid Advanced plan, so Olive AI Studio provides zero-cost Metricool CSV/webhook export alongside free direct APIs.",
                config_json={"free_plan_limit_posts": 20, "api_requires_paid": True},
            ),
            IntegrationConfig(
                slug="instagram",
                name="Instagram Graph API (Meta)",
                category="social",
                status="Offline",
                free_tier_notes="Free official API (100 posts / 24h) for Business/Creator accounts via Meta Developer App.",
            ),
            IntegrationConfig(
                slug="facebook",
                name="Facebook Pages Graph API",
                category="social",
                status="Offline",
                free_tier_notes="Free official Meta Pages API.",
            ),
            IntegrationConfig(
                slug="threads",
                name="Threads API (Meta)",
                category="social",
                status="Offline",
                free_tier_notes="Free official Threads API (250 posts / 24h).",
            ),
            IntegrationConfig(
                slug="youtube",
                name="YouTube Data API v3",
                category="social",
                status="Offline",
                free_tier_notes="Free official API (10,000 quota units/day; ~100 uploads/day).",
            ),
            IntegrationConfig(
                slug="gbp",
                name="Google Business Profile API",
                category="social",
                status="Offline",
                free_tier_notes="Free official local business posts API (requires Google Business approval).",
            ),
            IntegrationConfig(
                slug="linkedin",
                name="LinkedIn Share API",
                category="social",
                status="Offline",
                free_tier_notes="Free self-serve OpenID + Share on LinkedIn product.",
            ),
            IntegrationConfig(
                slug="pinterest",
                name="Pinterest API v5",
                category="social",
                status="Offline",
                free_tier_notes="Free Trial (sandbox, 1000 req/day) & Standard Access after review.",
            ),
            IntegrationConfig(
                slug="x-twitter",
                name="X (Twitter) API",
                category="social",
                status="Not Eligible",
                free_tier_notes="X discontinued free write API in favor of pay-per-use credits (~$0.015/post). Disabled under ₹0 Zero-Cost Policy.",
            ),
            IntegrationConfig(
                slug="ollama",
                name="Ollama Local LLM",
                category="llm",
                status="Offline",
                endpoint_url="http://127.0.0.1:11434",
                free_tier_notes="100% free local LLM runtime (Qwen 2.5 7B / DeepSeek R1).",
            ),
            IntegrationConfig(
                slug="comfyui",
                name="ComfyUI Orchestrator",
                category="orchestration",
                status="Offline",
                endpoint_url="http://127.0.0.1:8188",
                free_tier_notes="GPL-3.0 local or free-GPU ComfyUI workflow JSON runner.",
            ),
            IntegrationConfig(
                slug="nodered",
                name="Node-RED Flow Engine",
                category="orchestration",
                status="Offline",
                endpoint_url="http://127.0.0.1:1880",
                free_tier_notes="Apache 2.0 external Node-RED bridge (plus Olive AI Studio's built-in visual DAG engine).",
            ),
        ]
        db.add_all(integrations)
        db.commit()

    # 6. Default Automation Workflows
    if db.query(WorkflowDefinition).count() == 0:
        db.add_all(
            [
                WorkflowDefinition(
                    name="Gurgaon Property Reel + Poster Pipeline",
                    description="Imports verified property media -> Reality Lock check -> CPU enhancement -> Ken Burns 9:16 Reel -> Olive Estate Poster -> Reviewer Approval Gate.",
                    schedule_cron="0 9 * * *",
                    nodes=[
                        {"id": "n1", "type": "trigger", "label": "Property Selected", "x": 60, "y": 140},
                        {"id": "n2", "type": "image_process", "label": "Conservative Enhance + Reality Lock", "x": 290, "y": 90},
                        {"id": "n3", "type": "voice", "label": "Hindi/English Voice-Over + SRT", "x": 290, "y": 220},
                        {"id": "n4", "type": "render", "label": "Render 9:16 Reel + IG Poster", "x": 550, "y": 140},
                        {"id": "n5", "type": "approval", "label": "Reviewer Approval Gate", "x": 810, "y": 140},
                        {"id": "n6", "type": "publish", "label": "Social Queue / Metricool Bridge", "x": 1060, "y": 140},
                    ],
                    edges=[
                        {"from": "n1", "to": "n2"},
                        {"from": "n1", "to": "n3"},
                        {"from": "n2", "to": "n4"},
                        {"from": "n3", "to": "n4"},
                        {"from": "n4", "to": "n5"},
                        {"from": "n5", "to": "n6"},
                    ],
                ),
                WorkflowDefinition(
                    name="Bulk Sector 45–57 Poster Campaign",
                    description="Batch-generates Olive Estate branded Instagram & WhatsApp posters across selected listings without using GPU quota.",
                    schedule_cron="",
                    nodes=[
                        {"id": "b1", "type": "trigger", "label": "Batch Property Filter", "x": 80, "y": 150},
                        {"id": "b2", "type": "image_process", "label": "Auto Lighting & Sharpness", "x": 340, "y": 150},
                        {"id": "b3", "type": "render", "label": "Olive Poster Generator", "x": 600, "y": 150},
                        {"id": "b4", "type": "approval", "label": "Content Manager Review", "x": 860, "y": 150},
                    ],
                    edges=[
                        {"from": "b1", "to": "b2"},
                        {"from": "b2", "to": "b3"},
                        {"from": "b3", "to": "b4"},
                    ],
                ),
            ]
        )
        db.commit()

    # 7. Index real Gurgaon Olive Estate property folders
    scan_local_property_folders(db)

    # 8. Starter Project
    if db.query(Project).count() == 0:
        db.add(
            Project(
                name="Olive Estate — Sector 57 & 51 Launch Reels",
                module="property-studio",
                description="Primary campaign workspace using verified Gurgaon property photographs and CPU Ken Burns rendering.",
                status="draft",
                brand_kit_id=1,
            )
        )
        db.commit()

    # 9. Development Log baseline entries
    if db.query(DevelopmentLogEntry).count() == 0:
        db.add(
            DevelopmentLogEntry(
                category="compliance",
                title="Zero-Cost Policy & Commercial License Audit Baseline",
                status="verified",
                details={
                    "spending_limit_inr": 0,
                    "billing_ui_present": False,
                    "local_hardware": detect_local_hardware(),
                },
            )
        )
        db.commit()

    # 10. Free AI Assistant LLM Providers (strictly ₹0 verified)
    if db.query(LLMProviderConfig).count() == 0:
        db.add_all(
            [
                LLMProviderConfig(
                    slug="olive-local",
                    name="Olive Local Multilingual Orchestrator",
                    status="Available",
                    requires_card=False,
                    default_model="olive-hinglish-planner-v1",
                    models_supported=["olive-hinglish-planner-v1"],
                    quota_remaining_pct=100.0,
                    notes="Built-in zero-cost offline Hindi/English/Hinglish command planner & 11-agent coordinator. Always available.",
                ),
                LLMProviderConfig(
                    slug="gemini-free",
                    name="Google Gemini API (Free Tier)",
                    status="Offline",
                    requires_card=False,
                    default_model="gemini-2.5-flash",
                    models_supported=["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemma-3-27b-it"],
                    endpoint_url="https://generativelanguage.googleapis.com/v1beta",
                    notes="Free via Google AI Studio without credit card. Supports multimodal image understanding & multilingual planning within free RPM/RPD limits.",
                ),
                LLMProviderConfig(
                    slug="groq-free",
                    name="Groq Free LPU Tier (Llama / Qwen / DeepSeek)",
                    status="Offline",
                    requires_card=False,
                    default_model="llama-3.3-70b-versatile",
                    models_supported=["llama-3.3-70b-versatile", "qwen-qwq-32b", "deepseek-r1-distill-llama-70b", "mixtral-8x7b-32768"],
                    endpoint_url="https://api.groq.com/openai/v1/chat/completions",
                    notes="Free developer tier without credit card. Runs Llama, Qwen, DeepSeek & Mixtral at ultra-low latency within RPM/TPM caps.",
                ),
                LLMProviderConfig(
                    slug="ollama-local",
                    name="Ollama Local Models (Qwen / DeepSeek / Llama / Mistral)",
                    status="Offline",
                    requires_card=False,
                    default_model="qwen2.5:7b",
                    models_supported=["qwen2.5:7b", "deepseek-r1:7b", "llama3.1:8b", "mistral:7b", "gemma3:4b"],
                    endpoint_url="http://127.0.0.1:11434",
                    notes="100% private local inference when Ollama desktop is running.",
                ),
                LLMProviderConfig(
                    slug="mistral-paid",
                    name="Mistral Studio Direct API",
                    status="Not Eligible",
                    requires_card=True,
                    default_model="mistral-small-latest",
                    models_supported=[],
                    quota_remaining_pct=0.0,
                    notes="Direct API returns 402 without prepaid balance. Disabled under ₹0 policy — use Mistral via Groq Free or Ollama Local instead.",
                ),
                LLMProviderConfig(
                    slug="hf-serverless-paid",
                    name="Hugging Face Inference Providers API",
                    status="Not Eligible",
                    requires_card=True,
                    default_model="Qwen/Qwen2.5-72B-Instruct",
                    models_supported=[],
                    quota_remaining_pct=0.0,
                    notes="Legacy free serverless API phased out (requires credits/PRO). Use HF ZeroGPU Spaces or Groq/Gemini Free instead.",
                ),
            ]
        )
        db.commit()

    # 11. Persistent AI Assistant Memory Baseline
    if db.query(AssistantMemory).count() == 0:
        db.add_all(
            [
                AssistantMemory(
                    scope="company",
                    memory_key="olive_estate_brand_identity",
                    memory_value="Olive Estate Gurgaon | Tagline: 'Your Gateway to Gurgaon Real Estate.' | Colors: Olive #42562e & Gold #d4af37 | Never invent amenities.",
                ),
                AssistantMemory(
                    scope="style",
                    memory_key="default_reel_style",
                    memory_value="9:16 vertical Ken Burns smooth dolly/pan, 2.5s per verified photo, Hindi/Hinglish voice-over, subtle warm lower-third specs.",
                ),
                AssistantMemory(
                    scope="user",
                    memory_key="preferred_voice_style",
                    memory_value="Indian English / Hinglish (en-IN-NeerjaNeural) or Hindi (hi-IN-SwaraNeural) with automatic .srt subtitles.",
                ),
                AssistantMemory(
                    scope="workflow",
                    memory_key="mandatory_approval_policy",
                    memory_value="All generated reels, posters, and social posts must pass Property Reality Lock and pause at Reviewer Approval Gate before external publishing.",
                ),
            ]
        )
        db.commit()

    # 12. Universal Multi-AI Provider Catalog (Zero-Cost Verified)
    if db.query(UniversalProvider).count() == 0:
        default_perms = {"allow_text": True, "allow_vision": True, "allow_automation": True, "allow_property_data": False}
        rows = [
            # --- Genuinely Free Eligible (No Card) ---
            UniversalProvider(
                slug="olive-local", name="Olive Local CPU & Media Engine", vendor="Olive Local",
                adapter_type="local", protocol="Local CPU / FFmpeg",
                capabilities=["text", "image", "video", "audio", "automation"],
                status="Available", requires_card=False, commercial_permitted=True,
                free_quota_summary="Unlimited local execution (₹0)", default_model="olive-cpu-v1",
                discovered_models=["olive-cpu-v1", "opencv-clahe-reality-lock", "ffmpeg-video-editor", "sapi5-tts"],
                permissions={"allow_text": True, "allow_vision": True, "allow_automation": True, "allow_property_data": True},
                priority_score=90, notes="Always operational locally with zero external cost or dependencies.",
            ),
            UniversalProvider(
                slug="google-gemini", name="Google Gemini (AI Studio Free Tier)", vendor="Google Gemini",
                adapter_type="gemini", protocol="Gemini REST",
                capabilities=["text", "reasoning", "research", "image", "video", "audio"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="Free tier (no card); ~1,500 RPD on Flash", base_url="https://generativelanguage.googleapis.com/v1beta",
                default_model="gemini-2.5-flash",
                discovered_models=["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemma-3-27b-it"],
                permissions=default_perms, priority_score=95, notes="Multimodal text, image & video reasoning via free Google AI Studio key.",
            ),
            UniversalProvider(
                slug="groq", name="Groq Free LPU (Llama / Qwen / DeepSeek / Mistral)", vendor="Groq",
                adapter_type="openai_compat", protocol="OpenAI-Compat REST",
                capabilities=["text", "reasoning", "automation"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="Free RPM/TPM caps (no card)", base_url="https://api.groq.com/openai/v1",
                default_model="llama-3.3-70b-versatile",
                discovered_models=["llama-3.3-70b-versatile", "qwen-qwq-32b", "deepseek-r1-distill-llama-70b", "mixtral-8x7b-32768"],
                permissions=default_perms, priority_score=92, notes="Ultra-fast LPU inference hosting Meta Llama, Alibaba Qwen, DeepSeek & Mistral free.",
            ),
            UniversalProvider(
                slug="openrouter-free", name="OpenRouter (:free Multi-Model Router)", vendor="OpenRouter",
                adapter_type="openai_compat", protocol="OpenAI-Compat REST",
                capabilities=["text", "reasoning", "research", "automation"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="~20 RPM, 200-1000 RPD on :free models (no card)", base_url="https://openrouter.ai/api/v1",
                default_model="openrouter/free",
                discovered_models=["openrouter/free", "meta-llama/llama-3.3-70b-instruct:free", "deepseek/deepseek-r1:free", "qwen/qwen-2.5-72b-instruct:free", "mistralai/mistral-small-3.1-24b-instruct:free"],
                permissions=default_perms, priority_score=88, notes="Provider-independent free router covering Llama, DeepSeek, Qwen, Mistral & Gemma :free endpoints.",
            ),
            UniversalProvider(
                slug="cloudflare-workers-ai", name="Cloudflare Workers AI", vendor="Cloudflare",
                adapter_type="cloudflare", protocol="Cloudflare REST",
                capabilities=["text", "image", "research"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="10,000 Neurons/day free (resets daily, no card)", base_url="https://api.cloudflare.com/client/v4",
                default_model="@cf/meta/llama-3.1-8b-instruct",
                discovered_models=["@cf/meta/llama-3.1-8b-instruct", "@cf/qwen/qwen1.5-14b-chat-awq", "@cf/stabilityai/stable-diffusion-xl-base-1.0"],
                permissions=default_perms, priority_score=82, notes="Requires free Cloudflare Account ID + API token.",
            ),
            UniversalProvider(
                slug="nvidia-nim", name="NVIDIA NIM Developer Free", vendor="NVIDIA",
                adapter_type="openai_compat", protocol="OpenAI-Compat REST",
                capabilities=["text", "reasoning", "image"],
                status="Offline", requires_card=False, commercial_permitted=False,
                free_quota_summary="Free prototyping rate limits (non-commercial)", base_url="https://integrate.api.nvidia.com/v1",
                default_model="meta/llama-3.1-70b-instruct",
                discovered_models=["meta/llama-3.1-70b-instruct", "mistralai/mixtral-8x22b-instruct-v0.1", "nvidia/llama-3.1-nemotron-70b-instruct"],
                permissions=default_perms, priority_score=74, notes="No card required for developer prototyping; non-commercial unless enterprise license.",
            ),
            UniversalProvider(
                slug="cohere-trial", name="Cohere Trial API", vendor="Cohere",
                adapter_type="cohere", protocol="Cohere v2 REST",
                capabilities=["text", "research"],
                status="Offline", requires_card=False, commercial_permitted=False,
                free_quota_summary="~1,000 calls/month Trial (non-commercial)", base_url="https://api.cohere.com/v2",
                default_model="command-r-08-2024",
                discovered_models=["command-r-08-2024", "command-a-03-2025"],
                permissions=default_perms, priority_score=70, notes="Free trial key without card for prototyping only.",
            ),
            UniversalProvider(
                slug="sambanova-free", name="SambaNova Cloud Free", vendor="SambaNova",
                adapter_type="openai_compat", protocol="OpenAI-Compat REST",
                capabilities=["text", "reasoning"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="Free sandbox RPD/RPM limits (no card)", base_url="https://api.sambanova.ai/v1",
                default_model="Meta-Llama-3.3-70B-Instruct",
                discovered_models=["Meta-Llama-3.3-70B-Instruct", "DeepSeek-R1-Distill-Llama-70B", "Qwen2.5-72B-Instruct"],
                permissions=default_perms, priority_score=78, notes="Fast free sandbox for Llama, DeepSeek & Qwen.",
            ),
            UniversalProvider(
                slug="sarvam-ai", name="Sarvam AI (Indian Languages)", vendor="Sarvam AI",
                adapter_type="openai_compat", protocol="REST API",
                capabilities=["text", "audio"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="Starter free credits (no upfront card; stops at ₹0)", base_url="https://api.sarvam.ai/v1",
                default_model="sarvam-m",
                discovered_models=["sarvam-m", "bulbul:v2", "saarika:v2"],
                permissions=default_perms, priority_score=84, notes="Specialized Hindi/Hinglish/Indic AI; pauses automatically if starter credits reach 0.",
            ),
            UniversalProvider(
                slug="ollama", name="Ollama Local Models", vendor="Ollama",
                adapter_type="ollama", protocol="Ollama REST",
                capabilities=["text", "reasoning", "automation"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="Unlimited local CPU/GPU (₹0)", base_url="http://127.0.0.1:11434",
                default_model="qwen2.5:7b",
                discovered_models=["qwen2.5:7b", "deepseek-r1:7b", "llama3.1:8b", "mistral:7b", "gemma3:4b"],
                permissions={"allow_text": True, "allow_vision": True, "allow_automation": True, "allow_property_data": True},
                priority_score=89, notes="Runs Qwen, DeepSeek, Llama & Mistral 100% locally and privately.",
            ),
            UniversalProvider(
                slug="huggingface-zerogpu", name="Hugging Face ZeroGPU Spaces", vendor="Hugging Face",
                adapter_type="local", protocol="Gradio Space SDK",
                capabilities=["image", "video", "audio"],
                status="Offline", requires_card=False, commercial_permitted=True,
                free_quota_summary="~5 min/day free ZeroGPU Spaces (Serverless API is paid)", base_url="https://huggingface.co",
                default_model="black-forest-labs/FLUX.1-schnell",
                discovered_models=["black-forest-labs/FLUX.1-schnell", "Wan-AI/Wan2.1-T2V-1.3B"],
                permissions=default_perms, priority_score=72, notes="Uses ZeroGPU interactive Spaces; HF Inference Providers serverless API requires credits.",
            ),
            # --- Inactive Under Strict ₹0 Policy (Card / Prepaid Credits Required) ---
            ("openai", "OpenAI API (GPT-4o / o3)", "OpenAI", ["text", "reasoning", "image", "audio"], "Requires prepaid API credits / billing."),
            ("anthropic", "Anthropic Claude API", "Anthropic", ["text", "reasoning"], "Requires prepaid API credits / billing."),
            ("xai-grok", "xAI Grok API", "xAI", ["text", "reasoning", "image"], "Requires prepaid API credits / billing."),
            ("microsoft-azure-ai", "Microsoft Azure OpenAI", "Microsoft", ["text", "image", "audio"], "Requires Azure billing subscription."),
            ("perplexity", "Perplexity Sonar API", "Perplexity", ["research", "text"], "Requires paid API credits / Pro billing."),
            ("deepseek-direct", "DeepSeek First-Party API", "DeepSeek", ["text", "reasoning"], "Direct API requires top-up; use DeepSeek free via Groq/OpenRouter/Ollama."),
            ("mistral-direct", "Mistral Studio Direct API", "Mistral", ["text", "reasoning"], "Direct API returns 402 without prepaid balance; use Mistral via Groq/OpenRouter/Ollama."),
            ("meta-llama-hosted", "Meta Llama (via Together / Fireworks Paid)", "Meta Llama", ["text", "reasoning"], "Use Meta Llama free via Groq, OpenRouter :free, Cloudflare, or Ollama."),
            ("alibaba-qwen-dashscope", "Alibaba Qwen DashScope API", "Alibaba Qwen", ["text", "image", "video"], "Use Qwen free via Groq, OpenRouter :free, or Ollama."),
            ("together-ai", "Together AI API", "Together AI", ["text", "image"], "Requires billing/card after trial; open weights available via free adapters."),
            ("fireworks-ai", "Fireworks AI API", "Fireworks AI", ["text", "image"], "Requires payment/balance for sustained serverless endpoints."),
            ("stability-ai", "Stability AI Hosted API", "Stability AI", ["image", "video"], "Hosted API requires credits; SDXL 1.0 weights run free via Kaggle/Colab."),
            ("black-forest-labs", "Black Forest Labs Hosted API", "Black Forest Labs", ["image"], "Hosted API requires credits; FLUX.1-schnell Apache 2.0 runs free via Kaggle/Colab/ZeroGPU."),
            ("kling-ai", "Kling AI API", "Kling", ["video"], "Official API requires paid credits."),
            ("runway-ml", "Runway Gen-3/Gen-4 API", "Runway", ["video"], "Official API requires paid credits."),
            ("minimax", "MiniMax Hailuo API", "MiniMax", ["video", "audio"], "Official API requires paid credits."),
            ("bytedance", "ByteDance Seedance / OmniHuman API", "ByteDance", ["video", "audio"], "Official API requires paid credits."),
            ("elevenlabs", "ElevenLabs Voice API", "ElevenLabs", ["audio"], "Commercial API requires paid tier; Olive uses Kokoro-82M / Chatterbox / AI4Bharat / SAPI5 free."),
        ]
        normalized_rows = []
        for r in rows:
            if isinstance(r, UniversalProvider):
                normalized_rows.append(r)
            else:
                slug, name, vendor, caps, note = r
                normalized_rows.append(
                    UniversalProvider(
                        slug=slug, name=name, vendor=vendor, adapter_type="paid_blocked",
                        protocol="Blocked (Paid API)", capabilities=caps,
                        status="Inactive (Zero-Cost Policy)", requires_card=True, commercial_permitted=False,
                        free_quota_summary="Disabled — requires paid credits / card",
                        permissions={"allow_text": False, "allow_vision": False, "allow_automation": False, "allow_property_data": False},
                        priority_score=0, notes=note,
                    )
                )
        db.add_all(normalized_rows)
        db.commit()

    # 13. Social Hub Multi-Brand Workspaces (Olive Estate + GoOlivo + unlimited future brands)
    if db.query(Brand).count() == 0:
        olive_brand = Brand(
            slug="olive-estate",
            name="Olive Estate",
            tagline="Your Gateway to Gurgaon Real Estate.",
            primary_color="#42562e",
            secondary_color="#d4af37",
            accent_color="#f5f7f0",
            website="https://oliveestate.in",
            timezone="Asia/Kolkata",
            cta_text="Book a verified Gurgaon site visit",
            brand_voice="Trustworthy, architectural, verified Gurgaon real-estate advisory. Never invent property specs or pricing.",
            watermark_text="OLIVE ESTATE • GURGAON",
            require_approval=True,
        )
        goolivo_brand = Brand(
            slug="goolivo",
            name="GoOlivo",
            tagline="Fresh Olives, Oils & Everyday Pantry.",
            primary_color="#2f5d3a",
            secondary_color="#e0a938",
            accent_color="#fafaf5",
            website="https://goolivo.com",
            timezone="Asia/Kolkata",
            cta_text="Explore GoOlivo cold-pressed harvest",
            brand_voice="Warm, culinary, craft-focused brand storytelling. Never invent unverified health claims or pricing.",
            watermark_text="GOOLIVO",
            require_approval=True,
        )
        db.add_all([olive_brand, goolivo_brand])
        db.commit()
        db.refresh(olive_brand)
        db.refresh(goolivo_brand)

        # Assign memberships cleanly per brand
        role_map = {
            "Super Admin": "Owner",
            "Admin": "Admin",
            "Content Manager": "Editor",
            "Video Editor": "Creator",
            "Property Advisor": "Creator",
            "Reviewer": "Approver",
            "Viewer": "Viewer",
        }
        users = db.query(User).all()
        for u in users:
            hub_role = role_map.get(u.role, "Viewer")
            db.add(BrandMembership(brand_id=olive_brand.id, user_id=u.id, role=hub_role))
            db.add(BrandMembership(brand_id=goolivo_brand.id, user_id=u.id, role=hub_role))

        # Seed separate campaigns per brand
        db.add_all([
            Campaign(
                brand_id=olive_brand.id,
                name="Gurgaon Verified Floor Tours",
                product="Independent Floors",
                occasion="Monthly Showcase",
                location="Gurgaon",
                utm_source="social_hub",
                utm_medium="organic_reel",
                utm_campaign="olive_gurgaon_tours",
            ),
            Campaign(
                brand_id=goolivo_brand.id,
                name="Cold-Pressed Harvest Launch",
                product="Extra Virgin Olive Oil",
                occasion="Harvest Season",
                location="India",
                utm_source="social_hub",
                utm_medium="organic_reel",
                utm_campaign="goolivo_harvest",
            ),
        ])

        # Seed isolated demo inbox threads (strictly scoped by brand_id)
        t_olive = InboxThread(
            brand_id=olive_brand.id,
            platform="Instagram",
            account_handle="@oliveestate.demo",
            thread_type="comment",
            author_name="Demo Prospect (Olive Estate)",
            preview_text="Is Sector 57 3 BHK available for visit this weekend?",
            status="unread",
            is_demo=True,
        )
        t_goolivo = InboxThread(
            brand_id=goolivo_brand.id,
            platform="Instagram",
            account_handle="@goolivo.demo",
            thread_type="comment",
            author_name="Demo Customer (GoOlivo)",
            preview_text="Do you have 500ml glass bottle packs?",
            status="unread",
            is_demo=True,
        )
        db.add_all([t_olive, t_goolivo])
        db.flush()
        db.add_all([
            InboxMessage(
                brand_id=olive_brand.id,
                thread_id=t_olive.id,
                sender="Demo Prospect (Olive Estate)",
                direction="inbound",
                body="Is Sector 57 3 BHK available for visit this weekend?",
            ),
            InboxMessage(
                brand_id=goolivo_brand.id,
                thread_id=t_goolivo.id,
                sender="Demo Customer (GoOlivo)",
                direction="inbound",
                body="Do you have 500ml glass bottle packs?",
            ),
        ])

        # Seed explicit Unavailable/Demo Analytics baselines per brand (never merged)
        db.add_all([
            AnalyticsSnapshot(
                brand_id=olive_brand.id,
                platform="Instagram",
                metric_quality="Unavailable",
                reach=0,
                impressions=0,
                views=0,
                likes=0,
                comments=0,
                shares=0,
                saves=0,
                clicks=0,
                follower_delta=0,
            ),
            AnalyticsSnapshot(
                brand_id=goolivo_brand.id,
                platform="Instagram",
                metric_quality="Unavailable",
                reach=0,
                impressions=0,
                views=0,
                likes=0,
                comments=0,
                shares=0,
                saves=0,
                clicks=0,
                follower_delta=0,
            ),
        ])
        db.commit()
