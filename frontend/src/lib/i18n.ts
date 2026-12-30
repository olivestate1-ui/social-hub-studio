export type StudioLanguage = "hinglish" | "hindi" | "english";

const LANG_KEY = "olive_studio_lang";

export const STUDIO_LANGUAGES: Array<{
  id: StudioLanguage;
  label: string;
  shortLabel: string;
  speechLang: string;
}> = [
  { id: "hinglish", label: "Hinglish", shortLabel: "Hinglish", speechLang: "hi-IN" },
  { id: "hindi", label: "हिंदी", shortLabel: "हिंदी", speechLang: "hi-IN" },
  { id: "english", label: "English", shortLabel: "English", speechLang: "en-IN" },
];

export function getStoredLanguage(): StudioLanguage {
  if (typeof window === "undefined") return "hinglish";
  const val = localStorage.getItem(LANG_KEY);
  if (val === "hindi" || val === "english" || val === "hinglish") return val;
  return "hinglish";
}

export function setStoredLanguage(lang: StudioLanguage) {
  if (typeof window === "undefined") return;
  localStorage.setItem(LANG_KEY, lang);
}

export interface TranslationEntry {
  hinglish: string;
  hindi: string;
  english: string;
}

export const TRANSLATIONS = {
  // ---- Navigation & App Shell ----
  "app.title": { hinglish: "Olive AI Studio", hindi: "Olive AI Studio", english: "Olive AI Studio" },
  "app.subtitle": {
    hinglish: "Your Gateway to Gurgaon Real Estate.",
    hindi: "गुरुग्राम रियल एस्टेट का आपका प्रवेश द्वार।",
    english: "Your Gateway to Gurgaon Real Estate.",
  },
  "app.init": {
    hinglish: "Olive AI Studio Load हो रहा है...",
    hindi: "Olive AI Studio लोड हो रहा है...",
    english: "Initializing Olive AI Studio...",
  },
  "shell.searchPlaceholder": {
    hinglish: "किसी भी Studio Module पर जाएं...",
    hindi: "किसी भी स्टूडियो मॉड्यूल पर जाएं...",
    english: "Jump to studio module...",
  },
  "shell.cmdPlaceholder": {
    hinglish: "19 Olive AI Studio Modules में से खोजें...",
    hindi: "सभी 19 Olive AI Studio मॉड्यूल में से खोजें...",
    english: "Search any of 19 Olive AI Studio modules...",
  },
  "shell.aiAssistantBtn": { hinglish: "AI Assistant", hindi: "AI सहायक", english: "AI Assistant" },
  "shell.zeroCostBadge": {
    hinglish: "₹0 Policy • CPU तैयार",
    hindi: "₹0 नीति • CPU तैयार",
    english: "₹0 Policy • CPU Ready",
  },
  "shell.toggleSidebar": { hinglish: "Sidebar छुपाएं/दिखाएं", hindi: "साइडबार बदलें", english: "Toggle Sidebar" },
  "shell.toggleTheme": { hinglish: "Dark / Light Mode बदलें", hindi: "डार्क / लाइट मोड बदलें", english: "Toggle Dark / Light Mode" },
  "shell.signOut": { hinglish: "Sign Out करें", hindi: "साइन आउट करें", english: "Sign Out" },
  "shell.langLabel": { hinglish: "Studio Language", hindi: "स्टूडियो भाषा", english: "Studio Language" },

  // Auth / Login
  "auth.badge": {
    hinglish: "₹0 Zero-Cost Studio • RBAC सुरक्षित",
    hindi: "₹0 शून्य-लागत स्टूडियो • RBAC सुरक्षित",
    english: "₹0 Zero-Cost Studio • RBAC Secured",
  },
  "auth.email": { hinglish: "Email", hindi: "ईमेल", english: "Email" },
  "auth.password": { hinglish: "Password", hindi: "पासवर्ड", english: "Password" },
  "auth.signInTitle": { hinglish: "Studio में Sign In करें", hindi: "स्टूडियो में साइन इन करें", english: "Sign In to Studio" },
  "auth.signInBtn": { hinglish: "Studio शुरू करें", hindi: "स्टूडियो खोलें", english: "Sign In to Studio" },
  "auth.quickRole": {
    hinglish: "Quick Role Switcher (Local RBAC Accounts):",
    hindi: "त्वरित भूमिका चयनकर्ता (लोकल RBAC खाते):",
    english: "Quick Role Switcher (Local RBAC Accounts):",
  },
  "auth.failed": {
    hinglish: "Authentication सफल नहीं हो सका।",
    hindi: "प्रमाणीकरण विफल रहा।",
    english: "Authentication failed",
  },

  // Sidebar Groups
  "nav.group.Core": { hinglish: "Core", hindi: "मुख्य", english: "Core" },
  "nav.group.Creative Studios": { hinglish: "Creative Studios", hindi: "क्रिएटिव स्टूडियो", english: "Creative Studios" },
  "nav.group.Real Estate & Brand": { hinglish: "Real Estate & Brand", hindi: "रियल एस्टेट और ब्रांड", english: "Real Estate & Brand" },
  "nav.group.Automation & Social": { hinglish: "Automation & Social", hindi: "ऑटोमेशन और सोशल", english: "Automation & Social" },
  "nav.group.Infrastructure & Admin": { hinglish: "Infrastructure & Admin", hindi: "सिस्टम और एडमिन", english: "Infrastructure & Admin" },

  // Sidebar Items
  "nav.dashboard": { hinglish: "Dashboard", hindi: "डैशबोर्ड", english: "Dashboard" },
  "nav.projects": { hinglish: "Projects", hindi: "प्रोजेक्ट्स", english: "Projects" },
  "nav.film-studio": { hinglish: "AI Film Studio", hindi: "AI फिल्म स्टूडियो", english: "AI Film Studio" },
  "nav.video-editor": { hinglish: "Video Editor", hindi: "वीडियो एडिटर", english: "Video Editor" },
  "nav.image-studio": { hinglish: "Image Studio", hindi: "इमेज स्टूडियो", english: "Image Studio" },
  "nav.graphic-designer": { hinglish: "Graphic Designer", hindi: "ग्राफिक डिज़ाइनर", english: "Graphic Designer" },
  "nav.voice-studio": { hinglish: "Voice Studio", hindi: "वॉइस स्टूडियो", english: "Voice Studio" },
  "nav.avatar-studio": { hinglish: "Avatar Studio", hindi: "अवतार स्टूडियो", english: "Avatar Studio" },
  "nav.property-studio": { hinglish: "Property Studio", hindi: "प्रॉपर्टी स्टूडियो", english: "Property Studio" },
  "nav.media-library": { hinglish: "Media Library", hindi: "मीडिया लाइब्रेरी", english: "Media Library" },
  "nav.brand-kit": { hinglish: "Brand Kit", hindi: "ब्रांड किट", english: "Brand Kit" },
  "nav.ai-automation": { hinglish: "AI Automation", hindi: "AI ऑटोमेशन", english: "AI Automation" },
  "nav.social-planner": { hinglish: "Social Media Planner", hindi: "सोशल मीडिया प्लानर", english: "Social Media Planner" },
  "nav.analytics": { hinglish: "Analytics", hindi: "एनालिटिक्स", english: "Analytics" },
  "nav.gpu-manager": { hinglish: "GPU Manager", hindi: "GPU मैनेजर", english: "GPU Manager" },
  "nav.model-manager": { hinglish: "Model Manager", hindi: "मॉडल मैनेजर", english: "Model Manager" },
  "nav.ai-gateway": { hinglish: "Universal AI Gateway", hindi: "यूनिवर्सल AI गेटवे", english: "Universal AI Gateway" },
  "nav.integrations": { hinglish: "Integrations", hindi: "इंटीग्रेशन", english: "Integrations" },
  "nav.team-management": { hinglish: "Team Management", hindi: "टीम प्रबंधन", english: "Team Management" },
  "nav.settings": { hinglish: "Settings", hindi: "सेटिंग्स", english: "Settings" },

  // ---- Common Actions & Status ----
  "common.save": { hinglish: "Save करें", hindi: "सहेजें", english: "Save" },
  "common.saveChanges": { hinglish: "बदलाव Save करें", hindi: "बदलाव सहेजें", english: "Save Changes" },
  "common.test": { hinglish: "Test करें", hindi: "जाँचें", english: "Test" },
  "common.close": { hinglish: "बंद करें", hindi: "बंद करें", english: "Close" },
  "common.download": { hinglish: "Download करें", hindi: "डाउनलोड करें", english: "Download" },
  "common.upload": { hinglish: "Upload करें", hindi: "अपलोड करें", english: "Upload" },
  "common.processing": { hinglish: "Processing हो रही है...", hindi: "प्रोसेसिंग हो रही है...", english: "Processing locally..." },
  "common.status": { hinglish: "Status", hindi: "स्थिति", english: "Status" },
  "common.ready": { hinglish: "तैयार", hindi: "तैयार", english: "Ready" },
  "common.quota": { hinglish: "Free Quota", hindi: "मुफ्त कोटा", english: "Quota" },

  // ---- Dashboard, Projects & Analytics ----
  "dash.heroBadge": {
    hinglish: "Zero-Cost Policy Active • ₹0 Spend Limit • कोई Billing नहीं",
    hindi: "शून्य-लागत नीति सक्रिय • ₹0 खर्च सीमा • कोई बिलिंग नहीं",
    english: "Zero-Cost Policy Active • ₹0 Spend Limit • No Billing Modules",
  },
  "dash.heroDesc": {
    hinglish: "आपका Gateway to Gurgaon Real Estate। CPU-first Video rendering, Property Reality Lock सुरक्षा, Brand-accurate creatives और official Social Approval workflow एक जगह।",
    hindi: "गुरुग्राम रियल एस्टेट का आपका प्रवेश द्वार। CPU-आधारित वीडियो रेंडरिंग, Property Reality Lock सुरक्षा, ब्रांड क्रिएटिव्स और सोशल अप्रूवल वर्कफ़्लो।",
    english: "Your Gateway to Gurgaon Real Estate. CPU-first video rendering, Property Reality Lock preservation, brand-accurate creatives, and official social approval workflows.",
  },
  "dash.openPropertyStudio": { hinglish: "Property Studio खोलें", hindi: "प्रॉपर्टी स्टूडियो खोलें", english: "Open Property Studio" },
  "dash.openVideoEditor": { hinglish: "Video Editor खोलें", hindi: "वीडियो एडिटर खोलें", english: "Video Editor" },
  "dash.kpi.properties": { hinglish: "Verified Properties", hindi: "सत्यापित प्रॉपर्टीज", english: "Verified Properties" },
  "dash.kpi.propertiesSub": { hinglish: "Olive Estate Folders से indexed", hindi: "Olive Estate फ़ोल्डर्स से इंडेक्स्ड", english: "Indexed from Olive Estate folders" },
  "dash.kpi.media": { hinglish: "Media Library Assets", hindi: "मीडिया लाइब्रेरी एसेट्स", english: "Media Library Assets" },
  "dash.kpi.mediaSub": { hinglish: "Photos, Videos, Reels और Audio", hindi: "फ़ोटो, वीडियो, रील्स और ऑडियो", english: "Photos, videos, reels & audio" },
  "dash.kpi.models": { hinglish: "Commercial Models", hindi: "कमर्शियल मॉडल", english: "Commercial Models" },
  "dash.kpi.modelsSub": { hinglish: "License-verified open weights", hindi: "लाइसेंस-सत्यापित ओपन मॉडल", english: "License-verified open weights" },
  "dash.kpi.approvals": { hinglish: "Pending Approvals", hindi: "लंबित अनुमोदन", english: "Pending Approvals" },
  "dash.kpi.approvalsSub": { hinglish: "Publish करने से पहले Review करें", hindi: "प्रकाशन से पहले समीक्षा सक्रिय", english: "Social approval gate active" },
  "dash.computeTitle": { hinglish: "Local Compute Engine", hindi: "लोकल कंप्यूट इंजन", english: "Local Compute Engine" },
  "dash.cpuReady": { hinglish: "CPU तैयार है", hindi: "CPU तैयार", english: "CPU Ready" },
  "dash.processor": { hinglish: "Processor", hindi: "प्रोसेसर", english: "Processor" },
  "dash.cpuLoad": { hinglish: "CPU Load / Threads", hindi: "CPU लोड / थ्रेड्स", english: "CPU Load / Threads" },
  "dash.ramAvail": { hinglish: "उपलब्ध RAM", hindi: "उपलब्ध RAM", english: "RAM Available" },
  "dash.ffmpeg": { hinglish: "FFmpeg Pipeline", hindi: "FFmpeg पाइपलाइन", english: "FFmpeg Pipeline" },
  "dash.operational": { hinglish: "सक्रिय (Operational)", hindi: "सक्रिय", english: "Operational" },
  "dash.missing": { hinglish: "उपलब्ध नहीं", hindi: "अनुपलब्ध", english: "Missing" },
  "dash.cloudGpus": { hinglish: "Connected Cloud GPUs", hindi: "जुड़े हुए क्लाउड GPU", english: "Cloud GPUs Connected" },
  "dash.noCloudGpu": { hinglish: "कोई नहीं (Manual Notebooks तैयार)", hindi: "कोई नहीं (मैनुअल नोटबुक तैयार)", english: "None (Manual Notebooks Ready)" },
  "dash.readingTelemetry": { hinglish: "System telemetry लोड हो रही है...", hindi: "सिस्टम जानकारी लोड हो रही है...", english: "Reading local telemetry..." },
  "dash.quickLaunch": { hinglish: "Creative & Real Estate Quick Launch", hindi: "क्रिएटिव और रियल एस्टेट त्वरित लॉन्च", english: "Creative & Real Estate Quick Launch" },
  "dash.ql.propReel": { hinglish: "Property Reel बनाएं", hindi: "प्रॉपर्टी रील बनाएं", english: "Property Reel Builder" },
  "dash.ql.propReelDesc": { hinglish: "Ken Burns + Reality Lock", hindi: "Ken Burns + Reality Lock", english: "Ken Burns + Reality Lock" },
  "dash.ql.poster": { hinglish: "Poster & Graphic Studio", hindi: "पोस्टर और ग्राफ़िक स्टूडियो", english: "Poster & Graphic Studio" },
  "dash.ql.posterDesc": { hinglish: "Olive Brand Templates", hindi: "Olive ब्रांड टेम्पलेट्स", english: "Olive Brand Templates" },
  "dash.ql.voice": { hinglish: "Hinglish / Hindi Voice", hindi: "हिंग्लिश / हिंदी वॉइस", english: "Hindi / English Voice" },
  "dash.ql.voiceDesc": { hinglish: "TTS + Auto SRT Subtitles", hindi: "TTS + ऑटो SRT सबटायटल", english: "TTS + Auto SRT Subtitles" },
  "dash.ql.editor": { hinglish: "FFmpeg Video Editor", hindi: "FFmpeg वीडियो एडिटर", english: "FFmpeg Video Editor" },
  "dash.ql.editorDesc": { hinglish: "Trim, Grade & Audio Mix", hindi: "ट्रिम, ग्रेड और ऑडियो मिक्स", english: "Trim, Grade & Mix Audio" },
  "dash.ql.auto": { hinglish: "Visual DAG Automation", hindi: "विज़ुअल DAG ऑटोमेशन", english: "Visual DAG Automation" },
  "dash.ql.autoDesc": { hinglish: "Batch Property Workflows", hindi: "बैच प्रॉपर्टी वर्कफ़्लो", english: "Batch Property Workflows" },
  "dash.ql.gpu": { hinglish: "Free GPU Dispatcher", hindi: "फ्री GPU डिस्पैचर", english: "Free GPU Dispatcher" },
  "dash.ql.gpuDesc": { hinglish: "Free GPU उपलब्ध है (Kaggle/Colab)", hindi: "Kaggle / Colab / ZeroGPU", english: "Kaggle / Colab / ZeroGPU" },

  // Projects
  "proj.title": { hinglish: "Projects", hindi: "प्रोजेक्ट्स", english: "Projects" },
  "proj.sub": {
    hinglish: "Timeline, Storyboard और Canvas Autosave के साथ सुरक्षित Workspace।",
    hindi: "टाइमलाइन, स्टोरीबोर्ड और कैनवास ऑटोसेव के साथ स्थायी कार्यक्षेत्र।",
    english: "Persistent workspaces with timeline, storyboard, and canvas autosave.",
  },
  "proj.namePlaceholder": {
    hinglish: "नया Project नाम लिखें (जैसे Sector 47 3BHK Reel)",
    hindi: "नया प्रोजेक्ट शीर्षक लिखें (जैसे Sector 47 3BHK रील)",
    english: "New project title (e.g., Sector 47 3BHK Reel)",
  },
  "proj.descPlaceholder": { hinglish: "Campaign Notes लिखें", hindi: "कैंपेन नोट्स लिखें", english: "Campaign notes" },
  "proj.createBtn": { hinglish: "नया Project बनाएं", hindi: "नया प्रोजेक्ट बनाएं", english: "Create Project" },
  "proj.createdMsg": { hinglish: "नया Project बन गया और Autosave हो गया।", hindi: "नया प्रोजेक्ट सफलतापूर्वक सहेजा गया।", english: "Project created and autosaved." },
  "proj.noNotes": { hinglish: "कोई notes नहीं जोड़े गए।", hindi: "कोई नोट नहीं जोड़ा गया।", english: "No notes added." },
  "proj.updated": { hinglish: "अपडेट:", hindi: "अपडेट:", english: "Updated" },

  // Analytics
  "ana.title": { hinglish: "Analytics & Performance Reports", hindi: "एनालिटिक्स और परफॉर्मेंस रिपोर्ट", english: "Analytics & Performance" },
  "ana.sub": {
    hinglish: "Local studio renders, Approval Queue और Connected Accounts की लाइव Report देखें।",
    hindi: "लोकल स्टूडियो रेंडर, अनुमोदन कतार और जुड़े खातों की लाइव रिपोर्ट।",
    english: "Live operational metrics from local studio renders, approval queues, and connected social endpoints.",
  },
  "ana.totalQueued": { hinglish: "कुल Queued Posts", hindi: "कुल कतारबद्ध पोस्ट", english: "Total Queued Posts" },
  "ana.approved": { hinglish: "Reviewer Approved", hindi: "समीक्षक द्वारा स्वीकृत", english: "Reviewer Approved" },
  "ana.pending": { hinglish: "Review के लिए Pending", hindi: "समीक्षा के लिए लंबित", english: "Pending Approval Gate" },
  "ana.failed": { hinglish: "Failed / Unconnected", hindi: "विफल / असंयुक्त", english: "Failed / Unconnected" },
  "ana.noticeTitle": { hinglish: "Honest Social Analytics Notice", hindi: "ईमानदार सोशल एनालिटिक्स सूचना", english: "Honest Social Analytics Notice" },
  "ana.noticeBody": {
    hinglish: "Integrations में official Meta (Instagram/Facebook/Threads) या YouTube OAuth जुड़ने के बाद Engagement reach और Best Posting Time अपने आप दिखेगा। Olive AI Studio कभी fake analytics नहीं दिखाता।",
    hindi: "Integrations में आधिकारिक Meta या YouTube OAuth जुड़ने के बाद वास्तविक एंगेजमेंट और बेस्ट पोस्टिंग टाइम अपने आप दिखाई देगा। Olive AI Studio कभी नकली आंकड़े नहीं दिखाता।",
    english: "Engagement reach, best posting-time windows, and follower impressions populate automatically once official Meta (Instagram/Facebook/Threads) or YouTube OAuth tokens are configured in Integrations. Olive AI Studio never fabricates synthetic social engagement metrics.",
  },
  "ana.diskFree": { hinglish: "उपलब्ध Local Disk:", hindi: "उपलब्ध लोकल डिस्क:", english: "Local Disk Available:" },
  "ana.totalSpend": { hinglish: "कुल खर्च:", hindi: "कुल खर्च:", english: "Total Spend Incurred:" },

  // ---- Central AI Assistant ----
  "asst.title": { hinglish: "Central AI Assistant", hindi: "केंद्रीय AI सहायक", english: "Central AI Assistant" },
  "asst.tabChat": { hinglish: "Chat", hindi: "चैट", english: "Chat" },
  "asst.tabHistory": { hinglish: "History", hindi: "इतिहास", english: "History" },
  "asst.tabMemory": { hinglish: "Memory", hindi: "मेमोरी", english: "Memory" },
  "asst.tabAgents": { hinglish: "Agents & LLMs", hindi: "एजेंट्स और LLM", english: "Agents & LLMs" },
  "asst.autoProperty": { hinglish: "Auto Property चुनें", hindi: "स्वतः प्रॉपर्टी चुनें", english: "Auto Property" },
  "asst.attachAsset": { hinglish: "Photo/Video Upload/Select करें", hindi: "फ़ोटो/वीडियो चुनें", english: "Attach Photo/Video" },
  "asst.autoLlm": { hinglish: "Auto Free AI Model", hindi: "स्वतः मुफ्त AI मॉडल", english: "Auto Free LLM" },
  "asst.welcomeTitle": {
    hinglish: "Multi-Agent AI Assistant (Hinglish Mode)",
    hindi: "मल्टी-एजेंट AI सहायक (हिंदी मोड)",
    english: "Conversational Multi-Agent Studio",
  },
  "asst.welcomeBody": {
    hinglish: "Hinglish, हिंदी या English में बोलें या लिखें। मैं सीधे Property Reels, Posters, Voice-overs, QC Reviews और Campaigns चलाता हूँ।",
    hindi: "हिंदी, हिंग्लिश या अंग्रेज़ी में बोलें या लिखें। मैं सीधे रील्स, पोस्टर, वॉइस-ओवर, क्वालिटी चेक और कैंपेन चलाता हूँ।",
    english: "Speak or type in Hinglish, Hindi, or English. I directly execute reels, posters, voice-overs, QC reviews, and campaigns.",
  },
  "asst.inputPlaceholder": {
    hinglish: "Hinglish, हिंदी या English में Command लिखें...",
    hindi: "हिंदी, हिंग्लिश या अंग्रेज़ी में निर्देश लिखें...",
    english: "Ask in Hinglish, Hindi, or English...",
  },
  "asst.confirmAction": { hinglish: "Authorized Action Confirm करें", hindi: "अनुमोदित कार्रवाई की पुष्टि करें", english: "Confirm Authorized Action" },
  "asst.executing": { hinglish: "AI Agents आपका काम तैयार कर रहे हैं...", hindi: "AI एजेंट्स कार्य पूरा कर रहे हैं...", english: "Agents executing task..." },
  "asst.voiceTooltip": { hinglish: "Voice Command (Hinglish / हिंदी / English)", hindi: "वॉइस कमांड (हिंदी / हिंग्लिश / अंग्रेज़ी)", english: "Voice Command (Hindi / English / Hinglish)" },
  "asst.noHistory": { hinglish: "अभी कोई पिछली Assistant बातचीत नहीं है।", hindi: "अभी कोई पिछला सत्र नहीं है।", english: "No previous assistant sessions yet." },
  "asst.addMemoryTitle": { hinglish: "Persistent Studio Memory जोड़ें", hindi: "स्थायी स्टूडियो मेमोरी जोड़ें", english: "Add Persistent Studio Memory" },
  "asst.saveMemory": { hinglish: "Memory Save करें", hindi: "मेमोरी सहेजें", english: "Save Memory" },
  "asst.memKeyPlaceholder": { hinglish: "Memory Key", hindi: "मेमोरी कुंजी", english: "Memory key" },
  "asst.memValPlaceholder": { hinglish: "नियम या Style पसंद लिखें", hindi: "नियम या शैली वरीयता लिखें", english: "Rule / style preference value" },
  "asst.freeLlmTitle": { hinglish: "Free AI LLM Providers (₹0 Policy)", hindi: "मुफ्त AI LLM प्रदाता (₹0 नीति)", english: "Free AI LLM Providers (₹0 Policy)" },
  "asst.agentsHeading": { hinglish: "11 Specialized Orchestration Agents", hindi: "11 विशेषज्ञ AI एजेंट्स", english: "11 Specialized Orchestration Agents" },
  "asst.newChat": { hinglish: "नई Chat शुरू करें", hindi: "नई चैट शुरू करें", english: "New Conversation" },
  "asst.toggleWidth": { hinglish: "चौड़ाई बदलें", hindi: "चौड़ाई बदलें", english: "Toggle Width" },
  "asst.cmd1": { hinglish: "इन Property Photos से 30-second Reel बनाएं", hindi: "इन प्रॉपर्टी फ़ोटो से 30-सेकंड की रील बनाएं", english: "Create a 30-second reel from these property photos" },
  "asst.cmd2": { hinglish: "5 अलग Instagram Posters बनाएं", hindi: "5 अलग-अलग इंस्टाग्राम पोस्टर बनाएं", english: "Create five different Instagram posters" },
  "asst.cmd3": { hinglish: "पेशेवर Hindi Voice-over जोड़ें", hindi: "पेशेवर हिंदी वॉइस-ओवर जोड़ें", english: "Add a professional Hindi voice-over" },
  "asst.cmd4": { hinglish: "बिना Property बदले Video को ज़्यादा Cinematic बनाएं", hindi: "प्रॉपर्टी बदले बिना वीडियो को अधिक सिनेमैटिक बनाएं", english: "Make this video more cinematic without changing the actual property" },
  "asst.cmd5": { hinglish: "पूरा Weekly Marketing Campaign तैयार करें", hindi: "पूरा साप्ताहिक मार्केटिंग कैंपेन तैयार करें", english: "Generate a complete weekly marketing campaign" },
  "asst.cmd6": { hinglish: "Video Review करें और गलतियां ठीक करें", hindi: "वीडियो की समीक्षा करें और विसंगतियां सुधारें", english: "Review the video and correct visual inconsistencies" },
  "asst.cmd7": { hinglish: "सबसे बेहतर Free AI Model चुनें", hindi: "सर्वश्रेष्ठ मुफ्त AI मॉडल चुनें", english: "Select the best available free AI model" },

  // ---- AI Film Studio & Video Editor ----
  "film.title": { hinglish: "AI Film Studio & Storyboard Builder", hindi: "AI फिल्म स्टूडियो और स्टोरीबोर्ड बिल्डर", english: "AI Film Studio & Storyboard Builder" },
  "film.sub": {
    hinglish: "Multi-scene Video तैयार करें। Zero-Cost GPU Manager द्वारा Wan 2.1 और LTX-Video जैसे Open-Weight Models चलाएं।",
    hindi: "मल्टी-सीन सिनेमैटिक वीडियो तैयार करें। शून्य-लागत GPU मैनेजर द्वारा Wan 2.1 और LTX-Video मॉडल चलाएं।",
    english: "Multi-scene cinematic builder. Dispatches heavy open-weight video models (Wan 2.1, LTX-Video) through the Zero-Cost GPU Manager.",
  },
  "film.modelLabel": { hinglish: "AI Model चुनें (Commercial Safe)", hindi: "AI वीडियो मॉडल चुनें (व्यावसायिक सुरक्षित)", english: "AI Video Model (Commercial Safe)" },
  "film.cameraLabel": { hinglish: "Camera Movement चुनें", hindi: "कैमरा मूवमेंट चुनें", english: "Camera Movement" },
  "film.aspectPreset": { hinglish: "Aspect Ratio & Preset", hindi: "आस्पेक्ट रेशियो और प्रीसेट", english: "Aspect & Preset" },
  "film.promptLabel": { hinglish: "Scene Prompt लिखें", hindi: "दृश्य प्रॉम्प्ट लिखें", english: "Scene Prompt" },
  "film.modeLabel": { hinglish: "Generation Mode", hindi: "जनरेशन मोड", english: "Generation Mode" },
  "film.firstFrame": { hinglish: "First-Frame Photo Reference", hindi: "प्रथम-फ्रेम संदर्भ फ़ोटो", english: "First-Frame Reference" },
  "film.lastFrame": { hinglish: "Last-Frame Control", hindi: "अंतिम-फ्रेम नियंत्रण", english: "Last-Frame Control" },
  "film.negPrompt": { hinglish: "Negative Prompt", hindi: "नकारात्मक प्रॉम्प्ट", english: "Negative Prompt" },
  "film.renderCpuBtn": { hinglish: "CPU पर तुरंत Video तैयार करें (MP4)", hindi: "CPU पर तुरंत वीडियो तैयार करें (MP4)", english: "Render Scene Instantly on CPU (MP4)" },
  "film.renderingCpu": { hinglish: "CPU पर MP4 Video तैयार हो रहा है...", hindi: "CPU पर MP4 वीडियो तैयार हो रहा है...", english: "Rendering MP4 on CPU..." },
  "film.exportGpuBtn": { hinglish: "Free GPU Generation शुरू करें (Kaggle/Colab)", hindi: "फ्री GPU नोटबुक जनरेशन शुरू करें", english: "Export Free GPU Notebook (Kaggle/Colab)" },
  "film.videoReady": { hinglish: "आपका Video तैयार हो गया है! (Asset #{id} • ₹0 Local Render)", hindi: "आपका वीडियो तैयार हो गया है! (एसेट #{id} • ₹0 लोकल रेंडर)", english: "CPU Cinematic Scene Ready (Asset #{id} • ₹0 Local Render)" },
  "film.downloadNotebook": { hinglish: "Free GPU Notebook (.ipynb) Download करें", hindi: "मुफ्त GPU नोटबुक (.ipynb) डाउनलोड करें", english: "Download Runnable Free GPU Notebook (.ipynb)" },
  "film.storyboard": { hinglish: "Multi-Scene Storyboard", hindi: "मल्टी-सीन स्टोरीबोर्ड", english: "Multi-Scene Storyboard" },
  "film.addScene": { hinglish: "+ नया Scene जोड़ें", hindi: "+ नया दृश्य जोड़ें", english: "+ Add Scene" },
  "film.history": { hinglish: "Generation History", hindi: "जनरेशन इतिहास", english: "Generation History" },

  "editor.title": { hinglish: "Professional CPU Video Editor", hindi: "प्रोफेशनल CPU वीडियो एडिटर", english: "Professional CPU Video Editor" },
  "editor.sub": {
    hinglish: "Multi-track Timeline, Trim/Split, Speed, Color Grading और Audio Mixing के साथ Video तैयार करें — 100% Free CPU पर।",
    hindi: "मल्टी-ट्रैक टाइमलाइन, ट्रिम, स्पीड, कलर ग्रेडिंग और ऑडियो मिक्सिंग के साथ 100% CPU पर वीडियो संपादित करें।",
    english: "Multi-track timeline, trim/split, speed ramp, color grading, audio mixing, and MP4/WebM export — 100% CPU powered.",
  },
  "editor.undo": { hinglish: "Undo", hindi: "पूर्ववत", english: "Undo" },
  "editor.redo": { hinglish: "Redo", hindi: "पुनः करें", english: "Redo" },
  "editor.templates": { hinglish: "Editing Templates...", hindi: "एडिटिंग टेम्पलेट्स...", english: "Templates..." },
  "editor.autosave": { hinglish: "बदलाव Save करें", hindi: "प्रोजेक्ट सहेजें", english: "Autosave" },
  "editor.exportBtn": { hinglish: "{res} {fmt} Video Export करें", hindi: "{res} {fmt} वीडियो एक्सपोर्ट करें", english: "Export {res} {fmt}" },
  "editor.rendering": { hinglish: "FFmpeg Video Render हो रहा है...", hindi: "FFmpeg वीडियो रेंडर हो रहा है...", english: "Rendering FFmpeg..." },
  "editor.clips": { hinglish: "Video Clips ({count})", hindi: "वीडियो क्लिप्स ({count})", english: "Video Clips ({count})" },
  "editor.monitor": { hinglish: "Preview Monitor", hindi: "प्रीव्यू मॉनिटर", english: "Program Monitor" },
  "editor.noClip": { hinglish: "पहले कोई Video Clip चुनें या Property Reel बनाएं", hindi: "पहले कोई वीडियो क्लिप चुनें या प्रॉपर्टी रील बनाएं", english: "Select a clip or render a Property Reel first" },
  "editor.controls": { hinglish: "Trim, Color & Export Controls", hindi: "ट्रिम, कलर और एक्सपोर्ट नियंत्रण", english: "Trim, Color & Export Controls" },
  "editor.timeline": { hinglish: "Multi-Track Timeline", hindi: "मल्टी-ट्रैक टाइमलाइन", english: "Multi-Track Timeline" },

  // ---- Image & Graphic Design Studio ----
  "img.title": { hinglish: "AI Image Studio", hindi: "AI इमेज स्टूडियो", english: "AI Image Studio" },
  "img.sub": {
    hinglish: "AI Model चुनें (FLUX.1-schnell Apache 2.0, SDXL) Free GPU पर चलाएं या तुरंत CPU पर Background हटाएं।",
    hindi: "कमर्शियल सुरक्षित Text-to-Image (FLUX.1-schnell, SDXL) और तुरंत CPU बैकग्राउंड रिमूवल।",
    english: "Commercially cleared Text-to-Image (FLUX.1-schnell Apache 2.0, SDXL) via Free GPU Manager + instant CPU GrabCut background removal.",
  },
  "img.genTitle": { hinglish: "AI Image Generation शुरू करें (Free GPU Queue)", hindi: "AI इमेज जनरेशन (फ्री GPU कतार)", english: "AI Image Generation (Free GPU Queue)" },
  "img.dispatchBtn": { hinglish: "Image Generation शुरू करें", hindi: "इमेज जनरेशन शुरू करें", english: "Dispatch Image Generation" },
  "img.cutoutTitle": { hinglish: "तुरंत CPU Background Removal & Object Cleanup", hindi: "तुरंत CPU बैकग्राउंड और ऑब्जेक्ट रिमूवल", english: "Instant CPU Background Removal" },
  "img.removeBg": { hinglish: "Background हटाएं (CPU GrabCut)", hindi: "बैकग्राउंड हटाएं (CPU GrabCut)", english: "Remove Background (CPU GrabCut)" },
  "img.inpaint": { hinglish: "Object Remove करें (CPU Inpaint)", hindi: "ऑब्जेक्ट हटाएं (CPU Inpaint)", english: "Object Removal (CPU Inpaint)" },

  "gfx.title": { hinglish: "Graphic Designer (Interactive Canvas)", hindi: "ग्राफ़िक डिज़ाइनर (इंटरैक्टिव कैनवास)", english: "Graphic Designer (Interactive Canvas)" },
  "gfx.sub": {
    hinglish: "Canvas पर Text/Badge Layers को Drag करें, Social Media Size चुनें और High-Res Poster Export करें।",
    hindi: "कैनवास पर टेक्स्ट और बैज ड्रैग करें, सोशल मीडिया आकार चुनें और पोस्टर एक्सपोर्ट करें।",
    english: "Drag text/badge layers directly on the canvas, switch social media sizes, and export high-res PNG/JPEG/WebP.",
  },
  "gfx.exportBtn": { hinglish: "{w}×{h} {fmt} Export करें", hindi: "{w}×{h} {fmt} एक्सपोर्ट करें", english: "Export {w}×{h} {fmt}" },
  "gfx.inspector": { hinglish: "Template & Layer Settings", hindi: "टेम्पलेट और लेयर सेटिंग्स", english: "Template & Layer Inspector" },
  "gfx.sizeLabel": { hinglish: "Social Media Template", hindi: "सोशल मीडिया टेम्पलेट", english: "Social Size Template" },
  "gfx.photoLayer": { hinglish: "Property Photo चुनें", hindi: "प्रॉपर्टी फ़ोटो चुनें", english: "Property Photo Layer" },
  "gfx.badgeText": { hinglish: "Badge Text (Draggable)", hindi: "बैज टेक्स्ट (ड्रैग करने योग्य)", english: "Badge Pill Text (Draggable)" },
  "gfx.headline": { hinglish: "Headline Text (Draggable)", hindi: "मुख्य शीर्षक (ड्रैग करने योग्य)", english: "Headline Layer (Draggable)" },
  "gfx.tagline": { hinglish: "Tagline Text", hindi: "टैगलाइन टेक्स्ट", english: "Tagline Layer" },
  "gfx.downloadCreative": { hinglish: "तैयार Design Download करें", hindi: "तैयार डिज़ाइन डाउनलोड करें", english: "Download Rendered Creative" },
  "gfx.backCanvas": { hinglish: "Canvas पर वापस जाएं", hindi: "कैनवास पर वापस जाएं", english: "Back to Interactive Canvas" },

  // ---- Voice & Avatar Studio ----
  "voice.title": { hinglish: "AI Voice & Audio Studio", hindi: "AI वॉइस और ऑडियो स्टूडियो", english: "AI Voice & Audio Studio" },
  "voice.sub": {
    hinglish: "Hinglish, Hindi & English Voice-over, ऑटो SRT Subtitles, Offline SAPI5 और Consent-locked Voice Cloning।",
    hindi: "हिंदी, हिंग्लिश और अंग्रेज़ी वॉइस-ओवर, स्वचालित SRT सबटायटल और सहमति-आधारित वॉइस क्लोनिंग।",
    english: "Hindi, English & Hinglish narration, automatic SRT subtitle generation, offline SAPI5 fallback, and authorized voice cloning guardrails.",
  },
  "voice.langLabel": { hinglish: "Voice और Language चुनें", hindi: "आवाज़ और भाषा चुनें", english: "Voice & Language" },
  "voice.engineLabel": { hinglish: "Voice Engine चुनें", hindi: "वॉइस इंजन चुनें", english: "Engine" },
  "voice.paceLabel": { hinglish: "Speed / Modulation", hindi: "गति / मॉड्यूलेशन", english: "Pace / Modulation" },
  "voice.genBtn": { hinglish: "Voice-Over & SRT तैयार करें", hindi: "वॉइस-ओवर और SRT तैयार करें", english: "Generate Voice-Over & SRT" },
  "voice.generating": { hinglish: "Audio तैयार हो रहा है...", hindi: "ऑडियो तैयार हो रहा है...", english: "Synthesizing..." },
  "voice.denoise": { hinglish: "Noise हटाएं (FFmpeg Denoise)", hindi: "शोर हटाएं (FFmpeg Denoise)", english: "FFmpeg Denoise & Level" },
  "voice.bgmMix": { hinglish: "Royalty-Free Music & Mix जोड़ें", hindi: "रॉयल्टी-फ्री संगीत और मिक्स जोड़ें", english: "Synth Royalty-Free BGM & Mix" },
  "voice.cloningTitle": { hinglish: "Voice Cloning Safety Rules", hindi: "वॉइस क्लोनिंग सुरक्षा नियम", english: "Voice Cloning Compliance" },
  "voice.cloningDesc": {
    hinglish: "बिना लिखित speaker authorization और consent के Custom Voice Cloning (Chatterbox MIT) लॉक रहता है।",
    hindi: "दस्तावेज़ीकृत वक्ता अनुमति के बिना कस्टम वॉइस क्लोनिंग (Chatterbox MIT) सख्ती से बंद रहती है।",
    english: "Custom voice cloning (Chatterbox MIT) is strictly locked unless documented speaker authorization and consent are recorded in the audit log.",
  },
  "voice.consentLabel": {
    hinglish: "मैं पुष्टि करता हूँ कि Speaker की लिखित Voice Consent सुरक्षित है।",
    hindi: "मैं पुष्टि करता हूँ कि वक्ता की लिखित सहमति अभिलेखित है।",
    english: "I confirm signed written consent is archived for the speaker voice reference.",
  },
  "voice.consentReady": { hinglish: "Consent Verified — Chatterbox GPU Job तैयार", hindi: "सहमति सत्यापित — Chatterbox GPU जॉब तैयार", english: "Consent Verified — Ready for Chatterbox GPU Job" },
  "voice.consentLocked": { hinglish: "Unlock करने के लिए Consent ज़रूरी है", hindi: "अनलॉक करने के लिए सहमति आवश्यक है", english: "Consent Required to Unlock" },

  "avatar.title": { hinglish: "AI Avatar & Lip-Sync Studio", hindi: "AI अवतार और लिप-सिंक स्टूडियो", english: "AI Avatar & Lip-Sync Studio" },
  "avatar.sub": {
    hinglish: "Property Presentation के लिए Photo-based AI Presenters — Commercial-safe MuseTalk v1.5 और LivePortrait के साथ।",
    hindi: "प्रॉपर्टी प्रस्तुति के लिए MuseTalk v1.5 और LivePortrait आधारित डिजिटल प्रजेंटर।",
    english: "Photo-based talking presenters using commercial-safe MuseTalk v1.5 (MIT) and LivePortrait (InsightFace replaced with MediaPipe).",
  },
  "avatar.disclosure": {
    hinglish: "Synthetic Presenter सूचना: हर AI Avatar Video पर स्पष्ट 'AI Digital Presenter' पहचान जोड़ी जाती है।",
    hindi: "सिंथेटिक प्रजेंटर सूचना: सभी AI अवतार वीडियो पर स्पष्ट 'AI डिजिटल प्रजेंटर' लेबल अनिवार्य रूप से जोड़ा जाता है।",
    english: "Synthetic Presenter Disclosure: All AI avatar videos automatically carry a clear 'AI Digital Presenter' identifier.",
  },
  "avatar.presenterLabel": { hinglish: "Presenter का नाम", hindi: "प्रजेंटर का नाम", english: "Presenter Label" },
  "avatar.engineLabel": { hinglish: "AI Avatar Model चुनें", hindi: "लिप-सिंक / एनीमेशन इंजन चुनें", english: "Lip-Sync / Facial Animation Engine" },
  "avatar.scriptLabel": { hinglish: "Presentation Script लिखें", hindi: "प्रस्तुति स्क्रिप्ट लिखें", english: "Presentation Script" },
  "avatar.queueBtn": { hinglish: "Free GPU पर Avatar Generation शुरू करें", hindi: "मुफ्त GPU पर अवतार रेंडर कतारबद्ध करें", english: "Queue Free GPU Avatar Render" },

  // ---- Property Studio (Real Estate AI Engine) ----
  "prop.title": { hinglish: "Property Studio (Property Reality Lock)", hindi: "प्रॉपर्टी स्टूडियो (Property Reality Lock)", english: "Real Estate AI Studio (Property Reality Lock)" },
  "prop.sub": {
    hinglish: "अपनी Property Photos Upload करें या चुनें — असली Room size, खिड़कियां और Exterior view 100% सुरक्षित रहते हैं।",
    hindi: "असली कमरे का आकार, लेआउट, बालकनी और दृश्य 100% सुरक्षित रखते हुए रियल एस्टेट वीडियो और पोस्टर तैयार करें।",
    english: "Strictly preserves actual Gurgaon room geometry, layout, balconies, and views. Zero hallucinated amenities.",
  },
  "prop.virtualStaging": { hinglish: "Virtual Staging Preview Mode", hindi: "वर्चुअल स्टेजिंग प्रीव्यू मोड", english: "Virtual Staging Preview Mode" },
  "prop.rescanBtn": { hinglish: "Property Folders Rescan करें", hindi: "प्रॉपर्टी फ़ोल्डर रीस्कैन करें", english: "Rescan Desktop Folders" },
  "prop.stagingNotice": {
    hinglish: "Virtual Staging Mode चालू है: हर Poster और Reel पर 'AI VIRTUAL STAGING PREVIEW' label स्पष्ट दिखेगा।",
    hindi: "वर्चुअल स्टेजिंग मोड सक्रिय है: सभी जनरेट किए गए पोस्टर और रील्स पर स्पष्ट प्रकटीकरण बैज रहेगा।",
    english: "Virtual Staging Mode enabled: all generated posters and reels will carry a mandatory 'AI VIRTUAL STAGING PREVIEW' disclosure badge.",
  },
  "prop.searchPlaceholder": { hinglish: "Sector, BHK या Society खोजें...", hindi: "सेक्टर, BHK या सोसाइटी खोजें...", english: "Search sector, BHK, society..." },
  "prop.realityActive": { hinglish: "Reality Lock सुरक्षित", hindi: "Reality Lock सक्रिय", english: "Reality Lock Active" },
  "prop.btnEnhance": { hinglish: "1. Photo Enhance + Reality Lock", hindi: "1. फ़ोटो सुधार + Reality Lock", english: "1. CPU Enhance + Reality Lock" },
  "prop.btnPoster": { hinglish: "2. Branded Poster बनाएं", hindi: "2. ब्रांडेड पोस्टर बनाएं", english: "2. Generate Branded Poster" },
  "prop.btnReel": { hinglish: "3. 9:16 Reel + Voice-Over तैयार करें", hindi: "3. 9:16 रील + वॉइस-ओवर तैयार करें", english: "3. Render 9:16 Reel + Voice-Over" },
  "prop.btnPerspective": { hinglish: "Perspective सुधारें", hindi: "परिप्रेक्ष्य सुधारें", english: "Perspective Fix" },
  "prop.btnBulk": { hinglish: "Bulk 5 Posters बनाएं", hindi: "एक साथ 5 पोस्टर बनाएं", english: "Bulk 5 Posters" },
  "prop.btnPano": { hinglish: "360 Sweep Tour बनाएं", hindi: "360 पैनोरमिक टूर बनाएं", english: "360 Sweep Tour" },
  "prop.btnKit": { hinglish: "1-Click Complete Campaign Kit तैयार करें", hindi: "1-क्लिक संपूर्ण कैंपेन किट तैयार करें", english: "1-Click Employee Campaign Kit" },
  "prop.compareLabel": { hinglish: "Compare करने के लिए 2nd Property चुनें:", hindi: "तुलना करने के लिए दूसरी प्रॉपर्टी चुनें:", english: "Compare against:" },
  "prop.compareSelect": { hinglish: "दूसरी Property चुनें...", hindi: "दूसरी प्रॉपर्टी चुनें...", english: "Select 2nd property..." },
  "prop.compareBtn": { hinglish: "Comparison Video तैयार करें", hindi: "तुलना वीडियो तैयार करें", english: "Render Comparison Video" },
  "prop.originalPhoto": { hinglish: "असली Verified Property Photo", hindi: "मूल सत्यापित फ़ोटो", english: "Original Verified Photo" },
  "prop.enhancedPhoto": { hinglish: "Enhanced Photo + Reality Lock", hindi: "सुधारित फ़ोटो + Reality Lock", english: "Enhanced + Reality Lock" },
  "prop.renderedReel": { hinglish: "आपका Video तैयार हो गया है (9:16 MP4)", hindi: "आपका वीडियो तैयार हो गया है (9:16 MP4)", english: "Rendered 9:16 Property Reel (MP4)" },
  "prop.captionReady": { hinglish: "Publish के लिए Ready Social Caption:", hindi: "प्रकाशन के लिए तैयार कैप्शन:", english: "Ready Social Caption:" },
  "prop.msgReelReady": {
    hinglish: "आपका Video तैयार हो गया है! 9:16 Reel ({dur}s) और Voice-over CPU पर {ms} ms में Save हो गए।",
    hindi: "आपका वीडियो तैयार हो गया है! 9:16 रील ({dur}s) और वॉइस-ओवर {ms} ms में तैयार।",
    english: "9:16 Reel ({dur}s) + Voice-over rendered on CPU in {ms} ms.",
  },
  "prop.msgKitReady": {
    hinglish: "1-Click Campaign Kit तैयार हो गया है! Publish करने से पहले Social Planner में {count} Drafts Review करें।",
    hindi: "1-क्लिक कैंपेन किट तैयार है! प्रकाशन से पहले अनुमोदन कतार में {count} ड्राफ्ट समीक्षा करें।",
    english: "1-Click Campaign Kit ready! Queued {count} drafts at Reviewer Approval Gate.",
  },

  // ---- Media Library & Brand Kit ----
  "media.title": { hinglish: "Media Library", hindi: "मीडिया लाइब्रेरी", english: "Media Library" },
  "media.sub": {
    hinglish: "अपनी Property Photos Upload करें, filter करें और तैयार Reels, Posters व Voice-overs Review करें।",
    hindi: "प्रॉपर्टी फ़ोटो अपलोड करें, फ़िल्टर करें और तैयार रील्स, पोस्टर व वॉइस-ओवर देखें।",
    english: "Upload, filter, and inspect verified property photos, MP4 clips, rendered reels, posters, and voice-overs.",
  },
  "media.uploadBtn": { hinglish: "+ अपनी Property Photos Upload करें", hindi: "+ मीडिया अपलोड करें", english: "+ Upload Media" },
  "media.uploading": { hinglish: "Upload हो रहा है...", hindi: "अपलोड हो रहा है...", english: "Uploading..." },
  "media.allCats": { hinglish: "सभी Categories", hindi: "सभी श्रेणियाँ", english: "All Categories" },
  "media.allTypes": { hinglish: "सभी Media Types", hindi: "सभी मीडिया प्रकार", english: "All Media Types" },
  "media.downloadOriginal": { hinglish: "Original File Download करें", hindi: "मूल फ़ाइल डाउनलोड करें", english: "Download Original File" },

  "brand.title": { hinglish: "Olive Estate Brand Kit", hindi: "Olive Estate ब्रांड किट", english: "Olive Estate Brand Kit" },
  "brand.sub": {
    hinglish: "कंपनी Logo, Brand Colors, Tagline, Watermark और Contact Details यहां Save करें।",
    hindi: "ब्रांड रंग, टैगलाइन, वॉटरमार्क और संपर्क पहचान एक स्थान पर प्रबंधित करें।",
    english: "Centralized brand tokens, tagline, watermark, and contact identity.",
  },
  "brand.saveBtn": { hinglish: "बदलाव Save करें", hindi: "ब्रांड किट सहेजें", english: "Save Brand Kit" },
  "brand.savedMsg": { hinglish: "बदलाव Save हो गए ('{name}')।", hindi: "ब्रांड किट '{name}' सहेजी गई।", english: "Saved brand kit '{name}'." },

  // ---- AI Automation & Social Media Planner ----
  "auto.title": { hinglish: "AI Automation Studio (Visual Workflow)", hindi: "AI ऑटोमेशन स्टूडियो (विज़ुअल वर्कफ़्लो)", english: "AI Automation Studio (Visual DAG)" },
  "auto.sub": {
    hinglish: "n8n & ComfyUI जैसा Visual Workflow Builder — Reviewer Approval Gate और Node-RED Export के साथ।",
    hindi: "अनिवार्य समीक्षक अनुमोदन गेट और Node-RED समर्थन के साथ विज़ुअल ऑटोमेशन पाइपलाइन।",
    english: "n8n & ComfyUI-inspired visual node pipelines with mandatory Reviewer Approval Gates and Node-RED compatibility.",
  },
  "auto.runBtn": { hinglish: "Generation / Workflow शुरू करें", hindi: "पाइपलाइन शुरू करें", english: "Run Pipeline" },
  "auto.running": { hinglish: "Workflow चल रहा है...", hindi: "वर्कफ़्लो चल रहा है...", english: "Executing..." },
  "auto.bulkBtn": { hinglish: "Bulk 3 Properties चलाएं", hindi: "एक साथ 3 प्रॉपर्टी चलाएं", english: "Bulk 3 Properties" },
  "auto.graphTitle": { hinglish: "Visual Node Graph", hindi: "विज़ुअल नोड ग्राफ़", english: "Visual Node Graph" },
  "auto.saveCopy": { hinglish: "बदलाव Save करें", hindi: "कॉपी सहेजें", english: "Save Copy" },
  "auto.history": { hinglish: "Workflow Execution History ({count})", hindi: "वर्कफ़्लो निष्पादन इतिहास ({count})", english: "Workflow Execution History ({count})" },

  "social.title": { hinglish: "Social Media Planner & Approval Queue", hindi: "सोशल मीडिया प्लानर और अनुमोदन कतार", english: "Social Media Planner & Approval Queue" },
  "social.sub": {
    hinglish: "सभी Connected Accounts देखें और Publish करने से पहले Review करें। Official Free APIs + Metricool Bridge।",
    hindi: "प्रकाशन से पहले सभी पोस्ट की समीक्षा करें। आधिकारिक मुफ्त API और Metricool ब्रिज।",
    english: "Metricool-inspired scheduler with mandatory Reviewer Approval Gate. Official free APIs + Metricool CSV Bridge.",
  },
  "social.calendarView": { hinglish: "Calendar Grid देखें", hindi: "कैलेंडर ग्रिड देखें", english: "Calendar Grid View" },
  "social.queueView": { hinglish: "Approval Queue देखें", hindi: "अनुमोदन कतार देखें", english: "Approval Queue View" },
  "social.exportCsv": { hinglish: "Metricool Approved CSV Export करें", hindi: "Metricool स्वीकृत CSV एक्सपोर्ट करें", english: "Export Metricool Approved CSV" },
  "social.queueBtn": { hinglish: "+ Review के लिए जोड़ें", hindi: "+ कतार में जोड़ें", english: "+ Queue" },
  "social.approve": { hinglish: "Approve करें", hindi: "स्वीकृत करें", english: "Approve" },
  "social.reject": { hinglish: "Reject करें", hindi: "अस्वीकार करें", english: "Reject" },
  "social.publish": { hinglish: "Publish करें (Review के बाद)", hindi: "प्रकाशित करें", english: "Publish" },
  "social.queuedMsg": { hinglish: "Post तैयार है — Publish करने से पहले Approval Queue में Review करें।", hindi: "पोस्ट अनुमोदन कतार में जोड़ी गई।", english: "Post queued at Reviewer Approval Gate." },

  // ---- GPU Manager, Model Manager, Universal AI Gateway ----
  "gpu.title": { hinglish: "Free GPU Manager & Queue", hindi: "मुफ्त GPU संसाधन प्रबंधक", english: "Intelligent Zero-Cost GPU Resource Manager" },
  "gpu.sub": {
    hinglish: "Free GPU उपलब्ध है या नहीं जांचें — VRAM matching, Quota monitoring और Zero-Cost Auto-Pause के साथ।",
    hindi: "सत्यापित मुफ्त GPU प्रदाता, VRAM मिलान और कोटा समाप्त होने पर स्वचालित रोक।",
    english: "Verified free-tier GPU adapters, VRAM matching, duplicate prevention, and automatic pause on quota exhaustion.",
  },
  "gpu.availableBanner": {
    hinglish: "Free GPU उपलब्ध है (Kaggle / Colab / HF ZeroGPU) — Daily Video, Poster और Voice Local CPU पर ₹0 में चलते हैं।",
    hindi: "मुफ्त GPU उपलब्ध है (Kaggle / Colab / HF ZeroGPU) — दैनिक कार्य लोकल CPU पर ₹0 में चलते हैं।",
    english: "Free GPU resources available (Kaggle / Colab / HF ZeroGPU) — Daily video, poster & voice tasks run on local CPU at ₹0.",
  },
  "gpu.queueTitle": { hinglish: "GPU Job Queue ({count})", hindi: "GPU जॉब कतार ({count})", english: "GPU Job Queue ({count})" },
  "gpu.queueEmpty": {
    hinglish: "अभी कोई Remote GPU Job queue में नहीं है। CPU Rendering बिना इंतज़ार किए Local चलती है।",
    hindi: "अभी कोई रिमोट GPU कार्य कतारबद्ध नहीं है। CPU रेंडरिंग स्थानीय रूप से चलती है।",
    english: "No remote GPU jobs queued yet. CPU rendering runs locally without queuing.",
  },

  "model.title": { hinglish: "AI Model Manager & Commercial Licenses", hindi: "AI मॉडल प्रबंधक और व्यावसायिक लाइसेंस", english: "AI Model Manager & Commercial License Ledger" },
  "model.sub": {
    hinglish: "हर AI Model चुनने से पहले उसका Version, Commercial License, Quantization और VRAM Requirement देखें।",
    hindi: "प्रत्येक ओपन-वेट मॉडल का संस्करण, व्यावसायिक लाइसेंस, क्वांटाइज़ेशन और VRAM आवश्यकता देखें।",
    english: "Every open-weight model is audited for exact version, commercial license eligibility, quantization, and VRAM floor.",
  },

  "gw.title": { hinglish: "Universal Multi-AI Gateway & Plugin Registry", hindi: "यूनिवर्सल मल्टी-AI गेटवे और प्लगइन रजिस्ट्री", english: "Universal Multi-AI Gateway & Plugin Registry" },
  "gw.sub": {
    hinglish: "AI Model चुनें — Gemini, Groq, OpenRouter, Cloudflare, Cohere, NVIDIA, Sarvam AI, Ollama और MCP एक जगह। ₹0 Policy।",
    hindi: "Gemini, Groq, OpenRouter, Cloudflare, Ollama, Sarvam AI और MCP के साथ प्रदाता-स्वतंत्र AI आर्किटेक्चर। ₹0 नीति।",
    english: "Provider-independent AI orchestration across OpenAI-compat, Gemini, Groq, OpenRouter, Cloudflare, Cohere, NVIDIA, SambaNova, Sarvam AI, Ollama, MCP, and custom endpoints — strict ₹0 policy.",
  },
  "gw.selectTitle": { hinglish: "AI Model चुनें & Multi-AI Comparison चलाएं", hindi: "बुद्धिमान मॉडल चयनकर्ता और मल्टी-AI तुलना", english: "Intelligent Model Selector & Multi-AI Collaboration" },
  "gw.autoSelectBtn": { hinglish: "Best Free AI Model चुनें", hindi: "सर्वश्रेष्ठ मुफ्त AI मॉडल चुनें", english: "Auto-Select Best Free Model" },
  "gw.runCollabBtn": { hinglish: "Multi-Model Comparison शुरू करें", hindi: "मल्टी-मॉडल तुलना शुरू करें", english: "Run Multi-Model Comparison" },
  "gw.addCustomTitle": { hinglish: "नया Custom / Future AI Provider या MCP Server जोड़ें", hindi: "कस्टम / भविष्य का AI प्रदाता या MCP सर्वर जोड़ें", english: "Add Custom / Future AI Provider or MCP Server" },
  "gw.registerBtn": { hinglish: "+ नया Provider Save करें", hindi: "+ एडाप्टर पंजीकृत करें", english: "+ Register Plug-and-Play Adapter" },
  "gw.eligibleTitle": { hinglish: "उपलब्ध Free & Local AI Providers ({count})", hindi: "पात्र मुफ्त और लोकल AI प्रदाता ({count})", english: "Eligible Free & Local AI Providers ({count})" },
  "gw.paidTitle": { hinglish: "Paid / Card-Gated Providers — ₹0 Policy के कारण बंद ({count})", hindi: "सशुल्क / कार्ड-आधारित प्रदाता — ₹0 नीति के तहत निष्क्रिय ({count})", english: "Paid / Card-Gated Providers — Kept Inactive Under ₹0 Policy ({count})" },

  // ---- Integrations, Team Management & Settings ----
  "int.title": { hinglish: "Connected Accounts & Integrations (BrokerIQ, Metricool, Ollama)", hindi: "जुड़े हुए खाते और इंटीग्रेशन", english: "Integrations (BrokerIQ, Metricool, Official APIs, Ollama)" },
  "int.sub": {
    hinglish: "सभी Connected Accounts देखें। Fernet-encrypted vault — जो service disconnected है वह स्पष्ट Offline दिखती है।",
    hindi: "सभी जुड़े खातों को देखें। एन्क्रिप्टेड क्रेडेंशियल वॉल्ट — असंयुक्त सेवाएं ईमानदारी से Offline दिखती हैं।",
    english: "Fernet-encrypted credential vault. Disconnected services honestly report Offline rather than simulating success.",
  },
  "int.brokerTitle": { hinglish: "Authorized BrokerIQ JSON Sync", hindi: "अधिकृत BrokerIQ JSON सिंक", english: "Authorized BrokerIQ JSON Sync" },
  "int.brokerBtn": { hinglish: "BrokerIQ Records Sync करें", hindi: "BrokerIQ रिकॉर्ड सिंक करें", english: "Sync BrokerIQ Records" },

  "team.title": { hinglish: "Team Management (RBAC) & Audit History", hindi: "टीम प्रबंधन (RBAC) और ऑडिट इतिहास", english: "Team Management (RBAC) & Audit History" },
  "team.sub": {
    hinglish: "7 User Roles (Super Admin, Admin, Content Manager, Video Editor, Property Advisor, Reviewer, Viewer) और Activity Logs।",
    hindi: "7 भूमिका स्तर और सत्र ट्रैकिंग के साथ सुरक्षित पहुंच नियंत्रण।",
    english: "7 role tiers (Super Admin, Admin, Content Manager, Video Editor, Property Advisor, Reviewer, Viewer) with session tracking.",
  },
  "team.addBtn": { hinglish: "+ Team Member जोड़ें", hindi: "+ टीम सदस्य जोड़ें", english: "+ Add Team Member" },
  "team.accounts": { hinglish: "Authorized Accounts", hindi: "अधिकृत खाते", english: "Authorized Accounts" },
  "team.logs": { hinglish: "Security & Audit Logs", hindi: "सुरक्षा और ऑडिट लॉग", english: "Recent Security & Audit Logs" },

  "set.title": { hinglish: "System Settings, Language & Zero-Cost Compliance", hindi: "सिस्टम सेटिंग्स, भाषा और शून्य-लागत अनुपालन", english: "System Settings, Default Models & Zero-Cost Compliance" },
  "set.sub": {
    hinglish: "Default Language (Hinglish | हिंदी | English), Default AI Models, CPU/GPU Mode और SQLite Backups यहां Manage करें।",
    hindi: "डिफ़ॉल्ट भाषा, AI मॉडल, निष्पादन मोड और डेटाबेस बैकअप यहाँ प्रबंधित करें।",
    english: "Configure default language, AI models, CPU/Free-GPU execution mode, SQLite backups, and ₹0 compliance guardrails.",
  },
  "set.modelsCard": { hinglish: "Language, Default Models & Execution Mode", hindi: "भाषा, डिफ़ॉल्ट मॉडल और निष्पादन मोड", english: "Default Models & Execution Mode" },
  "set.langField": { hinglish: "Studio Language (Default: Hinglish)", hindi: "स्टूडियो भाषा (डिफ़ॉल्ट: Hinglish)", english: "Studio Language (Default: Hinglish)" },
  "set.savePrefsBtn": { hinglish: "बदलाव Save करें", hindi: "प्राथमिकताएं सहेजें", english: "Save Default Model Preferences" },
  "set.savedMsg": { hinglish: "बदलाव Save हो गए — Language और AI Model preferences सुरक्षित हैं।", hindi: "प्राथमिकताएं सफलतापूर्वक सहेजी गईं।", english: "Default AI models & language preferences saved." },
  "set.zeroTitle": { hinglish: "Zero-Cost Compliance Verified (₹0)", hindi: "शून्य-लागत अनुपालन सत्यापित (₹0)", english: "Zero-Cost Compliance Verified" },
  "set.zero1": { hinglish: "Current budget: ₹0 (कोई Card, UPI या Billing API नहीं)", hindi: "वर्तमान बजट: ₹0 (कोई कार्ड, UPI या बिलिंग API नहीं)", english: "Current additional budget: ₹0 (No cards, UPI, or billing APIs)" },
  "set.zero2": { hinglish: "Billing, Checkout, Wallet या Upgrade screens पूरी तरह हटाए गए हैं", hindi: "बिलिंग, चेकआउट, वॉलेट और अपग्रेड स्क्रीन पूर्णतः अनुपस्थित", english: "Billing, checkout, wallet, and upgrade screens completely omitted" },
  "set.zero3": { hinglish: "Free Quota खत्म होने पर Heavy GPU tasks अपने आप Pause हो जाते हैं", hindi: "मुफ्त कोटा समाप्त होने पर भारी GPU कार्य स्वतः रुक जाते हैं", english: "Heavy GPU tasks pause cleanly when free quota hits zero" },
  "set.backupTitle": { hinglish: "Data Ownership, Backup & Export", hindi: "डेटा स्वामित्व, बैकअप और एक्सपोर्ट", english: "Data Ownership, Backup & Export" },
  "set.createBackup": { hinglish: "Local Database Backup बनाएं", hindi: "लोकल डेटाबेस बैकअप बनाएं", english: "Create Local Database Backup" },
  "set.exportJson": { hinglish: "Workspace JSON Export करें", hindi: "वर्कस्पेस JSON एक्सपोर्ट करें", english: "Export Workspace JSON" },
  "set.devLogTitle": { hinglish: "Development & Benchmark Log (Latest Runs)", hindi: "विकास और बेंचमार्क लॉग", english: "Development & Benchmark Log (Latest Runs)" },
  "set.execModeField": { hinglish: "Execution Mode चुनें", hindi: "निष्पादन मोड", english: "Execution Mode" },
  "set.videoModelField": { hinglish: "Default Video Model", hindi: "डिफ़ॉल्ट वीडियो मॉडल", english: "Default Video Model" },
  "set.imageModelField": { hinglish: "Default Image Model", hindi: "डिफ़ॉल्ट इमेज मॉडल", english: "Default Image Model" },
  "set.voiceEngineField": { hinglish: "Default Voice Engine", hindi: "डिफ़ॉल्ट वॉइस इंजन", english: "Default Voice Engine" },
  "set.scriptLlmField": { hinglish: "Default Script LLM", hindi: "डिफ़ॉल्ट स्क्रिप्ट LLM", english: "Default Script LLM" },
  "set.resolutionField": { hinglish: "Default Export Resolution", hindi: "डिफ़ॉल्ट एक्सपोर्ट रिज़ॉल्यूशन", english: "Default Export Resolution" },
  "set.lockThreshold": { hinglish: "Property Reality Lock Threshold ({val})", hindi: "Property Reality Lock सीमा ({val})", english: "Property Reality Lock Threshold ({val})" },
  "set.restorePoints": { hinglish: "उपलब्ध Restore Points ({count})", hindi: "उपलब्ध रिस्टोर पॉइंट्स ({count})", english: "Available Restore Points ({count})" },
  "set.restoreBtn": { hinglish: "Restore करें", hindi: "पुनर्स्थापित करें", english: "Restore" },

  // ---- Nested Labels Across Modules ----
  "editor.trimStart": { hinglish: "Trim Start (sec)", hindi: "शुरुआती समय (सेकंड)", english: "Trim Start (s)" },
  "editor.duration": { hinglish: "Duration (0 = Full)", hindi: "अवधि (0 = पूर्ण)", english: "Duration (s, 0=full)" },
  "editor.speed": { hinglish: "Playback Speed ({val}x)", hindi: "प्लेबैक गति ({val}x)", english: "Playback Speed ({val}x)" },
  "editor.brightness": { hinglish: "Brightness ({val})", hindi: "चमक ({val})", english: "Brightness ({val})" },
  "editor.contrastSat": { hinglish: "Contrast ({c}) • Saturation ({s})", hindi: "कंट्रास्ट ({c}) • सैचुरेशन ({s})", english: "Contrast ({c}) • Saturation ({s})" },
  "editor.stabilize": { hinglish: "Video Stabilize करें", hindi: "वीडियो स्थिर करें", english: "Stabilize" },
  "editor.keepAudio": { hinglish: "असली Audio Track रखें", hindi: "मूल ऑडियो ट्रैक रखें", english: "Keep original audio track" },
  "editor.watermarkPh": { hinglish: "Watermark text लिखें (optional)", hindi: "वॉटरमार्क टेक्स्ट (वैकल्पिक)", english: "Watermark text (optional)" },
  "editor.chromaPh": { hinglish: "Green screen hex (जैसे #00ff00)", hindi: "ग्रीन स्क्रीन हेक्स (जैसे #00ff00)", english: "Green screen hex (e.g. #00ff00)" },
  "editor.savedToast": { hinglish: "Timeline बदलाव Project में Save हो गए।", hindi: "टाइमलाइन प्रोजेक्ट में सहेजी गई।", english: "Timeline autosaved to project." },

  "gfx.bgColor": { hinglish: "Canvas रंग", hindi: "कैनवास रंग", english: "Canvas Bg" },
  "gfx.brandBar": { hinglish: "Brand रंग", hindi: "ब्रांड रंग", english: "Brand Bar" },
  "gfx.formatLabel": { hinglish: "File Format", hindi: "फ़ाइल फॉर्मेट", english: "Format" },

  "model.colModel": { hinglish: "AI Model", hindi: "मॉडल", english: "Model" },
  "model.colCat": { hinglish: "Category", hindi: "श्रेणी", english: "Category" },
  "model.colLic": { hinglish: "Commercial License", hindi: "लाइसेंस", english: "License" },
  "model.colVram": { hinglish: "VRAM / CPU", hindi: "VRAM / CPU", english: "VRAM / CPU" },
  "model.colNotes": { hinglish: "Commercial Notes", hindi: "व्यावसायिक विवरण", english: "Commercial Notes" },

  "brand.nameLabel": { hinglish: "Brand Name", hindi: "ब्रांड का नाम", english: "Brand Name" },
  "brand.taglineLabel": { hinglish: "Company Tagline", hindi: "कंपनी टैगलाइन", english: "Tagline" },
  "brand.watermarkLabel": { hinglish: "Watermark Text", hindi: "वॉटरमार्क टेक्स्ट", english: "Watermark" },
  "brand.websiteLabel": { hinglish: "Website", hindi: "वेबसाइट", english: "Website" },

  "team.namePh": { hinglish: "पूरा नाम लिखें", hindi: "पूरा नाम", english: "Full name" },
  "team.emailPh": { hinglish: "Email लिखें", hindi: "ईमेल", english: "Email" },
  "team.passPh": { hinglish: "Password (कम से कम 6 अक्षर)", hindi: "पासवर्ड (न्यूनतम 6 अक्षर)", english: "Password (min 6 chars)" },
  "team.auditEmpty": { hinglish: "Audit logs केवल Admin / Reviewer को दिखते हैं।", hindi: "ऑडिट लॉग केवल एडमिन / समीक्षक को दिखते हैं।", english: "Audit logs visible to Admin / Reviewer roles." },

  "social.titlePh": { hinglish: "Post Title लिखें", hindi: "पोस्ट शीर्षक", english: "Post title" },
  "social.captionPh": { hinglish: "Verified Caption लिखें", hindi: "सत्यापित कैप्शन", english: "Verified caption" },
  "gw.namePh": { hinglish: "Provider का नाम (जैसे Local vLLM)", hindi: "प्रदाता का नाम (जैसे Local vLLM)", english: "Provider Name (e.g., Local vLLM)" },
  "gw.vendorPh": { hinglish: "Vendor (जैसे Custom / MCP)", hindi: "विक्रेता (जैसे Custom / MCP)", english: "Vendor (e.g., Custom / MCP)" },
  "gw.modelPh": { hinglish: "Default Model / MCP Tool", hindi: "डिफ़ॉल्ट मॉडल / MCP टूल", english: "Default Model / MCP Tool" },
  "gw.urlPh": { hinglish: "Endpoint URL (जैसे http://127.0.0.1:8080/v1)", hindi: "एंडपॉइंट URL", english: "Endpoint Base URL (e.g., http://127.0.0.1:8080/v1)" },
  "gw.keyPh": { hinglish: "Free API Key (Fernet encrypted, optional)", hindi: "मुफ्त API कुंजी (वैकल्पिक)", english: "Optional Free API Key (Fernet encrypted)" },

  // ---- Notifications, Toasts & Error Messages ----
  "prop.msgRescanning": { hinglish: "Desktop Property Folders scan हो रहे हैं...", hindi: "लोकल प्रॉपर्टी फ़ोल्डर स्कैन हो रहे हैं...", english: "Scanning local Olive Estate Desktop property folders..." },
  "prop.msgRescanned": { hinglish: "Rescan पूरा हुआ: +{props} Properties, +{assets} Assets जुड़े।", hindi: "रीस्कैन पूर्ण: +{props} प्रॉपर्टी, +{assets} एसेट जोड़े गए।", english: "Rescan complete: +{props} properties, +{assets} assets indexed." },
  "prop.msgEnhancing": { hinglish: "CPU Photo Analysis और Reality Lock जांच हो रही है...", hindi: "CPU फ़ोटो विश्लेषण और Reality Lock सत्यापन चल रहा है...", english: "Running CPU photo analysis, conservative lighting/sharpness enhancement, and Reality Lock verification..." },
  "prop.msgEnhanced": { hinglish: "Reality Lock {status} (Score: {score}) — {ms} ms में तैयार।", hindi: "Reality Lock {status} (स्कोर: {score}) — {ms} ms में तैयार।", english: "Reality Lock {status} (Score: {score}) in {ms} ms." },
  "prop.msgEnhanceErr": { hinglish: "Photo Enhance सफल नहीं हो सका।", hindi: "फ़ोटो सुधार विफल रहा।", english: "Enhancement failed" },
  "prop.msgPosterBusy": { hinglish: "Olive Estate Branded Poster (1080×1350 PNG) बन रहा है...", hindi: "Olive Estate ब्रांडेड पोस्टर तैयार हो रहा है...", english: "Rendering Olive Estate branded property poster (1080×1350 PNG)..." },
  "prop.msgPosterDone": { hinglish: "Poster {ms} ms में तैयार हो गया।", hindi: "पोस्टर {ms} ms में तैयार हो गया।", english: "Poster generated in {ms} ms." },
  "prop.msgPosterErr": { hinglish: "Poster तैयार नहीं हो सका।", hindi: "पोस्टर निर्माण विफल रहा।", english: "Poster generation failed" },
  "prop.msgReelBusy": { hinglish: "Verified Script, Voice-over और 9:16 Reel CPU पर तैयार हो रही है...", hindi: "सत्यापित स्क्रिप्ट, वॉइस-ओवर और 9:16 रील तैयार हो रही है...", english: "Generating verified script, voice-over, and rendering 9:16 Ken Burns Reel on CPU..." },
  "prop.msgReelErr": { hinglish: "Reel तैयार नहीं हो सकी।", hindi: "रील निर्माण विफल रहा।", english: "Reel generation failed" },
  "prop.msgPerspBusy": { hinglish: "Perspective और Lens alignment सुधारा जा रहा है...", hindi: "परिप्रेक्ष्य सुधार लागू हो रहा है...", english: "Applying conservative architectural keystone & perspective correction..." },
  "prop.msgPerspDone": { hinglish: "Perspective सुधर गया (Reality Lock Score: {score})।", hindi: "परिप्रेक्ष्य सुधारा गया (Reality Lock स्कोर: {score})।", english: "Perspective corrected (Reality Lock score: {score})." },
  "prop.msgCompBusy": { hinglish: "Side-by-Side Comparison Video CPU पर बन रहा है...", hindi: "साइड-बाई-साइड तुलना वीडियो बन रहा है...", english: "Rendering side-by-side Property Comparison MP4 on CPU..." },
  "prop.msgCompDone": { hinglish: "Comparison Video {ms} ms में तैयार हो गया।", hindi: "तुलना वीडियो {ms} ms में तैयार हो गया।", english: "Comparison video rendered in {ms} ms." },
  "prop.msgBulkBusy": { hinglish: "{count} Gurgaon Properties के लिए Olive Posters एक साथ बन रहे हैं...", hindi: "{count} प्रॉपर्टीज़ के लिए पोस्टर एक साथ बन रहे हैं...", english: "Batch-generating Olive Estate posters for {count} Gurgaon properties on CPU..." },
  "prop.msgBulkDone": { hinglish: "Bulk Generation पूरा: {count} Posters Media Library में Save हो गए।", hindi: "बैच जनरेशन पूर्ण: {count} पोस्टर मीडिया लाइब्रेरी में सहेजे गए।", english: "Bulk creative generation finished: {count} posters saved to Media Library." },
  "prop.msgPanoBusy": { hinglish: "360 Panoramic Sweep Tour CPU पर बन रहा है...", hindi: "360 पैनोरमिक टूर तैयार हो रहा है...", english: "Rendering 360 / panoramic sweep video on CPU..." },
  "prop.msgPanoDone": { hinglish: "360 Panoramic Sweep {ms} ms में तैयार हो गया।", hindi: "360 पैनोरमिक टूर {ms} ms में तैयार हो गया।", english: "360 panoramic sweep rendered in {ms} ms." },
  "prop.msgKitBusy": { hinglish: "Complete Campaign Kit (IG Poster, WhatsApp, Voice-over, 9:16 Reel, Approval Drafts) बन रहा है...", hindi: "संपूर्ण कैंपेन किट तैयार हो रहा है...", english: "Generating complete Olive Estate Campaign Kit (IG Poster, WhatsApp, VO, 9:16 Reel, Social Approval Drafts)..." },

  "film.errNoRef": { hinglish: "CPU पर तुरंत Video बनाने के लिए कम से कम एक First-Frame Photo चुनें।", hindi: "तुरंत CPU रेंडर के लिए कम से कम एक प्रथम-फ्रेम फ़ोटो चुनें।", english: "Select at least a First-Frame Reference image to render instantly on CPU." },
  "film.errCpuFail": { hinglish: "CPU Render सफल नहीं हो सका।", hindi: "CPU रेंडर विफल रहा।", english: "CPU render failed" },
  "film.errDispatchFail": { hinglish: "Free GPU Job dispatch नहीं हो सका।", hindi: "GPU जॉब भेजने में त्रुटि।", english: "Failed to dispatch" },

  "editor.msgRendering": { hinglish: "{count} Video Clip(s) local CPU FFmpeg पर Export हो रहे हैं...", hindi: "लोकल CPU FFmpeg पर {count} क्लिप रेंडर हो रहे हैं...", english: "Rendering {count} clip(s) via local CPU FFmpeg pipeline..." },
  "editor.msgExported": { hinglish: "आपका Video तैयार हो गया है! {fmt} ({kb} KB) — {ms} ms में Export।", hindi: "आपका वीडियो तैयार हो गया है! {fmt} ({kb} KB) — {ms} ms में एक्सपोर्ट।", english: "Exported {fmt} ({kb} KB) in {ms} ms." },
  "editor.msgExportErr": { hinglish: "Video Export सफल नहीं हो सका।", hindi: "वीडियो एक्सपोर्ट विफल रहा।", english: "Export failed" },

  "int.msgBrokerSynced": { hinglish: "BrokerIQ Sync पूरा: +{imported} नए, {updated} अपडेट (Owner PII सुरक्षित Masked)।", hindi: "BrokerIQ सिंक पूर्ण: +{imported} आयातित, {updated} अद्यतन (व्यक्तिगत विवरण सुरक्षित)।", english: "BrokerIQ sync complete: +{imported} imported, {updated} updated (owner PII masked)." },
  "int.msgInvalidJson": { hinglish: "अमान्य JSON format — कृपया BrokerIQ डेटा जांचें।", hindi: "अमान्य JSON प्रारूप।", english: "Invalid JSON" },
  "team.msgCreated": { hinglish: "नया Team Member Account बना दिया गया है।", hindi: "नया टीम सदस्य खाता बनाया गया।", english: "Team user created." },
  "team.msgCreateErr": { hinglish: "User Account नहीं बन सका।", hindi: "उपयोगकर्ता खाता बनाने में विफल।", english: "Failed to create user" },
  "team.msgRoleUpdated": { hinglish: "User Role अपडेट हो गया।", hindi: "उपयोगकर्ता भूमिका अपडेट की गई।", english: "Updated user role." },
  "set.msgBackupCreated": { hinglish: "Local SQLite Backup तैयार: {file} ({kb} KB)", hindi: "लोकल SQLite बैकअप निर्मित: {file} ({kb} KB)", english: "Created SQLite backup: {file} ({kb} KB)" },
  "set.msgRestored": { hinglish: "Database '{file}' से Restore हो गया।", hindi: "डेटाबेस '{file}' से पुनर्स्थापित हो गया।", english: "Restored database from {file}." },
  "gw.msgSaved": { hinglish: "{name} की encrypted configuration Save हो गई।", hindi: "{name} का एन्क्रिप्टेड कॉन्फ़िगरेशन सहेजा गया।", english: "Saved encrypted configuration for {name}." },
  "gw.msgCustomAdded": { hinglish: "नया Plug-and-Play Provider '{slug}' जुड़ गया।", hindi: "नया प्लग-एंड-प्ले प्रदाता '{slug}' जोड़ा गया।", english: "Added plug-and-play provider '{slug}'." },
  "gw.msgErr": { hinglish: "Provider configuration Save नहीं हो सकी।", hindi: "प्रदाता कॉन्फ़िगरेशन सहेजने में विफल।", english: "Failed to save" },
} as const satisfies Record<string, TranslationEntry>;

export type TranslationKey = keyof typeof TRANSLATIONS;

export function translate(
  lang: StudioLanguage,
  key: TranslationKey | string,
  vars?: Record<string, string | number>
): string {
  const entry = (TRANSLATIONS as Record<string, TranslationEntry | undefined>)[key];
  let out = entry ? entry[lang] || entry.hinglish || entry.english : key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      out = out.replaceAll(`{${k}}`, String(v));
    }
  }
  return out;
}
