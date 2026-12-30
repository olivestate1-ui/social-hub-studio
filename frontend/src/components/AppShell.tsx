"use client";

import React, { useEffect, useState } from "react";
import {
  BarChart3,
  Bot,
  Building2,
  Calendar,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clapperboard,
  Cpu,
  FilePlus2,
  Film,
  FolderKanban,
  FolderOpen,
  Image as ImageIcon,
  Inbox,
  LayoutDashboard,
  LogOut,
  Megaphone,
  Menu,
  Mic,
  Moon,
  Network,
  Paintbrush,
  Palette,
  Plug,
  ScrollText,
  Search,
  Server,
  Settings,
  ShieldCheck,
  Sun,
  UserCheck,
  Users,
  Workflow,
  X,
} from "lucide-react";
import { apiFetch, getStoredToken, setStoredToken } from "@/lib/api";
import { STUDIO_LANGUAGES } from "@/lib/i18n";
import { useLanguage } from "@/lib/LanguageContext";
import type { HubBrand, ModuleId, UserInfo } from "@/lib/types";
import { AnalyticsView, DashboardView, ProjectsView } from "@/components/modules/DashboardAndProjects";
import { PropertyStudioView } from "@/components/modules/PropertyStudio";
import { FilmStudioView, VideoEditorView } from "@/components/modules/FilmAndVideoStudio";
import { GraphicDesignerView, ImageStudioView } from "@/components/modules/ImageAndDesignStudio";
import { AvatarStudioView, VoiceStudioView } from "@/components/modules/VoiceAndAvatarStudio";
import { AutomationView, SocialPlannerView } from "@/components/modules/AutomationAndSocial";
import {
  BrandKitView,
  GPUManagerView,
  IntegrationsView,
  MediaLibraryView,
  ModelManagerView,
  SettingsView,
  TeamManagementView,
} from "@/components/modules/InfraAndAdmin";
import { AssistantPanel } from "@/components/AssistantPanel";
import { UniversalGatewayView } from "@/components/modules/UniversalGateway";
import {
  HubCalendarAndApprovalsView,
  HubComposerView,
  HubDashboardView,
  HubMediaLibraryView,
  HubVideoStudioView,
} from "@/components/modules/SocialHubStudio";
import {
  HubAnalyticsView,
  HubAuditLogView,
  HubBrandSettingsView,
  HubCampaignsView,
  HubInboxView,
  HubSocialAccountsView,
  HubTeamView,
} from "@/components/modules/SocialHubOps";

