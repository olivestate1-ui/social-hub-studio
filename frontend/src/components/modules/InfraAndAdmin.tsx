"use client";

import React, { useEffect, useState } from "react";
import {
  CheckCircle2,
  Cpu,
  Database,
  Download,
  FolderOpen,
  Palette,
  Plug,
  Server,
  Settings,
  ShieldCheck,
  Users,
} from "lucide-react";
import { API_BASE, apiFetch, mediaFileUrl } from "@/lib/api";
import { STUDIO_LANGUAGES, type StudioLanguage } from "@/lib/i18n";
import { useLanguage } from "@/lib/LanguageContext";
import type { AIModel, BrandKit, GPUJob, GPUProvider, IntegrationItem, MediaAsset } from "@/lib/types";

export function MediaLibraryView() {
  const { t } = useLanguage();
  const [assets, setAssets] = useState<MediaAsset[]>([]);
  const [filter, setFilter] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [previewAsset, setPreviewAsset] = useState<MediaAsset | null>(null);
  const [uploading, setUploading] = useState(false);

  const loadAssets = () => {
    apiFetch<{ assets: MediaAsset[] }>(
      `/api/media?media_type=${filter}&category=${categoryFilter}&limit=80`
    ).then((d) => setAssets(d.assets));
  };

  useEffect(() => {
    loadAssets();
  }, [filter, categoryFilter]);

  const handleUpload = async (file: File | undefined) => {
    if (!file) return;
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("category", "property");
      await apiFetch("/api/media/upload", { method: "POST", body: fd });
      loadAssets();
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <FolderOpen className="w-5 h-5 text-olive-500" /> {t("media.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("media.sub")}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <label className="px-3 py-1.5 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-xs font-medium cursor-pointer">
            {uploading ? t("media.uploading") : t("media.uploadBtn")}
            <input
              type="file"
              accept="image/*,video/*,audio/*"
              onChange={(e) => handleUpload(e.target.files?.[0])}
              className="hidden"
            />
          </label>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs"
          >
            <option value="">{t("media.allCats")}</option>
            <option value="property">Original Property</option>
            <option value="render">Rendered Reels / Edits</option>
            <option value="poster">Olive Posters</option>
            <option value="voiceover">Voice-Overs</option>
            <option value="virtual_staging">Virtual Staging</option>
          </select>
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs"
          >
            <option value="">{t("media.allTypes")}</option>
            <option value="image">Images & Posters</option>
            <option value="video">Videos & Reels</option>
            <option value="audio">Voice-Overs & Audio</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {assets.map((a) => (
          <div
            key={a.id}
            onClick={() => setPreviewAsset(a)}
            className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] overflow-hidden text-xs cursor-pointer hover:border-olive-500/60 transition"
          >
            <div className="h-32 bg-black/25 flex items-center justify-center overflow-hidden">
              {a.media_type === "image" ? (
                <img src={mediaFileUrl(a.id)} alt={a.title} className="w-full h-full object-cover" />
              ) : a.media_type === "video" ? (
                <video src={mediaFileUrl(a.id)} className="w-full h-full object-cover" />
              ) : (
                <span className="text-[11px] text-olive-400 font-mono">AUDIO #{a.id}</span>
              )}
            </div>
            <div className="p-2.5 space-y-1">
              <div className="font-medium truncate">{a.title}</div>
              <div className="text-[10px] text-[var(--text-secondary)] flex justify-between">
                <span>{a.category}</span>
                <span>{Math.round(a.file_size_bytes / 1024)} KB</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {previewAsset && (
        <div
          className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4"
          onClick={() => setPreviewAsset(null)}
        >
          <div
            className="max-w-2xl w-full rounded-2xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] p-4 space-y-3 text-xs"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <div className="font-semibold text-sm truncate">{previewAsset.title}</div>
              <button onClick={() => setPreviewAsset(null)} className="px-2 py-1 rounded bg-[var(--bg-muted)]">
                {t("common.close")}
              </button>
            </div>
            {previewAsset.media_type === "image" ? (
              <img src={mediaFileUrl(previewAsset.id)} alt={previewAsset.title} className="w-full max-h-[65vh] object-contain rounded-lg bg-black/20" />
            ) : previewAsset.media_type === "video" ? (
              <video src={mediaFileUrl(previewAsset.id)} controls className="w-full max-h-[65vh] rounded-lg bg-black" />
            ) : (
              <audio src={mediaFileUrl(previewAsset.id)} controls className="w-full" />
            )}
            <div className="flex justify-between text-[var(--text-secondary)]">
              <span>Category: {previewAsset.category} • Asset #{previewAsset.id}</span>
              <a href={mediaFileUrl(previewAsset.id)} download className="text-olive-400 hover:underline">
                {t("media.downloadOriginal")}
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export function BrandKitView() {
  const { t } = useLanguage();
  const [kits, setKits] = useState<BrandKit[]>([]);
  const [msg, setMsg] = useState("");

  const load = () => apiFetch<{ brand_kits: BrandKit[] }>("/api/brand-kits").then((d) => setKits(d.brand_kits));
  useEffect(() => {
    load();
  }, []);

  const saveKit = async (kit: BrandKit) => {
    await apiFetch(`/api/brand-kits/${kit.id}`, {
      method: "PATCH",
      body: JSON.stringify(kit),
    });
    setMsg(t("brand.savedMsg", { name: kit.name }));
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Palette className="w-5 h-5 text-olive-500" /> {t("brand.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("brand.sub")}
        </p>
      </div>
      {msg && <div className="text-xs text-emerald-400">{msg}</div>}
      {kits.map((kit, idx) => (
        <div key={kit.id} className="p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <label>
              {t("brand.nameLabel")}
              <input
                value={kit.name}
                onChange={(e) =>
                  setKits((all) => all.map((k, i) => (i === idx ? { ...k, name: e.target.value } : k)))
                }
                className="w-full mt-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              />
            </label>
            <label>
              {t("brand.taglineLabel")}
              <input
                value={kit.tagline}
                onChange={(e) =>
                  setKits((all) => all.map((k, i) => (i === idx ? { ...k, tagline: e.target.value } : k)))
                }
                className="w-full mt-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              />
            </label>
            <label>
              {t("brand.watermarkLabel")}
              <input
                value={kit.watermark_text}
                onChange={(e) =>
                  setKits((all) => all.map((k, i) => (i === idx ? { ...k, watermark_text: e.target.value } : k)))
                }
                className="w-full mt-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              />
            </label>
            <label>
              {t("brand.websiteLabel")}
              <input
                value={kit.website}
                onChange={(e) =>
                  setKits((all) => all.map((k, i) => (i === idx ? { ...k, website: e.target.value } : k)))
                }
                className="w-full mt-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              />
            </label>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <span className="w-6 h-6 rounded border" style={{ backgroundColor: kit.primary_color }} />
              <span>Primary {kit.primary_color}</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-6 h-6 rounded border" style={{ backgroundColor: kit.secondary_color }} />
              <span>Gold {kit.secondary_color}</span>
            </div>
            <button
              onClick={() => saveKit(kit)}
              className="ml-auto px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium"
            >
              {t("brand.saveBtn")}
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

export function GPUManagerView() {
  const { t } = useLanguage();
  const [providers, setProviders] = useState<GPUProvider[]>([]);
  const [jobs, setJobs] = useState<GPUJob[]>([]);
  const [tokenInputs, setTokenInputs] = useState<Record<string, string>>({});

  const load = () => {
    apiFetch<{ providers: GPUProvider[] }>("/api/gpu/providers").then((d) => setProviders(d.providers));
    apiFetch<{ jobs: GPUJob[] }>("/api/gpu/jobs").then((d) => setJobs(d.jobs));
  };

  useEffect(() => {
    load();
  }, []);

  const saveToken = async (slug: string) => {
    await apiFetch(`/api/gpu/providers/${slug}/configure`, {
      method: "POST",
      body: JSON.stringify({ token: tokenInputs[slug] || "" }),
    });
    load();
  };

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Cpu className="w-5 h-5 text-olive-500" /> {t("gpu.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("gpu.sub")}
        </p>
      </div>
      <div className="p-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-xs text-emerald-300 flex items-center gap-2">
        <ShieldCheck className="w-4 h-4 shrink-0" />
        {t("gpu.availableBanner")}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {providers.map((p) => (
          <div key={p.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-sm">{p.name}</span>
              <span
                className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                  p.status === "Available"
                    ? "bg-emerald-500/15 text-emerald-400"
                    : p.status === "Not Eligible"
                    ? "bg-red-500/15 text-red-400"
                    : "bg-amber-500/15 text-amber-400"
                }`}
              >
                {p.status}
              </span>
            </div>
            <div className="text-[var(--text-secondary)]">{p.gpu_model} • {p.vram_gb} GB VRAM</div>
            <div className="text-[11px]">Quota: {p.quota_label}</div>
            <div className="text-[11px] text-[var(--text-secondary)]">{p.notes}</div>
            {!p.requires_card && p.automation_mode !== "local" && p.status !== "Not Eligible" && (
              <div className="flex gap-2 pt-1">
                <input
                  type="password"
                  placeholder={p.has_token ? `Saved (${p.masked_token})` : "Paste free API token (Fernet encrypted)"}
                  value={tokenInputs[p.slug] || ""}
                  onChange={(e) => setTokenInputs((t) => ({ ...t, [p.slug]: e.target.value }))}
                  className="flex-1 px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                />
                <button
                  onClick={() => saveToken(p.slug)}
                  className="px-3 py-1.5 rounded bg-olive-600 hover:bg-olive-500 text-white"
                >
                  {t("common.save")}
                </button>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
        <div className="font-semibold text-sm">{t("gpu.queueTitle", { count: jobs.length })}</div>
        {jobs.length === 0 ? (
          <div className="text-[var(--text-secondary)]">{t("gpu.queueEmpty")}</div>
        ) : (
          jobs.map((j) => (
            <div key={j.id} className="p-2.5 rounded-lg bg-[var(--bg-muted)] flex flex-wrap items-center justify-between gap-2">
              <div>
                <span className="font-mono font-semibold">{j.job_key}</span> • {j.model_id} → {j.provider_slug}
                <div className="text-[11px] text-[var(--text-secondary)]">{j.error_message || "Ready"}</div>
              </div>
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 uppercase text-[10px]">{j.status}</span>
                {j.has_notebook && (
                  <a
                    href={`${API_BASE}/api/gpu/jobs/${j.id}/notebook`}
                    className="px-2.5 py-1 rounded bg-gold-500 text-olive-950 font-semibold inline-flex items-center gap-1"
                  >
                    <Download className="w-3 h-3" /> .ipynb
                  </a>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export function ModelManagerView() {
  const { t } = useLanguage();
  const [models, setModels] = useState<AIModel[]>([]);
  useEffect(() => {
    apiFetch<{ models: AIModel[] }>("/api/models").then((d) => setModels(d.models));
  }, []);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Server className="w-5 h-5 text-olive-500" /> {t("model.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("model.sub")}
        </p>
      </div>

      <div className="overflow-x-auto rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
        <table className="w-full text-left text-xs">
          <thead className="bg-[var(--bg-muted)] text-[var(--text-secondary)]">
            <tr>
              <th className="p-3">{t("model.colModel")}</th>
              <th className="p-3">{t("model.colCat")}</th>
              <th className="p-3">{t("model.colLic")}</th>
              <th className="p-3">{t("model.colVram")}</th>
              <th className="p-3">{t("model.colNotes")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--border-subtle)]">
            {models.map((m) => (
              <tr key={m.id}>
                <td className="p-3 font-medium">
                  <div>{m.name}</div>
                  <div className="text-[10px] font-mono text-[var(--text-secondary)]">{m.repo_id}</div>
                </td>
                <td className="p-3">{m.category}</td>
                <td className="p-3">
                  <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400 font-medium">
                    {m.license_name}
                  </span>
                </td>
                <td className="p-3">
                  {m.min_vram_gb} GB {m.cpu_compatible ? "• CPU OK" : "• GPU Only"}
                </td>
                <td className="p-3 text-[var(--text-secondary)] max-w-xs">{m.commercial_notes}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function IntegrationsView() {
  const { t } = useLanguage();
  const [items, setItems] = useState<IntegrationItem[]>([]);
  const [creds, setCreds] = useState<Record<string, string>>({});
  const [testMsg, setTestMsg] = useState<Record<string, string>>({});
  const [brokerJson, setBrokerJson] = useState(
    JSON.stringify(
      [
        {
          external_id: "BIQ-1042",
          title: "3 BHK Builder Floor in Sector 50 Nirvana",
          sector: "Sector 50",
          society: "Nirvana Country",
          bhk: "3 BHK",
          price_display: "₹62,000 / month",
          confidential_owner_contact: "Private Owner Phone (Masked)",
        },
      ],
      null,
      2
    )
  );
  const [brokerMsg, setBrokerMsg] = useState("");

  const load = () => apiFetch<{ integrations: IntegrationItem[] }>("/api/integrations").then((d) => setItems(d.integrations));
  useEffect(() => {
    load();
  }, []);

  const importBrokerIQ = async () => {
    setBrokerMsg("");
    try {
      const parsed = JSON.parse(brokerJson);
      const res = await apiFetch<{ imported: number; updated: number }>("/api/integrations/brokeriq/import", {
        method: "POST",
        body: JSON.stringify(parsed),
      });
      setBrokerMsg(t("int.msgBrokerSynced", { imported: res.imported, updated: res.updated }));
    } catch (e: unknown) {
      setBrokerMsg(e instanceof Error ? e.message : t("int.msgInvalidJson"));
    }
  };

  const save = async (slug: string) => {
    await apiFetch(`/api/integrations/${slug}/configure`, {
      method: "POST",
      body: JSON.stringify({ credential: creds[slug] || "" }),
    });
    load();
  };

  const test = async (slug: string) => {
    const res = await apiFetch<{ ok: boolean; status: string; detail: string }>(`/api/integrations/${slug}/test`, {
      method: "POST",
    });
    setTestMsg((m) => ({ ...m, [slug]: res.detail }));
    load();
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Plug className="w-5 h-5 text-olive-500" /> {t("int.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("int.sub")}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {items.map((it) => (
          <div key={it.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-sm">{it.name}</span>
              <span
                className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                  it.status === "Connected"
                    ? "bg-emerald-500/15 text-emerald-400"
                    : it.status === "Not Eligible"
                    ? "bg-red-500/15 text-red-400"
                    : "bg-amber-500/15 text-amber-400"
                }`}
              >
                {it.status}
              </span>
            </div>
            <p className="text-[var(--text-secondary)]">{it.free_tier_notes}</p>
            {it.status !== "Not Eligible" && (
              <div className="flex gap-2 pt-1">
                <input
                  type="password"
                  placeholder={it.has_credentials ? "Credentials encrypted & saved" : "API Token / Endpoint key"}
                  value={creds[it.slug] || ""}
                  onChange={(e) => setCreds((c) => ({ ...c, [it.slug]: e.target.value }))}
                  className="flex-1 px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                />
                <button onClick={() => save(it.slug)} className="px-3 py-1.5 rounded bg-olive-600 text-white">
                  {t("common.save")}
                </button>
                <button
                  onClick={() => test(it.slug)}
                  className="px-3 py-1.5 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)]"
                >
                  {t("common.test")}
                </button>
              </div>
            )}
            {(testMsg[it.slug] || it.last_error) && (
              <div className="text-[11px] text-amber-300">{testMsg[it.slug] || it.last_error}</div>
            )}
          </div>
        ))}
      </div>

      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
        <div className="font-semibold text-sm">{t("int.brokerTitle")}</div>
        <p className="text-[var(--text-secondary)]">
          Paste authorized BrokerIQ listing records to sync verified details into Property Studio while masking owner contact details.
        </p>
        <textarea
          rows={5}
          value={brokerJson}
          onChange={(e) => setBrokerJson(e.target.value)}
          className="w-full p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] font-mono text-[11px]"
        />
        <div className="flex items-center gap-3">
          <button
            onClick={importBrokerIQ}
            className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium"
          >
            {t("int.brokerBtn")}
          </button>
          {brokerMsg && <span className="text-emerald-400">{brokerMsg}</span>}
        </div>
      </div>
    </div>
  );
}

export function TeamManagementView() {
  const { t } = useLanguage();
  const [users, setUsers] = useState<Array<{ id: number; name: string; email: string; role: string; is_active: boolean }>>([]);
  const [logs, setLogs] = useState<Array<{ id: number; user_email: string; action: string; resource_type: string; created_at: string }>>([]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("Property Advisor");
  const [msg, setMsg] = useState("");

  const load = () => {
    apiFetch<{ users: typeof users }>("/api/team/users").then((d) => setUsers(d.users)).catch(() => {});
    apiFetch<{ logs: typeof logs }>("/api/audit-logs?limit=25").then((d) => setLogs(d.logs)).catch(() => {});
  };

  useEffect(() => {
    load();
  }, []);

  const createUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    try {
      await apiFetch("/api/team/users", {
        method: "POST",
        body: JSON.stringify({ name, email, password, role }),
      });
      setName("");
      setEmail("");
      setPassword("");
      setMsg(t("team.msgCreated"));
      load();
    } catch (err: unknown) {
      setMsg(err instanceof Error ? err.message : t("team.msgCreateErr"));
    }
  };

  const updateRole = async (userId: number, newRole: string) => {
    await apiFetch(`/api/team/users/${userId}`, {
      method: "PATCH",
      body: JSON.stringify({ role: newRole }),
    });
    setMsg(t("team.msgRoleUpdated"));
    load();
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Users className="w-5 h-5 text-olive-500" /> {t("team.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("team.sub")}
        </p>
      </div>

      <form
        onSubmit={createUser}
        className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] grid grid-cols-1 md:grid-cols-5 gap-2 text-xs"
      >
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder={t("team.namePh")}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        />
        <input
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder={t("team.emailPh")}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder={t("team.passPh")}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        />
        <select
          value={role}
          onChange={(e) => setRole(e.target.value)}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        >
          <option>Super Admin</option>
          <option>Admin</option>
          <option>Content Manager</option>
          <option>Video Editor</option>
          <option>Property Advisor</option>
          <option>Reviewer</option>
          <option>Viewer</option>
        </select>
        <button type="submit" className="px-3 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium">
          {t("team.addBtn")}
        </button>
      </form>
      {msg && <div className="text-xs text-emerald-400">{msg}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
          <div className="font-semibold text-sm">{t("team.accounts")}</div>
          {users.map((u) => (
            <div key={u.id} className="p-2.5 rounded-lg bg-[var(--bg-muted)] flex items-center justify-between gap-2">
              <div className="min-w-0">
                <div className="font-medium truncate">{u.name}</div>
                <div className="text-[11px] text-[var(--text-secondary)] truncate">{u.email}</div>
              </div>
              <select
                value={u.role}
                onChange={(e) => updateRole(u.id, e.target.value)}
                className="px-2 py-1 rounded bg-olive-500/15 text-olive-400 font-medium border border-olive-500/30"
              >
                <option>Super Admin</option>
                <option>Admin</option>
                <option>Content Manager</option>
                <option>Video Editor</option>
                <option>Property Advisor</option>
                <option>Reviewer</option>
                <option>Viewer</option>
              </select>
            </div>
          ))}
        </div>

        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
          <div className="font-semibold text-sm">{t("team.logs")}</div>
          {logs.length === 0 ? (
            <div className="text-[var(--text-secondary)]">{t("team.auditEmpty")}</div>
          ) : (
            logs.map((l) => (
              <div key={l.id} className="p-2 rounded border border-[var(--border-subtle)] flex justify-between">
                <span>
                  <strong>{l.action}</strong> ({l.resource_type}) — {l.user_email}
                </span>
                <span className="text-[var(--text-secondary)]">{new Date(l.created_at).toLocaleTimeString()}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export function SettingsView() {
  const { lang, setLang, t } = useLanguage();
  const [backupMsg, setBackupMsg] = useState("");
  const [prefMsg, setPrefMsg] = useState("");
  const [backups, setBackups] = useState<Array<{ filename: string; size_bytes: number; modified_at: string }>>([]);
  const [devLogs, setDevLogs] = useState<Array<{ id: number; category: string; title: string; status: string; created_at: string }>>([]);
  const [prefs, setPrefs] = useState({
    executionMode: "cpu-first",
    defaultVideoModel: "opencv-ffmpeg-cpu",
    defaultImageModel: "flux.1-schnell",
    defaultVoiceEngine: "edge-tts",
    defaultScriptEngine: "olive-verified-template",
    defaultResolution: "720p",
    realityLockThreshold: 0.72,
  });

  const loadSettings = () => {
    apiFetch<{ entries: typeof devLogs }>("/api/dev-logs").then((d) => setDevLogs(d.entries)).catch(() => {});
    apiFetch<{ backups: typeof backups }>("/api/system/backups").then((d) => setBackups(d.backups)).catch(() => {});
    if (typeof window !== "undefined") {
      const saved = localStorage.getItem("olive_studio_prefs");
      if (saved) {
        try {
          setPrefs((p) => ({ ...p, ...JSON.parse(saved) }));
        } catch {
          // ignore
        }
      }
    }
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const savePrefs = () => {
    if (typeof window !== "undefined") {
      localStorage.setItem("olive_studio_prefs", JSON.stringify(prefs));
    }
    setPrefMsg(t("set.savedMsg"));
  };

  const createBackup = async () => {
    const res = await apiFetch<{ backup_file: string; size_bytes: number }>("/api/system/backup", { method: "POST" });
    setBackupMsg(t("set.msgBackupCreated", { file: res.backup_file, kb: Math.round(res.size_bytes / 1024) }));
    loadSettings();
  };

  const restoreBackup = async (filename: string) => {
    await apiFetch("/api/system/restore", { method: "POST", body: JSON.stringify({ filename }) });
    setBackupMsg(t("set.msgRestored", { file: filename }));
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Settings className="w-5 h-5 text-olive-500" /> {t("set.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("set.sub")}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Default AI Models & Execution Mode */}
        <div className="p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="flex items-center justify-between">
            <div className="font-semibold text-sm flex items-center gap-2">
              <Cpu className="w-4 h-4 text-olive-500" /> {t("set.modelsCard")}
            </div>
            <span className="px-2 py-0.5 rounded bg-olive-500/15 text-olive-400 font-medium">
              {prefs.executionMode === "cpu-first" ? "CPU-First Mode" : "Hybrid Free GPU"}
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <label>
              {t("set.langField")}
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value as StudioLanguage)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] font-medium"
              >
                {STUDIO_LANGUAGES.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.label}
                  </option>
                ))}
              </select>
            </label>
            <label>
              {t("set.execModeField")}
              <select
                value={prefs.executionMode}
                onChange={(e) => setPrefs((p) => ({ ...p, executionMode: e.target.value }))}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="cpu-first">CPU-First (Instant Local ₹0)</option>
                <option value="hybrid-free-gpu">Hybrid (CPU + Free GPU Notebooks)</option>
              </select>
            </label>
            <label>
              {t("set.videoModelField")}
              <select
                value={prefs.defaultVideoModel}
                onChange={(e) => setPrefs((p) => ({ ...p, defaultVideoModel: e.target.value }))}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="opencv-ffmpeg-cpu">Olive CPU Engine (OpenCV + FFmpeg)</option>
                <option value="wan2.1-t2v-1.3b">Wan 2.1 (1.3B Apache 2.0 • Free GPU)</option>
                <option value="ltx-video-2b">LTX-Video 2B (Apache 2.0 • Free GPU)</option>
              </select>
            </label>
            <label>
              {t("set.imageModelField")}
              <select
                value={prefs.defaultImageModel}
                onChange={(e) => setPrefs((p) => ({ ...p, defaultImageModel: e.target.value }))}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="flux.1-schnell">FLUX.1 [schnell] (Apache 2.0)</option>
                <option value="sdxl-1.0">SDXL 1.0 (Open RAIL++-M)</option>
              </select>
            </label>
            <label>
              {t("set.voiceEngineField")}
              <select
                value={prefs.defaultVoiceEngine}
                onChange={(e) => setPrefs((p) => ({ ...p, defaultVoiceEngine: e.target.value }))}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="edge-tts">Free Neural TTS (Hindi / Hinglish + SRT)</option>
                <option value="sapi5-offline">Local Offline SAPI5 (Commercial Safe)</option>
                <option value="kokoro-82m">Kokoro-82M (Apache 2.0 • Free GPU)</option>
              </select>
            </label>
            <label>
              {t("set.scriptLlmField")}
              <select
                value={prefs.defaultScriptEngine}
                onChange={(e) => setPrefs((p) => ({ ...p, defaultScriptEngine: e.target.value }))}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="olive-verified-template">Olive Verified Template + Ollama Auto</option>
                <option value="ollama-qwen2.5">Ollama Local (Qwen 2.5 7B)</option>
              </select>
            </label>
            <label>
              {t("set.resolutionField")}
              <select
                value={prefs.defaultResolution}
                onChange={(e) => setPrefs((p) => ({ ...p, defaultResolution: e.target.value }))}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="720p">720p HD (Fast CPU Render)</option>
                <option value="1080p">1080p Full HD</option>
              </select>
            </label>
          </div>

          <label className="block">
            {t("set.lockThreshold", { val: prefs.realityLockThreshold.toFixed(2) })}
            <input
              type="range"
              min="0.60"
              max="0.90"
              step="0.02"
              value={prefs.realityLockThreshold}
              onChange={(e) => setPrefs((p) => ({ ...p, realityLockThreshold: Number(e.target.value) }))}
              className="w-full accent-olive-500 mt-1"
            />
          </label>

          <div className="flex items-center justify-between pt-1">
            <button
              onClick={savePrefs}
              className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium"
            >
              {t("set.savePrefsBtn")}
            </button>
            {prefMsg && <span className="text-emerald-400">{prefMsg}</span>}
          </div>
        </div>

        {/* Compliance + Backup Column */}
        <div className="space-y-4">
          <div className="p-5 rounded-xl border border-emerald-500/30 bg-emerald-500/5 space-y-2 text-xs">
            <div className="font-semibold text-sm flex items-center gap-2 text-emerald-400">
              <ShieldCheck className="w-4 h-4" /> {t("set.zeroTitle")}
            </div>
            <ul className="space-y-1 text-[var(--text-secondary)]">
              <li className="flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> {t("set.zero1")}
              </li>
              <li className="flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> {t("set.zero2")}
              </li>
              <li className="flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> {t("set.zero3")}
              </li>
            </ul>
          </div>

          <div className="p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
            <div className="font-semibold text-sm flex items-center gap-2">
              <Database className="w-4 h-4 text-olive-500" /> {t("set.backupTitle")}
            </div>
            <div className="flex flex-wrap gap-3">
              <button
                onClick={createBackup}
                className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium"
              >
                {t("set.createBackup")}
              </button>
              <a
                href={`${API_BASE}/api/system/export`}
                className="px-4 py-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] font-medium inline-flex items-center gap-1.5"
              >
                <Download className="w-3.5 h-3.5" /> {t("set.exportJson")}
              </a>
            </div>
            {backupMsg && <div className="text-emerald-400">{backupMsg}</div>}
            {backups.length > 0 && (
              <div className="space-y-1.5 pt-2 border-t border-[var(--border-subtle)]">
                <div className="font-semibold">{t("set.restorePoints", { count: backups.length })}</div>
                {backups.slice(0, 4).map((b) => (
                  <div key={b.filename} className="flex items-center justify-between p-2 rounded bg-[var(--bg-muted)]">
                    <span className="font-mono">{b.filename} ({Math.round(b.size_bytes / 1024)} KB)</span>
                    <button
                      onClick={() => restoreBackup(b.filename)}
                      className="px-2.5 py-1 rounded border border-[var(--border-subtle)] hover:bg-olive-500/20"
                    >
                      {t("set.restoreBtn")}
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="p-5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
        <div className="font-semibold text-sm">{t("set.devLogTitle")}</div>
        {devLogs.slice(0, 8).map((entry) => (
          <div key={entry.id} className="p-2.5 rounded-lg bg-[var(--bg-muted)] flex items-center justify-between gap-2">
            <div>
              <span className="uppercase text-[10px] font-mono text-olive-400 mr-2">[{entry.category}]</span>
              <span className="font-medium">{entry.title}</span>
              <span className="text-[10px] text-[var(--text-secondary)] ml-2">
                ({new Date(entry.created_at).toLocaleString()})
              </span>
            </div>
            <span className="text-emerald-400 uppercase text-[10px] font-semibold">{entry.status}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
