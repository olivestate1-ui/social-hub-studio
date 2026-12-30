"use client";

import React, { useEffect, useState } from "react";
import {
  Activity,
  BarChart3,
  Building2,
  CheckCircle2,
  Cpu,
  FolderKanban,
  HardDrive,
  Plus,
  ShieldCheck,
  Sparkles,
  Video,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";
import type { HardwareTelemetry, ModuleId, SocialPost } from "@/lib/types";

interface DashboardSummary {
  zero_cost_policy: { spending_limit_inr: number; billing_enabled: boolean };
  hardware: HardwareTelemetry;
  counts: {
    properties: number;
    media_assets: number;
    projects: number;
    models_commercial: number;
    workflows: number;
    social_posts: number;
    pending_approvals: number;
    gpu_jobs: number;
  };
  gpu_summary: {
    local_cpu_ready: boolean;
    connected_cloud_gpus: string[];
    total_providers_tracked: number;
  };
}

interface ProjectRow {
  id: number;
  name: string;
  module: string;
  description: string;
  status: string;
  updated_at: string;
}

export function DashboardView({ onNavigate }: { onNavigate: (id: ModuleId) => void }) {
  const { t } = useLanguage();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<DashboardSummary>("/api/dashboard/summary")
      .then(setSummary)
      .catch((e) => setError(e.message));
  }, []);

  if (error) {
    return <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-sm text-red-400">{error}</div>;
  }

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <div className="rounded-2xl border border-olive-500/25 bg-gradient-to-br from-olive-900/90 via-olive-950 to-[#0f140c] p-6 text-white shadow-lg">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1.5">
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-gold-500/15 border border-gold-500/30 text-gold-400 text-xs font-medium">
              <ShieldCheck className="w-3.5 h-3.5" />
              {t("dash.heroBadge")}
            </div>
            <h1 className="text-2xl font-semibold tracking-tight">{t("app.title")}</h1>
            <p className="text-sm text-olive-200/90 max-w-2xl">
              {t("dash.heroDesc")}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => onNavigate("property-studio")}
              className="px-4 py-2 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold text-sm transition flex items-center gap-2"
            >
              <Building2 className="w-4 h-4" />
              {t("dash.openPropertyStudio")}
            </button>
            <button
              onClick={() => onNavigate("video-editor")}
              className="px-4 py-2 rounded-lg bg-white/10 hover:bg-white/20 text-white font-medium text-sm transition flex items-center gap-2"
            >
              <Video className="w-4 h-4" />
              {t("dash.openVideoEditor")}
            </button>
          </div>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          {
            label: t("dash.kpi.properties"),
            value: summary?.counts.properties ?? "—",
            sub: t("dash.kpi.propertiesSub"),
            icon: Building2,
            target: "property-studio" as ModuleId,
          },
          {
            label: t("dash.kpi.media"),
            value: summary?.counts.media_assets ?? "—",
            sub: t("dash.kpi.mediaSub"),
            icon: FolderKanban,
            target: "media-library" as ModuleId,
          },
          {
            label: t("dash.kpi.models"),
            value: summary?.counts.models_commercial ?? "—",
            sub: t("dash.kpi.modelsSub"),
            icon: Sparkles,
            target: "model-manager" as ModuleId,
          },
          {
            label: t("dash.kpi.approvals"),
            value: summary?.counts.pending_approvals ?? "—",
            sub: t("dash.kpi.approvalsSub"),
            icon: CheckCircle2,
            target: "social-planner" as ModuleId,
          },
        ].map((kpi) => (
          <button
            key={kpi.label}
            onClick={() => onNavigate(kpi.target)}
            className="text-left p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:border-olive-500/50 transition group"
          >
            <div className="flex items-center justify-between text-xs text-[var(--text-secondary)]">
              <span>{kpi.label}</span>
              <kpi.icon className="w-4 h-4 text-olive-500 group-hover:scale-110 transition" />
            </div>
            <div className="mt-2 text-2xl font-semibold tracking-tight">{kpi.value}</div>
            <div className="mt-1 text-xs text-[var(--text-secondary)]">{kpi.sub}</div>
          </button>
        ))}
      </div>

      {/* Hardware & Quick Modules */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <Cpu className="w-4 h-4 text-olive-500" /> {t("dash.computeTitle")}
            </h2>
            <span className="px-2 py-0.5 text-[11px] rounded-full bg-emerald-500/15 text-emerald-400 font-medium">
              {t("dash.cpuReady")}
            </span>
          </div>
          {summary ? (
            <div className="space-y-2 text-xs text-[var(--text-secondary)]">
              <div className="flex justify-between">
                <span>{t("dash.processor")}</span>
                <span className="font-medium text-[var(--text-primary)] truncate max-w-[190px]">
                  {summary.hardware.processor}
                </span>
              </div>
              <div className="flex justify-between">
                <span>{t("dash.cpuLoad")}</span>
                <span className="font-medium text-[var(--text-primary)]">
                  {summary.hardware.cpu_usage_pct}% ({summary.hardware.cpu_cores_logical}T)
                </span>
              </div>
              <div className="flex justify-between">
                <span>{t("dash.ramAvail")}</span>
                <span className="font-medium text-[var(--text-primary)]">
                  {summary.hardware.ram_available_gb} / {summary.hardware.ram_total_gb} GB
                </span>
              </div>
              <div className="flex justify-between">
                <span>{t("dash.ffmpeg")}</span>
                <span className="font-medium text-emerald-400">
                  {summary.hardware.ffmpeg_available ? t("dash.operational") : t("dash.missing")}
                </span>
              </div>
              <div className="flex justify-between">
                <span>{t("dash.cloudGpus")}</span>
                <span className="font-medium text-[var(--text-primary)]">
                  {summary.gpu_summary.connected_cloud_gpus.length > 0
                    ? summary.gpu_summary.connected_cloud_gpus.join(", ")
                    : t("dash.noCloudGpu")}
                </span>
              </div>
            </div>
          ) : (
            <div className="text-xs text-[var(--text-secondary)]">{t("dash.readingTelemetry")}</div>
          )}
        </div>

        <div className="lg:col-span-2 p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
          <h2 className="text-sm font-semibold flex items-center gap-2">
            <Activity className="w-4 h-4 text-olive-500" /> {t("dash.quickLaunch")}
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
            {[
              { id: "property-studio" as ModuleId, title: t("dash.ql.propReel"), desc: t("dash.ql.propReelDesc") },
              { id: "graphic-designer" as ModuleId, title: t("dash.ql.poster"), desc: t("dash.ql.posterDesc") },
              { id: "voice-studio" as ModuleId, title: t("dash.ql.voice"), desc: t("dash.ql.voiceDesc") },
              { id: "video-editor" as ModuleId, title: t("dash.ql.editor"), desc: t("dash.ql.editorDesc") },
              { id: "ai-automation" as ModuleId, title: t("dash.ql.auto"), desc: t("dash.ql.autoDesc") },
              { id: "gpu-manager" as ModuleId, title: t("dash.ql.gpu"), desc: t("dash.ql.gpuDesc") },
            ].map((item) => (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                className="p-3 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)]/60 hover:border-olive-500/60 text-left transition"
              >
                <div className="text-xs font-semibold">{item.title}</div>
                <div className="text-[11px] text-[var(--text-secondary)] mt-0.5">{item.desc}</div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export function ProjectsView() {
  const { t } = useLanguage();
  const [projects, setProjects] = useState<ProjectRow[]>([]);
  const [name, setName] = useState("");
  const [module, setModule] = useState("property-studio");
  const [desc, setDesc] = useState("");
  const [msg, setMsg] = useState("");

  const load = () => {
    apiFetch<{ projects: ProjectRow[] }>("/api/projects").then((d) => setProjects(d.projects));
  };

  useEffect(() => {
    load();
  }, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    await apiFetch("/api/projects", {
      method: "POST",
      body: JSON.stringify({ name, module, description: desc }),
    });
    setName("");
    setDesc("");
    setMsg(t("proj.createdMsg"));
    load();
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold">{t("proj.title")}</h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("proj.sub")}
          </p>
        </div>
      </div>

      <form
        onSubmit={create}
        className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] grid grid-cols-1 md:grid-cols-4 gap-3"
      >
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder={t("proj.namePlaceholder")}
          className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-sm"
        />
        <select
          value={module}
          onChange={(e) => setModule(e.target.value)}
          className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-sm"
        >
          <option value="property-studio">{t("nav.property-studio")}</option>
          <option value="video-editor">{t("nav.video-editor")}</option>
          <option value="film-studio">{t("nav.film-studio")}</option>
          <option value="graphic-designer">{t("nav.graphic-designer")}</option>
        </select>
        <input
          value={desc}
          onChange={(e) => setDesc(e.target.value)}
          placeholder={t("proj.descPlaceholder")}
          className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-sm"
        />
        <button
          type="submit"
          className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-sm font-medium flex items-center justify-center gap-1.5"
        >
          <Plus className="w-4 h-4" /> {t("proj.createBtn")}
        </button>
      </form>
      {msg && <div className="text-xs text-emerald-400">{msg}</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {projects.map((p) => (
          <div key={p.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs px-2 py-0.5 rounded bg-olive-500/15 text-olive-400 font-medium">{p.module}</span>
              <span className="text-[11px] text-[var(--text-secondary)] uppercase">{p.status}</span>
            </div>
            <div className="font-semibold text-sm">{p.name}</div>
            <div className="text-xs text-[var(--text-secondary)] line-clamp-2">{p.description || t("proj.noNotes")}</div>
            <div className="text-[11px] text-[var(--text-secondary)] pt-1 border-t border-[var(--border-subtle)]">
              {t("proj.updated")} {new Date(p.updated_at).toLocaleString()}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function AnalyticsView() {
  const { t } = useLanguage();
  const [posts, setPosts] = useState<SocialPost[]>([]);
  const [hw, setHw] = useState<HardwareTelemetry | null>(null);

  useEffect(() => {
    apiFetch<{ posts: SocialPost[] }>("/api/social/posts").then((d) => setPosts(d.posts)).catch(() => {});
    apiFetch<HardwareTelemetry>("/api/hardware").then(setHw).catch(() => {});
  }, []);

  const approvedCount = posts.filter((p) => p.approval_status === "approved").length;
  const pendingCount = posts.filter((p) => p.approval_status === "pending_approval").length;
  const failedCount = posts.filter((p) => p.publish_status === "failed").length;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-olive-500" /> {t("ana.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("ana.sub")}
        </p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
          <div className="text-xs text-[var(--text-secondary)]">{t("ana.totalQueued")}</div>
          <div className="text-2xl font-semibold mt-1">{posts.length}</div>
        </div>
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
          <div className="text-xs text-[var(--text-secondary)]">{t("ana.approved")}</div>
          <div className="text-2xl font-semibold mt-1 text-emerald-400">{approvedCount}</div>
        </div>
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
          <div className="text-xs text-[var(--text-secondary)]">{t("ana.pending")}</div>
          <div className="text-2xl font-semibold mt-1 text-amber-400">{pendingCount}</div>
        </div>
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
          <div className="text-xs text-[var(--text-secondary)]">{t("ana.failed")}</div>
          <div className="text-2xl font-semibold mt-1 text-rose-400">{failedCount}</div>
        </div>
      </div>

      <div className="p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
        <div className="text-sm font-semibold flex items-center gap-2">
          <HardDrive className="w-4 h-4 text-olive-500" /> {t("ana.noticeTitle")}
        </div>
        <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
          {t("ana.noticeBody")}
        </p>
        {hw && (
          <div className="text-xs pt-2 text-[var(--text-secondary)]">
            {t("ana.diskFree")} <span className="font-semibold text-[var(--text-primary)]">{hw.disk_free_gb} GB</span> •{" "}
            {t("ana.totalSpend")} <span className="font-semibold text-emerald-400">₹0.00</span>
          </div>
        )}
      </div>
    </div>
  );
}