const NAV_GROUPS: Array<{
  group: string;
  items: Array<{ id: ModuleId; label: string; icon: React.ElementType; hubOnly?: boolean }>;
}> = [
  {
    group: "Social Hub",
    items: [
      { id: "dashboard", label: "Dashboard", icon: LayoutDashboard, hubOnly: true },
      { id: "hub-calendar", label: "Calendar", icon: Calendar, hubOnly: true },
      { id: "hub-composer", label: "Create Post", icon: FilePlus2, hubOnly: true },
      { id: "hub-video-studio", label: "Video Studio", icon: Film, hubOnly: true },
      { id: "hub-media-library", label: "Media Library", icon: FolderOpen, hubOnly: true },
      { id: "hub-approvals", label: "Approvals", icon: CheckCircle2, hubOnly: true },
      { id: "hub-inbox", label: "Inbox", icon: Inbox, hubOnly: true },
      { id: "hub-analytics", label: "Analytics", icon: BarChart3, hubOnly: true },
      { id: "hub-campaigns", label: "Campaigns", icon: Megaphone, hubOnly: true },
      { id: "hub-social-accounts", label: "Social Accounts", icon: Plug, hubOnly: true },
      { id: "hub-brand-settings", label: "Brand Settings", icon: Palette, hubOnly: true },
      { id: "hub-team", label: "Team & Permissions", icon: Users, hubOnly: true },
      { id: "hub-audit", label: "Audit Log", icon: ScrollText, hubOnly: true },
    ],
  },
  {
    group: "Creative Studios",
    items: [
      { id: "projects", label: "Projects", icon: FolderKanban },
      { id: "film-studio", label: "AI Film Studio", icon: Clapperboard },
      { id: "video-editor", label: "Legacy Video Editor", icon: Film },
      { id: "image-studio", label: "Image Studio", icon: ImageIcon },
      { id: "graphic-designer", label: "Graphic Designer", icon: Paintbrush },
      { id: "voice-studio", label: "Voice Studio", icon: Mic },
      { id: "avatar-studio", label: "Avatar Studio", icon: UserCheck },
      { id: "property-studio", label: "Property Studio", icon: Building2 },
      { id: "media-library", label: "Legacy Media", icon: FolderOpen },
      { id: "brand-kit", label: "Brand Kit", icon: Palette },
    ],
  },
  {
    group: "Automation & Social",
    items: [
      { id: "ai-automation", label: "AI Automation", icon: Workflow },
      { id: "social-planner", label: "Legacy Social Planner", icon: Calendar },
      { id: "analytics", label: "Studio Overview", icon: BarChart3 },
    ],
  },
  {
    group: "Infrastructure & Admin",
    items: [
      { id: "gpu-manager", label: "GPU Manager", icon: Cpu },
      { id: "model-manager", label: "Model Manager", icon: Server },
      { id: "ai-gateway", label: "Universal AI Gateway", icon: Network },
      { id: "integrations", label: "Integrations", icon: Plug },
      { id: "team-management", label: "Team Management", icon: Users },
      { id: "settings", label: "Settings", icon: Settings },
    ],
  },
];

