# Open-Source AI Models & Libraries — License & Hardware Verification

All models and libraries evaluated against official repositories/model cards. Only commercially safe stacks are enabled by default; restricted or dependency-encumbered pipelines are explicitly flagged.

| Category | Model / Library | Verified Version / Variant | License | Commercial Use | Min VRAM / Hardware | CPU Compatible? | Status in Olive AI Studio |
|---|---|---|---|---|---|---|---|
| **Text-to-Video / I2V** | Wan2.1 / Wan2.2 | Wan2.1-T2V-1.3B / Wan2.2-14B-FP8 | **Apache 2.0** | Permitted | 8–12 GB (1.3B) / 16–24 GB (FP8 14B) | No (GPU notebook/remote) | Enabled via Kaggle/Colab T4 (1.3B) & Modal/ZeroGPU |
| **Text-to-Video / I2V** | LTX-Video | LTX-Video 2B / FP8 | **Apache 2.0 / Open Weights** | Permitted | 12–16 GB (FP8) | No (GPU) | Enabled for Kaggle/Colab T4 (16 GB) |
| **Text-to-Video** | HunyuanVideo | 13B FP8 | Tencent Open-Weights Community License | Permitted (subject to terms) | 24 GB+ (FP8) | No (GPU) | Listed for 24GB+ ZeroGPU/Modal only; blocked on 16GB T4 |
| **Image Generation** | FLUX.1 [schnell] | FLUX.1-schnell (FP8/NF4) | **Apache 2.0** | Permitted (Note: FLUX.1-dev is Non-Commercial!) | 12–16 GB (NF4/FP8) | Slow / Remote GPU | Enabled (schnell only; `dev` excluded) |
| **Image Generation** | SDXL 1.0 | stabilityai/stable-diffusion-xl-base-1.0 | **CreativeML Open RAIL++-M** | Permitted | 8–12 GB (FP16) | Slow / Remote GPU | Enabled for T4 / 8GB+ GPUs |
| **Image Editing** | Qwen-Image-Edit | Original 20B Qwen-Image-Edit | **Apache 2.0** (Note: 2.1 is Non-Commercial!) | Permitted (v1 20B only) | 24 GB+ (quantized) | No | Enabled strictly for Apache 2.0 v1; v2.1 excluded |
| **Depth Estimation** | Depth Anything V2 Small | depth-anything/Depth-Anything-V2-Small | **Apache 2.0** (Base/Large/Giant are CC-BY-NC-4.0!) | Permitted (Small only) | 2 GB VRAM / CPU | Yes (CPU/GPU) | **Small Only** enabled; Base/Large/Giant excluded |
| **Image Enhancement** | Real-ESRGAN | RealESRGAN_x4plus / x2plus | **BSD 3-Clause** | Permitted | 2–4 GB / CPU | Yes (slow CPU, fast T4) | Enabled + OpenCV CLAHE/Unsharp CPU fast path |
| **Frame Interpolation** | RIFE | Practical-RIFE v4.x | **MIT** | Permitted | 4 GB / CPU | Yes | Enabled |
| **Image / Video Core** | OpenCV + Pillow + FFmpeg | OpenCV 4.x/5.x, Pillow, FFmpeg | **Apache 2.0 / HPND / LGPL-GPL** | Permitted | CPU | **Yes (Fast Local)** | **Primary Local Engine** |
| **Background Removal** | Rembg + BiRefNet | rembg (MIT) + BiRefNet (MIT) | **MIT** (Avoid default Bria RMBG-2.0 NC weights) | Permitted with MIT weights | 4 GB / CPU | Yes | Enabled with MIT weight enforcement (no `onnxruntime` cp315 wheel locally yet; OpenCV GrabCut local fallback + GPU notebook) |
| **AI Avatars** | LivePortrait | Core MIT weights (Replace InsightFace with MediaPipe!) | **MIT** (InsightFace is Non-Commercial!) | Conditional — InsightFace must be stripped | 8–12 GB | Remote GPU | Marked **Requires MediaPipe Detector Swap** before commercial use |
| **Lip Sync** | MuseTalk | MuseTalk v1.5 | **MIT** (verify Whisper/VAE/DWPose sub-licenses) | Permitted | 8–12 GB | Remote GPU | Enabled for Remote GPU with sub-license audit note |
| **Voice (TTS)** | Kokoro-82M | Kokoro v1.0 | **Apache 2.0** | Permitted | <2 GB / CPU | Yes (GPU/Python <=3.12) | Enabled via remote/notebook & local adapter |
| **Voice (TTS)** | Chatterbox TTS | Resemble Chatterbox Multilingual | **MIT** | Permitted | 4–8 GB | Remote GPU | Enabled for remote GPU |
| **Indian Languages** | AI4Bharat IndicParler-TTS | IndicParler-TTS | **Apache 2.0 / MIT** | Permitted | 4–8 GB | Remote GPU | Enabled for Hindi / Hinglish / Indian voices |
| **Voice (Local CPU)** | Windows SAPI5 (`pyttsx3`) + `edge-tts` | Local OS Voices / Free Edge Neural | OS Built-in / Consumer Preview (Edge) | Local SAPI5 OK; Edge TTS marked Preview-Only | CPU | **Yes (Instant)** | **Primary Local CPU Voice Engine** |
| **Speech Recognition** | OpenAI Whisper | Whisper base / small | **MIT** | Permitted | 2–4 GB / CPU | Yes | Enabled (remote GPU or local when PyTorch/ctranslate2 available) |
| **LLM / Script Gen** | DeepSeek R1 / Qwen 2.5 (7B/32B) via Ollama | DeepSeek-R1-Distill / Qwen2.5-7B | **MIT / Apache 2.0** (Verify <7B Qwen cards!) | Permitted | 6–8 GB RAM (CPU Q4) | Yes (Ollama CPU) | Enabled via Ollama adapter + deterministic template fallback |
| **3D / Orchestration** | Blender / ComfyUI / Node-RED | Blender (GPL), ComfyUI (GPL-3.0), Node-RED (Apache 2.0) | GPL / Apache 2.0 | Permitted | Local/Remote | Yes | Native visual DAG engine built-in + Node-RED/ComfyUI JSON export/bridge |
| **Social Publishing** | Postiz / Metricool / Official APIs | Metricool Web Free (API is paid!), Meta/YouTube/LinkedIn/Pinterest | AGPL-3.0 (Postiz) / Official APIs | Permitted | CPU | Yes | Official API adapters + Metricool CSV/webhook bridge (no paid Metricool API assumed) |
