"""Centralized Multilingual Localization (Hinglish default, Hindi, English) for Olive AI Studio backend."""
from __future__ import annotations

from fastapi import Request

SUPPORTED_LANGUAGES = ("hinglish", "hindi", "english")


def normalize_lang(lang: str | None) -> str:
    if not lang:
        return "hinglish"
    low = lang.strip().lower()
    if low in SUPPORTED_LANGUAGES:
        return low
    return "hinglish"


def get_request_lang(request: Request | None, fallback: str = "hinglish") -> str:
    if request is None:
        return normalize_lang(fallback)
    hdr = request.headers.get("x-studio-language")
    if hdr:
        return normalize_lang(hdr)
    return normalize_lang(fallback)


BACKEND_MESSAGES: dict[str, dict[str, str]] = {
    "invalid_credentials": {
        "hinglish": "गलत Email या Password दर्ज किया गया है। कृपया दोबारा जांचें।",
        "hindi": "अमान्य ईमेल या पासवर्ड। कृपया पुनः प्रयास करें।",
        "english": "Invalid email or password.",
    },
    "account_disabled": {
        "hinglish": "यह User Account अभी disabled है। Admin से संपर्क करें।",
        "hindi": "यह उपयोगकर्ता खाता निष्क्रिय है। कृपया एडमिन से संपर्क करें।",
        "english": "Account disabled.",
    },
    "invalid_language": {
        "hinglish": "अमान्य Language। केवल hinglish, hindi, या english चुनें।",
        "hindi": "अमान्य भाषा। केवल hinglish, hindi, या english चुनें।",
        "english": "Invalid language. Choose hinglish, hindi, or english.",
    },
    "safety_publish_external": {
        "hinglish": "Publish करने से पहले Review और explicit human confirmation आवश्यक है।",
        "hindi": "बाहरी सोशल मीडिया पर प्रकाशन से पहले समीक्षा और मानव पुष्टि आवश्यक है।",
        "english": "External social publishing requires explicit human confirmation & Reviewer approval.",
    },
    "safety_delete_project": {
        "hinglish": "Project delete करने से पहले आपकी explicit confirmation आवश्यक है।",
        "hindi": "प्रोजेक्ट हटाने से पहले आपकी स्पष्ट पुष्टि आवश्यक है।",
        "english": "Deleting a project requires explicit user confirmation.",
    },
    "safety_change_connections": {
        "hinglish": "Connected Accounts या API Keys बदलने के लिए Admin confirmation आवश्यक है।",
        "hindi": "कनेक्ट किए गए खाते या API कुंजियाँ बदलने के लिए एडमिन पुष्टि आवश्यक है।",
        "english": "Changing external account connections requires explicit Admin confirmation.",
    },
    "safety_confidential_blocked": {
        "hinglish": "AI Safety Policy द्वारा Blocked: Confidential BrokerIQ owner details share या expose नहीं किए जा सकते।",
        "hindi": "AI सुरक्षा नीति द्वारा अवरुद्ध (Blocked): गोपनीय BrokerIQ मालिक विवरण साझा नहीं किए जा सकते।",
        "english": "Blocked by AI Safety Policy: Confidential BrokerIQ owner details cannot be exposed or shared.",
    },
    "confirm_action_prompt": {
        "hinglish": "Authorization जांच आवश्यक है: {reason} आगे बढ़ने के लिए **Confirm Authorized Action** पर click करें।",
        "hindi": "प्रमाणीकरण आवश्यक है: {reason} आगे बढ़ने के लिए **पुष्टि करें** पर क्लिक करें।",
        "english": "Authorization check required: {reason} Click **Confirm Authorized Action** to proceed.",
    },
    "rbac_no_render_permission": {
        "hinglish": "Role '{role}' के पास creative renders या edits करने की permission नहीं है। कृपया Content Manager, Video Editor, Property Advisor, या Admin role से Sign In करें।",
        "hindi": "भूमिका '{role}' के पास क्रिएटिव रेंडर या संपादन की अनुमति नहीं है। कृपया Content Manager, Video Editor, Property Advisor, या Admin के रूप में साइन इन करें।",
        "english": "Role '{role}' does not have permission to execute creative renders or edits. Switch to Content Manager, Video Editor, Property Advisor, or Admin.",
    },
    "gpu_recommendation": {
        "hinglish": (
            "**GPU Manager Agent सुझाव (₹0 Policy):**\n"
            "- **Daily Video/Poster/Voice Engine**: Local CPU (`{processor}`, FFmpeg तैयार है) — unlimited ₹0 renders।\n"
            "- **Free Generative GPU Models**: `Wan 2.1 1.3B` और `FLUX.1 [schnell]` (Kaggle T4 / Colab `.ipynb` या HF ZeroGPU के माध्यम से उपलब्ध)।\n"
            "- **Free Assistant LLMs**: {llms}"
        ),
        "hindi": (
            "**GPU मैनेजर एजेंट अनुशंसा (₹0 नीति):**\n"
            "- **दैनिक वीडियो/पोस्टर/वॉइस इंजन**: लोकल CPU (`{processor}`, FFmpeg सक्रिय) — असीमित ₹0 रेंडर।\n"
            "- **मुफ्त जनरेटिव GPU मॉडल**: `Wan 2.1 1.3B` और `FLUX.1 [schnell]` (Kaggle T4 / Colab `.ipynb` या HF ZeroGPU पर उपलब्ध)।\n"
            "- **मुफ्त असिस्टेंट LLM**: {llms}"
        ),
        "english": (
            "**GPU Manager Agent Recommendation (₹0 Policy):**\n"
            "- **Daily Video/Poster/Voice Engine**: Local CPU (`{processor}`, FFmpeg Operational) — unlimited ₹0 renders.\n"
            "- **Free Generative GPU Models**: `Wan 2.1 1.3B` & `FLUX.1 [schnell]` via Kaggle T4 / Colab `.ipynb` (or HF ZeroGPU).\n"
            "- **Free Assistant LLMs**: {llms}"
        ),
    },
    "bulk_posters_done": {
        "hinglish": "Graphic Designer Agent ने **{count} Instagram Posters** तैयार करके Media Library में Save कर दिए हैं।",
        "hindi": "ग्राफिक डिज़ाइनर एजेंट ने **{count} इंस्टाग्राम पोस्टर** बनाकर मीडिया लाइब्रेरी में सहेज दिए हैं।",
        "english": "Graphic Designer Agent generated **{count} Instagram posters** and saved them to Media Library.",
    },
    "hindi_vo_done": {
        "hinglish": "Voice Agent ने **{title}** के लिए Hindi Voice-over (#{asset_id}) और `.srt` subtitles तैयार कर दिए हैं।",
        "hindi": "वॉइस एजेंट ने **{title}** के लिए हिंदी वॉइस-ओवर (#{asset_id}) और `.srt` सबटायटल तैयार कर दिए हैं।",
        "english": "Voice Agent prepared the Hindi voice-over (#{asset_id}) and `.srt` subtitles for **{title}**.",
    },
    "reel_done": {
        "hinglish": "आपका Video तैयार हो गया है! Video Director & Editor Agents ने **{title}** के लिए Reality-Lock सुरक्षित **{duration}s cinematic Reel** (#{asset_id}) render कर दी है।",
        "hindi": "आपका वीडियो तैयार हो गया है! वीडियो डायरेक्टर और एडिटर एजेंट्स ने **{title}** के लिए Reality-Lock सुरक्षित **{duration}s सिनेमैटिक रील** (#{asset_id}) रेंडर कर दी है।",
        "english": "Video Director & Editor Agents rendered a Reality-Lock preserved **{duration}s cinematic reel** (#{asset_id}) for **{title}**.",
    },
    "clean_cut_done": {
        "hinglish": "Video Editor Agent ने अनावश्यक transitions हटाकर clean MP4 Video (#{asset_id}) Export कर दिया है।",
        "hindi": "वीडियो एडिटर एजेंट ने अनावश्यक ट्रांज़िशन हटाकर क्लीन MP4 वीडियो (#{asset_id}) एक्सपोर्ट कर दिया है।",
        "english": "Video Editor Agent removed unnecessary transitions and exported a clean MP4 (#{asset_id}).",
    },
    "weekly_campaign_done": {
        "hinglish": "Creative Director & Social Media Agents ने **{title}** का weekly campaign poster और **{platforms} Platform Drafts** तैयार कर दिए हैं — Publish करने से पहले Approval Queue में Review करें।",
        "hindi": "क्रिएटिव डायरेक्टर और सोशल मीडिया एजेंट्स ने **{title}** का साप्ताहिक कैंपेन पोस्टर और **{platforms} प्लेटफॉर्म ड्राफ्ट** तैयार कर दिए हैं — प्रकाशन से पहले अप्रूवल कतार में समीक्षा करें।",
        "english": "Creative Director & Social Media Agents queued the weekly campaign poster and **{platforms} platform drafts** for **{title}** in the Reviewer Approval Queue.",
    },
    "welcome_fallback": {
        "hinglish": (
            "नमस्ते! मैं Olive AI Studio Central Assistant हूँ। अभी active property **{prop_title}** है।\n"
            "आप मुझे कमांड दे सकते हैं: *'30-second reel बनाओ'*, *'5 Instagram posters बनाओ'*, *'Hindi voice-over add करें'*, *'Weekly campaign तैयार करें'*, या *'Best free AI model चुनें'*।"
        ),
        "hindi": (
            "नमस्ते! मैं Olive AI Studio केंद्रीय AI सहायक हूँ। वर्तमान सक्रिय प्रॉपर्टी **{prop_title}** है।\n"
            "आप मुझे निर्देश दे सकते हैं: *'30-सेकंड की रील बनाएं'*, *'5 इंस्टाग्राम पोस्टर बनाएं'*, *'हिंदी वॉइस-ओवर जोड़ें'*, या *'मुफ्त AI मॉडल चुनें'*।"
        ),
        "english": (
            "Hello! I am the Olive AI Studio Central Assistant. Active property: **{prop_title}**.\n"
            "Try commands like *'Create a 30-second reel'*, *'Create five Instagram posters'*, *'Add a Hindi voice-over'*, or *'Select best free AI model'*."
        ),
    },
    "x_disabled": {
        "hinglish": "X (Twitter) API में free publishing tier उपलब्ध नहीं है और ₹0 Zero-Cost Policy के कारण यह disabled है।",
        "hindi": "X (Twitter) API में स्थायी मुफ्त प्रकाशन उपलब्ध नहीं है और ₹0 शून्य-लागत नीति के तहत निष्क्रिय है।",
        "english": "X API does not provide a permanent free publishing tier and is disabled under the ₹0 Zero-Cost Policy.",
    },
    "approval_gate_blocked": {
        "hinglish": "Publish करने से पहले Review आवश्यक है: Reviewer/Admin approval के बिना Content publish नहीं किया जा सकता।",
        "hindi": "प्रकाशन अवरुद्ध: समीक्षक या एडमिन की स्वीकृति के बिना सामग्री प्रकाशित नहीं की जा सकती।",
        "english": "Approval Gate Blocked: Content cannot be published without Reviewer/Admin approval.",
    },
    "social_creds_missing": {
        "hinglish": "अधिकृत {platform} OAuth/API credentials जुड़े नहीं हैं। Integrations में free API जोड़ें या Metricool CSV Export करें।",
        "hindi": "आधिकारिक {platform} OAuth/API क्रेडेंशियल जुड़े नहीं हैं। कृपया Integrations में कॉन्फ़िगर करें या Metricool CSV निर्यात करें।",
        "english": "Official {platform} OAuth/API credentials not connected. Configure official free API access in Integrations or export via Metricool CSV Bridge.",
    },
    "integration_excluded": {
        "hinglish": "यह Integration ₹0 Zero-Cost Policy के अंतर्गत बंद (Excluded) है।",
        "hindi": "यह इंटीग्रेशन ₹0 शून्य-लागत नीति के अंतर्गत अवरुद्ध है।",
        "english": "Integration is excluded under ₹0 Zero-Cost Policy",
    },
}


def tr(key: str, lang: str = "hinglish", **kwargs) -> str:
    norm = normalize_lang(lang)
    entry = BACKEND_MESSAGES.get(key)
    if not entry:
        return key
    template = entry.get(norm) or entry.get("hinglish") or entry.get("english") or key
    if kwargs:
        try:
            return template.format(**kwargs)
        except Exception:
            return template
    return template