export function AppShell() {
  const [user, setUser] = useState<UserInfo | null>(null);
  const [authChecked, setAuthChecked] = useState(false);
  const [active, setActive] = useState<ModuleId>("dashboard");
  const [collapsed, setCollapsed] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [dark, setDark] = useState(true);
  const [cmdOpen, setCmdOpen] = useState(false);
  const [cmdQuery, setCmdQuery] = useState("");
  const [assistantOpen, setAssistantOpen] = useState(false);
  const { lang, setLang, t } = useLanguage();

  // Multi-brand Social Hub state
  const [brands, setBrands] = useState<HubBrand[]>([]);
  const [activeBrandId, setActiveBrandId] = useState<number>(1);
  const [hubMode, setHubMode] = useState<{ mode: string; mode_label: string }>({
    mode: "demo",
    mode_label: "Demo Mode — files and actions are local; nothing is published",
  });

  // Google OIDC status & OAuth callback feedback
  const [googleCfg, setGoogleCfg] = useState<{ configured: boolean; setup_message: string; note: string } | null>(null);
  const [googleMsg, setGoogleMsg] = useState("");
  const [oauthBanner, setOauthBanner] = useState("");

  // Login state
  const [email, setEmail] = useState("admin@oliveestate.in");
  const [password, setPassword] = useState("OliveStudio@2026");
  const [loginErr, setLoginErr] = useState("");

  const loadBrands = async () => {
    try {
      const res = await apiFetch<{ brands: HubBrand[] }>("/api/hub/brands");
      setBrands(res.brands);
      const savedId = typeof window !== "undefined" ? Number(localStorage.getItem("social_hub_brand_id") || "0") : 0;
      const found = res.brands.find((b) => b.id === savedId) || res.brands[0];
      if (found) setActiveBrandId(found.id);
    } catch {
      // ignore if unauthenticated
    }
  };

  useEffect(() => {
    if (typeof window !== "undefined") {
      if (window.location.hash.startsWith("#google_token=")) {
        const tok = decodeURIComponent(window.location.hash.replace("#google_token=", ""));
        if (tok) setStoredToken(tok);
        window.history.replaceState(null, "", window.location.pathname);
      }
      const urlParams = new URLSearchParams(window.location.search);
      const gErr = urlParams.get("google_auth_error");
      if (gErr) setLoginErr(`Google Sign-In error: ${gErr}`);
      const oauthConn = urlParams.get("oauth_connected");
      const oauthErr = urlParams.get("oauth_error");
      const oauthBrand = Number(urlParams.get("brand_id") || "0");
      if (oauthConn) {
        if (oauthBrand > 0) localStorage.setItem("social_hub_brand_id", String(oauthBrand));
        setOauthBanner(`Connected live OAuth for "${oauthConn}". Check Social Accounts to test or select Page/Channel.`);
        setActive("hub-social-accounts");
        window.history.replaceState(null, "", window.location.pathname);
      } else if (oauthErr) {
        setOauthBanner(`OAuth error: ${oauthErr}`);
        setActive("hub-social-accounts");
        window.history.replaceState(null, "", window.location.pathname);
      }
    }

    apiFetch<{ configured: boolean; setup_message: string; note: string }>("/api/auth/google/config")
      .then(setGoogleCfg)
      .catch(() => {});

    const token = getStoredToken();
    if (!token) {
      setAuthChecked(true);
      return;
    }
    apiFetch<UserInfo>("/api/auth/me")
      .then((u) => {
        setUser(u);
        if (u.preferred_language && (u.preferred_language === "hinglish" || u.preferred_language === "hindi" || u.preferred_language === "english")) {
          setLang(u.preferred_language, false);
        }
        loadBrands();
        apiFetch<{ mode: string; mode_label: string }>("/api/hub/mode").then(setHubMode).catch(() => {});
      })
      .catch(() => setStoredToken(""))
      .finally(() => setAuthChecked(true));
  }, [setLang]);

  useEffect(() => {
    const root = document.documentElement;
    if (dark) root.classList.add("dark");
    else root.classList.remove("dark");
  }, [dark]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((v) => !v);
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "j") {
        e.preventDefault();
        setAssistantOpen((v) => !v);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoginErr("");
    try {
      const res = await apiFetch<{ access_token: string; user: UserInfo }>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setStoredToken(res.access_token);
      setUser(res.user);
      if (res.user.preferred_language && (res.user.preferred_language === "hinglish" || res.user.preferred_language === "hindi" || res.user.preferred_language === "english")) {
        setLang(res.user.preferred_language, false);
      }
      loadBrands();
      apiFetch<{ mode: string; mode_label: string }>("/api/hub/mode").then(setHubMode).catch(() => {});
    } catch (err: unknown) {
      setLoginErr(err instanceof Error ? err.message : t("auth.failed"));
    }
  };

  const handleGoogleLogin = async () => {
    setGoogleMsg("");
    setLoginErr("");
    if (googleCfg && !googleCfg.configured) {
      setGoogleMsg(googleCfg.setup_message);
      return;
    }
    try {
      const res = await apiFetch<{ authorization_url: string }>("/api/auth/google/start");
      window.location.href = res.authorization_url;
    } catch (err: unknown) {
      setGoogleMsg(err instanceof Error ? err.message : "Google OAuth is not configured on this server.");
    }
  };

  const selectBrand = (id: number) => {
    setActiveBrandId(id);
    if (typeof window !== "undefined") {
      localStorage.setItem("social_hub_brand_id", String(id));
    }
  };

  const activeBrand: HubBrand = brands.find((b) => b.id === activeBrandId) ||
    brands[0] || {
      id: 1,
      slug: "olive-estate",
      name: "Olive Estate",
      tagline: "Your Gateway to Gurgaon Real Estate.",
      logo_url: "",
      primary_color: "#42562e",
      secondary_color: "#d4af37",
      accent_color: "#f5f7f0",
      website: "https://oliveestate.in",
      timezone: "Asia/Kolkata",
      cta_text: "",
      brand_voice: "",
      watermark_text: "OLIVE ESTATE",
      is_archived: false,
      publishing_paused: false,
      require_approval: true,
      created_at: "",
    };

  const handleLogout = async () => {
    await apiFetch("/api/auth/logout", { method: "POST" }).catch(() => {});
    setStoredToken("");
    setUser(null);
  };

  if (!authChecked) {
    return (
      <div className="min-h-screen flex items-center justify-center text-sm text-[var(--text-secondary)]">
        {t("app.init")}
      </div>
    );
  }

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center p-4 bg-[var(--bg-canvas)]">
        <form
          onSubmit={handleLogin}
          className="w-full max-w-md p-6 rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] shadow-xl space-y-4"
        >
          <div className="flex items-center justify-between gap-2">
            <div className="inline-flex items-center gap-1.5 text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-olive-500/15 text-olive-400">
              <ShieldCheck className="w-3.5 h-3.5" /> {t("auth.badge")}
            </div>
            <div className="inline-flex rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] p-0.5 text-[11px]">
              {STUDIO_LANGUAGES.map((l) => (
                <button
                  key={l.id}
                  type="button"
                  onClick={() => setLang(l.id, false)}
                  className={`px-2 py-0.5 rounded-md font-medium transition ${
                    lang === l.id ? "bg-olive-600 text-white" : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {l.shortLabel}
                </button>
              ))}
            </div>
          </div>
          <div className="space-y-1">
            <h1 className="text-xl font-semibold">Social Hub</h1>
            <p className="text-xs text-[var(--text-secondary)]">Multi-Brand Content, Video Studio &amp; Demo Publishing (Olive Estate, GoOlivo &amp; Unlimited Brands)</p>
          </div>
          {loginErr && <div className="p-2.5 rounded-lg bg-red-500/10 text-red-400 text-xs">{loginErr}</div>}
          {googleMsg && (
            <div className="p-2.5 rounded-lg border border-amber-500/35 bg-amber-500/10 text-amber-200 text-xs space-y-1">
              <div className="font-semibold">Google OAuth Setup Required</div>
              <div>{googleMsg}</div>
            </div>
          )}
          <button
            type="button"
            onClick={handleGoogleLogin}
            className="w-full py-2.5 px-3 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] hover:bg-[var(--bg-muted)] text-xs font-semibold flex items-center justify-center gap-2 transition"
          >
            <span>Continue with Google (Official OAuth / Gmail Identity)</span>
          </button>
          <div className="text-[10px] text-[var(--text-secondary)] text-center">
            {googleCfg?.note || "Google Sign-In is for app identity only; never asks for Google password or OTP."}
          </div>
          <div className="border-t border-[var(--border-subtle)] pt-3" />
          <label className="block text-xs">
            {t("auth.email")}
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full mt-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-sm"
            />
          </label>
          <label className="block text-xs">
            {t("auth.password")}
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full mt-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-sm"
            />
          </label>
          <button
            type="submit"
            className="w-full py-2.5 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-semibold text-sm transition"
          >
            {t("auth.signInBtn")}
          </button>
          <div className="pt-2 border-t border-[var(--border-subtle)] text-[11px] text-[var(--text-secondary)] space-y-1">
            <div className="font-medium text-[var(--text-primary)]">{t("auth.quickRole")}</div>
            <div className="flex flex-wrap gap-1.5">
              {[
                { label: "Super Admin", e: "admin@oliveestate.in", p: "OliveStudio@2026" },
                { label: "Content Mgr", e: "content@oliveestate.in", p: "OliveContent@2026" },
                { label: "Reviewer", e: "reviewer@oliveestate.in", p: "OliveReview@2026" },
                { label: "Advisor", e: "advisor@oliveestate.in", p: "OliveAdvisor@2026" },
              ].map((acc) => (
                <button
                  key={acc.label}
                  type="button"
                  onClick={() => {
                    setEmail(acc.e);
                    setPassword(acc.p);
                  }}
                  className="px-2 py-1 rounded bg-[var(--bg-muted)] hover:bg-olive-500/20"
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>
        </form>
      </div>
    );
  }

  const allItems = NAV_GROUPS.flatMap((g) => g.items);

  const renderSidebarContent = (isMobile = false) => (
    <>
      <div className="h-14 px-3 flex items-center justify-between border-b border-[var(--border-subtle)]">
        {(!collapsed || isMobile) && (
          <div className="flex items-center gap-2 min-w-0">
            <div
              className="w-7 h-7 rounded-lg flex items-center justify-center font-bold text-sm text-white shrink-0"
              style={{ backgroundColor: activeBrand.primary_color }}
            >
              {activeBrand.name.slice(0, 1).toUpperCase()}
            </div>
            <div className="truncate">
              <div className="text-xs font-semibold leading-tight">Social Hub</div>
              <div className="text-[10px] text-[var(--text-secondary)] truncate">{activeBrand.name}</div>
            </div>
          </div>
        )}
        {isMobile ? (
          <button onClick={() => setMobileNavOpen(false)} className="p-1.5 rounded-lg hover:bg-[var(--bg-muted)]">
            <X className="w-4 h-4" />
          </button>
        ) : (
          <button
            onClick={() => setCollapsed((c) => !c)}
            className="p-1.5 rounded-lg hover:bg-[var(--bg-muted)] text-[var(--text-secondary)]"
            title={t("shell.toggleSidebar")}
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        )}
      </div>

      {/* Brand Switcher */}
      {(!collapsed || isMobile) && (
        <div className="p-2.5 border-b border-[var(--border-subtle)] space-y-1">
          <div className="text-[10px] uppercase tracking-wider font-semibold text-[var(--text-secondary)]">
            Brand Workspace ({brands.length})
          </div>
          <select
            aria-label="Brand Switcher"
            value={activeBrand.id}
            onChange={(e) => {
              selectBrand(Number(e.target.value));
              if (isMobile) setMobileNavOpen(false);
            }}
            className="w-full px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs font-semibold"
          >
            {brands.map((b) => (
              <option key={b.id} value={b.id}>
                {b.name}
              </option>
            ))}
          </select>
        </div>
      )}

      <nav className="flex-1 overflow-y-auto p-2 space-y-4">
        {NAV_GROUPS.map((grp) => (
          <div key={grp.group} className="space-y-0.5">
            {(!collapsed || isMobile) && (
              <div className="px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-[var(--text-secondary)]">
                {grp.group === "Social Hub" ? "Social Hub" : t(`nav.group.${grp.group}`)}
              </div>
            )}
            {grp.items.map((item) => {
              const Icon = item.icon;
              const isActive = active === item.id;
              const labelText = item.hubOnly ? item.label : t(`nav.${item.id}`);
              return (
                <button
                  key={item.id}
                  onClick={() => {
                    setActive(item.id);
                    if (isMobile) setMobileNavOpen(false);
                  }}
                  title={labelText}
                  className={`w-full flex items-center gap-2.5 px-2.5 py-1.5 rounded-lg text-xs font-medium transition ${
                    isActive
                      ? "bg-olive-600 text-white shadow-sm"
                      : "text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-muted)]"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  {(!collapsed || isMobile) && <span className="truncate">{labelText}</span>}
                </button>
              );
            })}
          </div>
        ))}
      </nav>

      <div className="p-2.5 border-t border-[var(--border-subtle)] text-xs flex items-center justify-between gap-2">
        {(!collapsed || isMobile) && (
          <div className="min-w-0">
            <div className="font-medium truncate">{user.name}</div>
            <div className="text-[10px] text-olive-400 truncate">{user.role}</div>
          </div>
        )}
        <button
          onClick={handleLogout}
          title={t("shell.signOut")}
          className="p-1.5 rounded-lg hover:bg-red-500/15 text-[var(--text-secondary)] hover:text-red-400"
        >
          <LogOut className="w-4 h-4" />
        </button>
      </div>
    </>
  );

  return (
    <div className="min-h-screen flex bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden md:flex ${
          collapsed ? "w-16" : "w-60"
        } h-screen sticky top-0 shrink-0 border-r border-[var(--border-subtle)] bg-[var(--bg-panel)] flex-col transition-all duration-200`}
      >
        {renderSidebarContent(false)}
      </aside>

      {/* Mobile Drawer */}
      {mobileNavOpen && (
        <div className="fixed inset-0 z-50 md:hidden bg-black/60 flex" onClick={() => setMobileNavOpen(false)}>
          <aside
            className="w-72 h-full bg-[var(--bg-panel)] border-r border-[var(--border-subtle)] flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            {renderSidebarContent(true)}
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="min-h-14 px-3 sm:px-4 py-2 border-b border-[var(--border-subtle)] bg-[var(--bg-panel)] flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setMobileNavOpen(true)}
              className="md:hidden p-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)]"
              aria-label="Open menu"
            >
              <Menu className="w-4 h-4" />
            </button>
            <button
              onClick={() => setCmdOpen(true)}
              className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs text-[var(--text-secondary)] flex items-center gap-2 hover:border-olive-500/50"
            >
              <Search className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">{t("shell.searchPlaceholder")}</span>
              <kbd className="hidden sm:inline px-1.5 py-0.5 rounded bg-[var(--bg-muted)] text-[10px] font-mono">Ctrl+K</kbd>
            </button>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-500/15 border border-amber-500/35 text-amber-300 text-[11px] font-semibold">
              {hubMode.mode === "demo" ? "Demo Mode — Local Only (Not Published)" : "Live Mode"}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <div
              role="group"
              aria-label="Studio Language Switcher"
              className="hidden lg:inline-flex items-center rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] p-0.5 text-xs"
            >
              {STUDIO_LANGUAGES.map((l) => (
                <button
                  key={l.id}
                  type="button"
                  onClick={() => setLang(l.id)}
                  className={`px-2 py-1 rounded-md font-medium transition ${
                    lang === l.id
                      ? "bg-olive-600 text-white shadow-sm"
                      : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
                  }`}
                >
                  {l.label}
                </button>
              ))}
            </div>
            <button
              onClick={() => setAssistantOpen((v) => !v)}
              className="px-2.5 py-1.5 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-xs font-medium flex items-center gap-1.5 shadow-sm"
            >
              <Bot className="w-3.5 h-3.5 text-gold-400" />
              <span className="hidden sm:inline">{t("shell.aiAssistantBtn")}</span>
            </button>
            <span className="hidden xl:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/25 text-emerald-400 text-[11px] font-medium">
              <ShieldCheck className="w-3.5 h-3.5" /> {t("shell.zeroCostBadge")}
            </span>
            <button
              onClick={() => setDark((d) => !d)}
              className="p-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)]"
              title={t("shell.toggleTheme")}
            >
              {dark ? <Sun className="w-4 h-4 text-gold-400" /> : <Moon className="w-4 h-4" />}
            </button>
          </div>
        </header>

        <main key={activeBrand.id} className="flex-1 p-4 sm:p-5 overflow-y-auto">
          {oauthBanner && (
            <div className="mb-4 p-3 rounded-xl border border-emerald-500/40 bg-emerald-500/10 text-xs text-emerald-200 flex items-center justify-between gap-2">
              <span>{oauthBanner}</span>
              <button onClick={() => setOauthBanner("")} className="px-2 py-0.5 rounded bg-black/30">Dismiss</button>
            </div>
          )}
          {active === "dashboard" && <HubDashboardView brand={activeBrand} onNavigate={setActive} />}
          {active === "hub-calendar" && <HubCalendarAndApprovalsView brand={activeBrand} mode="calendar" onBrandUpdated={loadBrands} />}
          {active === "hub-composer" && <HubComposerView brand={activeBrand} onNavigate={setActive} />}
          {active === "hub-video-studio" && <HubVideoStudioView brand={activeBrand} onNavigate={setActive} />}
          {active === "hub-media-library" && <HubMediaLibraryView brand={activeBrand} onNavigate={setActive} />}
          {active === "hub-approvals" && <HubCalendarAndApprovalsView brand={activeBrand} mode="approvals" onBrandUpdated={loadBrands} />}
          {active === "hub-inbox" && <HubInboxView brand={activeBrand} />}
          {active === "hub-analytics" && <HubAnalyticsView brand={activeBrand} />}
          {active === "hub-campaigns" && <HubCampaignsView brand={activeBrand} />}
          {active === "hub-social-accounts" && <HubSocialAccountsView brand={activeBrand} />}
          {active === "hub-brand-settings" && (
            <HubBrandSettingsView brand={activeBrand} onBrandsChanged={loadBrands} onSelectBrand={selectBrand} />
          )}
          {active === "hub-team" && <HubTeamView brand={activeBrand} />}
          {active === "hub-audit" && <HubAuditLogView brand={activeBrand} />}

          {active === "projects" && <ProjectsView />}
          {active === "film-studio" && <FilmStudioView />}
          {active === "video-editor" && <VideoEditorView />}
          {active === "image-studio" && <ImageStudioView />}
          {active === "graphic-designer" && <GraphicDesignerView />}
          {active === "voice-studio" && <VoiceStudioView />}
          {active === "avatar-studio" && <AvatarStudioView />}
          {active === "property-studio" && <PropertyStudioView />}
          {active === "media-library" && <MediaLibraryView />}
          {active === "brand-kit" && <BrandKitView />}
          {active === "ai-automation" && <AutomationView />}
          {active === "social-planner" && <SocialPlannerView />}
          {active === "analytics" && <AnalyticsView />}
          {active === "gpu-manager" && <GPUManagerView />}
          {active === "model-manager" && <ModelManagerView />}
          {active === "ai-gateway" && <UniversalGatewayView />}
          {active === "integrations" && <IntegrationsView />}
          {active === "team-management" && <TeamManagementView />}
          {active === "settings" && <SettingsView />}
          {active === "dashboard" && (
            <div className="mt-6 pt-4 border-t border-[var(--border-subtle)]">
              <DashboardView onNavigate={setActive} />
            </div>
          )}
        </main>
      </div>

      {/* Global AI Assistant Drawer */}
      <AssistantPanel
        open={assistantOpen}
        onClose={() => setAssistantOpen(false)}
        activeModule={active}
      />

      {/* Command Palette */}
      {cmdOpen && (
        <div
          className="fixed inset-0 z-50 bg-black/60 flex items-start justify-center pt-24 p-4"
          onClick={() => setCmdOpen(false)}
        >
          <div
            className="w-full max-w-md rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] shadow-2xl overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <input
              autoFocus
              value={cmdQuery}
              onChange={(e) => setCmdQuery(e.target.value)}
              placeholder="Jump to Social Hub or Studio module..."
              className="w-full px-4 py-3 border-b border-[var(--border-subtle)] bg-transparent text-sm outline-none"
            />
            <div className="max-h-72 overflow-y-auto p-1.5">
              {allItems
                .filter((i) => {
                  const lbl = i.hubOnly ? i.label.toLowerCase() : t(`nav.${i.id}`).toLowerCase();
                  return lbl.includes(cmdQuery.toLowerCase()) || i.label.toLowerCase().includes(cmdQuery.toLowerCase());
                })
                .map((i) => {
                  const Icon = i.icon;
                  return (
                    <button
                      key={i.id}
                      onClick={() => {
                        setActive(i.id);
                        setCmdOpen(false);
                        setCmdQuery("");
                      }}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs hover:bg-olive-600 hover:text-white text-left"
                    >
                      <Icon className="w-4 h-4" />
                      <span>{i.hubOnly ? i.label : t(`nav.${i.id}`)}</span>
                    </button>
                  );
                })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
