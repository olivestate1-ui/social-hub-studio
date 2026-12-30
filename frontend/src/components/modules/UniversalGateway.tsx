"use client";

import React, { useEffect, useState } from "react";
import {
  Globe,
  Network,
  Plus,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Zap,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";

interface UniversalProv {
  id: number;
  slug: string;
  name: string;
  vendor: string;
  adapter_type: string;
  protocol: string;
  capabilities: string[];
  status: string;
  requires_card: boolean;
  commercial_permitted: boolean;
  free_quota_summary: string;
  base_url: string;
  default_model: string;
  discovered_models: string[];
  has_api_key: boolean;
  permissions: Record<string, boolean>;
  priority_score: number;
  avg_latency_ms: number;
  success_count: number;
  notes: string;
  last_error: string;
  is_custom: boolean;
}

export function UniversalGatewayView() {
  const { t } = useLanguage();
  const [providers, setProviders] = useState<UniversalProv[]>([]);
  const [capFilter, setCapFilter] = useState("");
  const [keyInputs, setKeyInputs] = useState<Record<string, string>>({});
  const [modelInputs, setModelInputs] = useState<Record<string, string>>({});
  const [acctInputs, setAcctInputs] = useState<Record<string, string>>({});
  const [statusMsg, setStatusMsg] = useState("");

  // Custom Plug-and-Play Provider Form
  const [cName, setCName] = useState("");
  const [cVendor, setCVendor] = useState("");
  const [cAdapter, setCAdapter] = useState("openai_compat");
  const [cUrl, setCUrl] = useState("");
  const [cModel, setCModel] = useState("");
  const [cKey, setCKey] = useState("");

  // Multi-Model Collaboration & Selection
  const [collabPrompt, setCollabPrompt] = useState(
    "Write a concise Hinglish Instagram caption for a verified 3 BHK Builder Floor in Sector 57, Gurgaon without inventing amenities."
  );
  const [taskType, setTaskType] = useState("text");
  const [selectedSlugs, setSelectedSlugs] = useState<string[]>(["olive-local"]);
  const [bestPick, setBestPick] = useState<Record<string, unknown> | null>(null);
  const [collabRes, setCollabRes] = useState<{
    models_participated: number;
    responses: Array<{ slug: string; name: string; model: string; latency_ms: number; output: string }>;
    errors: Array<{ slug: string; error: string }>;
  } | null>(null);

  const load = () => {
    apiFetch<{ providers: UniversalProv[] }>("/api/gateway/providers").then((d) => setProviders(d.providers));
  };

  useEffect(() => {
    load();
  }, []);

  const saveConfig = async (p: UniversalProv) => {
    setStatusMsg("");
    try {
      await apiFetch(`/api/gateway/providers/${p.slug}/configure`, {
        method: "POST",
        body: JSON.stringify({
          api_key: keyInputs[p.slug] || "",
          default_model: modelInputs[p.slug] || p.default_model,
          account_id: acctInputs[p.slug] || "",
        }),
      });
      setStatusMsg(t("gw.msgSaved", { name: p.name }));
      load();
    } catch (e: unknown) {
      setStatusMsg(e instanceof Error ? e.message : t("gw.msgErr"));
    }
  };

  const togglePerm = async (p: UniversalProv, permKey: string) => {
    const next = { ...p.permissions, [permKey]: !p.permissions[permKey] };
    await apiFetch(`/api/gateway/providers/${p.slug}/configure`, {
      method: "POST",
      body: JSON.stringify({ permissions: next }),
    });
    load();
  };

  const discover = async (slug: string) => {
    const res = await apiFetch<{ ok: boolean; detail: string }>(`/api/gateway/providers/${slug}/discover`, {
      method: "POST",
    });
    setStatusMsg(res.detail);
    load();
  };

  const addCustom = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg("");
    try {
      const res = await apiFetch<{ slug: string }>("/api/gateway/providers/custom", {
        method: "POST",
        body: JSON.stringify({
          name: cName,
          vendor: cVendor || "Custom",
          adapter_type: cAdapter,
          base_url: cUrl,
          default_model: cModel,
          capabilities: ["text", "reasoning", "automation"],
          api_key: cKey,
          requires_card: false,
        }),
      });
      setCName("");
      setCVendor("");
      setCUrl("");
      setCModel("");
      setCKey("");
      setStatusMsg(t("gw.msgCustomAdded", { slug: res.slug }));
      load();
    } catch (err: unknown) {
      setStatusMsg(err instanceof Error ? err.message : "Failed to register custom provider");
    }
  };

  const runIntelligentSelect = async () => {
    const res = await apiFetch<Record<string, unknown>>(`/api/gateway/select?task_type=${taskType}&commercial_only=true`);
    setBestPick(res);
  };

  const runCollaborate = async () => {
    const res = await apiFetch<NonNullable<typeof collabRes>>("/api/gateway/collaborate", {
      method: "POST",
      body: JSON.stringify({ prompt: collabPrompt, task_type: taskType, provider_slugs: selectedSlugs }),
    });
    setCollabRes(res);
  };

  const filtered = providers.filter((p) => !capFilter || p.capabilities.includes(capFilter));
  const freeEligible = filtered.filter((p) => !p.requires_card);
  const blockedPaid = filtered.filter((p) => p.requires_card);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Network className="w-5 h-5 text-olive-500" /> {t("gw.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("gw.sub")}
          </p>
        </div>
        <select
          value={capFilter}
          onChange={(e) => setCapFilter(e.target.value)}
          className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs"
        >
          <option value="">All Capabilities</option>
          <option value="text">Text</option>
          <option value="reasoning">Reasoning</option>
          <option value="research">Research</option>
          <option value="image">Image</option>
          <option value="video">Video</option>
          <option value="audio">Audio</option>
          <option value="automation">Automation</option>
        </select>
      </div>

      {statusMsg && (
        <div className="p-3 rounded-xl border border-olive-500/30 bg-olive-500/10 text-xs">{statusMsg}</div>
      )}

      {/* Intelligent Selection + Multi-Model Collaboration */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="font-semibold text-sm flex items-center gap-2">
            <Zap className="w-4 h-4 text-gold-400" /> {t("gw.selectTitle")}
          </div>
          <div className="flex gap-2">
            <select
              value={taskType}
              onChange={(e) => setTaskType(e.target.value)}
              className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              <option value="text">Task: Text / Copy</option>
              <option value="reasoning">Task: Reasoning</option>
              <option value="research">Task: Research</option>
              <option value="image">Task: Image</option>
              <option value="video">Task: Video</option>
              <option value="audio">Task: Audio</option>
              <option value="automation">Task: Automation</option>
            </select>
            <button
              onClick={runIntelligentSelect}
              className="px-3 py-1.5 rounded bg-olive-600 hover:bg-olive-500 text-white font-medium"
            >
              {t("gw.autoSelectBtn")}
            </button>
          </div>
          {bestPick && (
            <div className="p-2.5 rounded bg-[var(--bg-muted)]">
              Recommended: <strong>{String(bestPick.provider_name || bestPick.provider)}</strong> ({String(bestPick.model)}) • Status:{" "}
              <span className="text-emerald-400">{String(bestPick.status || "Available")}</span>
            </div>
          )}

          <textarea
            rows={2}
            value={collabPrompt}
            onChange={(e) => setCollabPrompt(e.target.value)}
            className="w-full p-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
          <div className="flex flex-wrap gap-1.5">
            {freeEligible.slice(0, 6).map((p) => (
              <label key={p.slug} className="inline-flex items-center gap-1 px-2 py-1 rounded bg-[var(--bg-muted)] cursor-pointer">
                <input
                  type="checkbox"
                  checked={selectedSlugs.includes(p.slug)}
                  onChange={() =>
                    setSelectedSlugs((s) => (s.includes(p.slug) ? s.filter((x) => x !== p.slug) : [...s, p.slug]))
                  }
                  className="accent-olive-500"
                />
                <span>{p.vendor}</span>
              </label>
            ))}
          </div>
          <button
            onClick={runCollaborate}
            className="px-4 py-1.5 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold inline-flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" /> {t("gw.runCollabBtn")}
          </button>

          {collabRes && (
            <div className="space-y-2 pt-1">
              {collabRes.responses.map((r) => (
                <div key={r.slug} className="p-2.5 rounded bg-[var(--bg-canvas)] border border-[var(--border-subtle)]">
                  <div className="font-semibold text-olive-400">
                    {r.name} ({r.model}) • {r.latency_ms} ms
                  </div>
                  <div className="mt-1">{r.output}</div>
                </div>
              ))}
              {collabRes.errors.map((er) => (
                <div key={er.slug} className="text-[11px] text-amber-400">
                  {er.slug}: {er.error}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Dynamic Plug-and-Play Future Provider / MCP Registration */}
        <form
          onSubmit={addCustom}
          className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2.5 text-xs"
        >
          <div className="font-semibold text-sm flex items-center gap-2">
            <Plus className="w-4 h-4 text-olive-500" /> {t("gw.addCustomTitle")}
          </div>
          <p className="text-[11px] text-[var(--text-secondary)]">
            Plug in any future OpenAI-compatible API, local endpoint, or MCP HTTP JSON-RPC server without modifying core code.
          </p>
          <div className="grid grid-cols-2 gap-2">
            <input
              value={cName}
              onChange={(e) => setCName(e.target.value)}
              placeholder={t("gw.namePh")}
              className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
            <input
              value={cVendor}
              onChange={(e) => setCVendor(e.target.value)}
              placeholder={t("gw.vendorPh")}
              className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
            <select
              value={cAdapter}
              onChange={(e) => setCAdapter(e.target.value)}
              className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              <option value="openai_compat">OpenAI-Compatible REST</option>
              <option value="mcp_http">MCP JSON-RPC Server</option>
              <option value="ollama">Ollama-Compatible Endpoint</option>
            </select>
            <input
              value={cModel}
              onChange={(e) => setCModel(e.target.value)}
              placeholder={t("gw.modelPh")}
              className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </div>
          <input
            value={cUrl}
            onChange={(e) => setCUrl(e.target.value)}
            placeholder={t("gw.urlPh")}
            className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
          <input
            type="password"
            value={cKey}
            onChange={(e) => setCKey(e.target.value)}
            placeholder={t("gw.keyPh")}
            className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
          <button type="submit" className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium">
            {t("gw.registerBtn")}
          </button>
        </form>
      </div>

      {/* Eligible Free Providers */}
      <div className="space-y-2">
        <h2 className="text-sm font-semibold flex items-center gap-1.5 text-emerald-400">
          <ShieldCheck className="w-4 h-4" /> {t("gw.eligibleTitle", { count: freeEligible.length })}
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {freeEligible.map((p) => (
            <div key={p.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
              <div className="flex items-center justify-between gap-2">
                <div>
                  <span className="font-semibold text-sm">{p.name}</span>
                  <div className="text-[10px] text-[var(--text-secondary)]">
                    {p.vendor} • {p.protocol} • {p.commercial_permitted ? "Commercial OK" : "Prototyping Only"}
                  </div>
                </div>
                <span
                  className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                    p.status === "Available" ? "bg-emerald-500/15 text-emerald-400" : "bg-amber-500/15 text-amber-400"
                  }`}
                >
                  {p.status}
                </span>
              </div>
              <div className="text-[11px]">Quota: {p.free_quota_summary}</div>
              <div className="flex flex-wrap gap-1">
                {p.capabilities.map((c) => (
                  <span key={c} className="px-1.5 py-0.5 rounded bg-[var(--bg-muted)] text-[10px]">
                    {c}
                  </span>
                ))}
              </div>
              <div className="text-[11px] text-[var(--text-secondary)]">{p.notes}</div>

              {p.adapter_type !== "local" && (
                <div className="space-y-1.5 pt-1">
                  <div className="flex gap-1.5">
                    <input
                      type="password"
                      value={keyInputs[p.slug] || ""}
                      onChange={(e) => setKeyInputs((k) => ({ ...k, [p.slug]: e.target.value }))}
                      placeholder={p.has_api_key ? "Encrypted key saved" : "Free API Key (No card)"}
                      className="flex-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                    />
                    <input
                      value={modelInputs[p.slug] ?? p.default_model}
                      onChange={(e) => setModelInputs((m) => ({ ...m, [p.slug]: e.target.value }))}
                      placeholder="Model ID"
                      className="w-36 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)] font-mono text-[11px]"
                    />
                    <button onClick={() => saveConfig(p)} className="px-2.5 py-1 rounded bg-olive-600 text-white">
                      {t("common.save")}
                    </button>
                    <button
                      onClick={() => discover(p.slug)}
                      title="Discover Live Models"
                      className="px-2 py-1 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)]"
                    >
                      <RefreshCw className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  {p.slug === "cloudflare-workers-ai" && (
                    <input
                      value={acctInputs[p.slug] || ""}
                      onChange={(e) => setAcctInputs((a) => ({ ...a, [p.slug]: e.target.value }))}
                      placeholder="Cloudflare Account ID"
                      className="w-full px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                    />
                  )}
                </div>
              )}

              {/* Provider-Specific Permissions */}
              <div className="flex flex-wrap gap-2 pt-1 border-t border-[var(--border-subtle)] text-[10px]">
                {["allow_text", "allow_vision", "allow_automation", "allow_property_data"].map((perm) => (
                  <label key={perm} className="inline-flex items-center gap-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={Boolean(p.permissions?.[perm])}
                      onChange={() => togglePerm(p, perm)}
                      className="accent-olive-500"
                    />
                    <span>{perm.replace("allow_", "")}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Paid / Card-Gated Providers (Inactive under Zero-Cost Policy) */}
      <div className="space-y-2">
        <h2 className="text-sm font-semibold flex items-center gap-1.5 text-[var(--text-secondary)]">
          <Globe className="w-4 h-4" /> {t("gw.paidTitle", { count: blockedPaid.length })}
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
          {blockedPaid.map((p) => (
            <div key={p.id} className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)]/60 text-xs opacity-80 space-y-1">
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold">{p.name}</span>
                <span className="px-2 py-0.5 rounded bg-red-500/15 text-red-400 text-[10px]">Inactive (₹0)</span>
              </div>
              <div className="text-[11px] text-[var(--text-secondary)]">{p.notes}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
