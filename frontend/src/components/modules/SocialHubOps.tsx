"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  Archive,
  BarChart3,
  CheckCircle2,
  Inbox,
  Megaphone,
  Palette,
  Plug,
  Plus,
  RefreshCw,
  RotateCcw,
  ScrollText,
  ShieldCheck,
  Users,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import type { HubBrand, HubProviderSpec } from "@/lib/types";

interface BrandOpsProps {
  brand: HubBrand;
  onBrandsChanged?: () => void;
  onSelectBrand?: (brandId: number) => void;
}

// ---------------- 6. Brand-Isolated Inbox ----------------

export function HubInboxView({ brand }: BrandOpsProps) {
  const [threads, setThreads] = useState<Array<{
    id: number;
    platform: string;
    account_handle: string;
    thread_type: string;
    author_name: string;
    preview_text: string;
    status: string;
    is_demo: boolean;
    messages: Array<{ id: number; sender: string; direction: string; body: string; created_at: string }>;
  }>>([]);
  const [notice, setNotice] = useState("");
  const [filter, setFilter] = useState("");
  const [search, setSearch] = useState("");
  const [replyDraft, setReplyDraft] = useState("");

  useEffect(() => {
    apiFetch<{ read_only_notice: string; threads: typeof threads }>(
      `/api/hub/brands/${brand.id}/inbox?status_filter=${filter}`
    ).then((d) => {
      setNotice(d.read_only_notice);
      setThreads(d.threads);
    });
  }, [brand.id, filter]);

  const filtered = threads.filter(
    (t) => !search || t.author_name.toLowerCase().includes(search.toLowerCase()) || t.preview_text.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Inbox className="w-5 h-5 text-olive-500" /> {brand.name} — Inbox
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">{notice}</p>
        </div>
        <div className="flex gap-2 text-xs">
          <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search comments/DMs..." className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]" />
          <select value={filter} onChange={(e) => setFilter(e.target.value)} className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
            <option value="">All Status</option>
            <option value="unread">Unread</option>
            <option value="assigned">Assigned</option>
            <option value="resolved">Resolved</option>
          </select>
        </div>
      </div>

      <div className="space-y-2.5">
        {filtered.length === 0 ? (
          <div className="p-6 rounded-xl border border-dashed border-[var(--border-subtle)] text-center text-xs text-[var(--text-secondary)]">
            No inbox threads for {brand.name}.
          </div>
        ) : (
          filtered.map((t) => (
            <div key={t.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="px-2 py-0.5 rounded bg-olive-500/15 text-olive-400 font-semibold">{t.platform}</span>
                  <span className="font-semibold">{t.author_name}</span>
                  <span className="text-[var(--text-secondary)]">{t.account_handle}</span>
                </div>
                <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 uppercase text-[10px]">
                  {t.status} • Read-only Demo
                </span>
              </div>
              <div className="text-[var(--text-primary)]">{t.preview_text}</div>
              <div className="flex flex-wrap gap-1.5 pt-1">
                <button
                  type="button"
                  onClick={() => setReplyDraft(`Thanks for reaching out to ${brand.name}! ${brand.cta_text || "We will share verified details shortly."}`)}
                  className="px-2 py-1 rounded bg-[var(--bg-muted)] hover:bg-olive-500/20"
                >
                  Insert Brand Canned Reply
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {replyDraft && (
        <div className="p-3 rounded-xl border border-amber-500/30 bg-amber-500/5 text-xs space-y-1">
          <div className="font-semibold text-amber-300">Canned Reply Preview (Read-only in Demo Mode — live sending requires Phase 2 OAuth)</div>
          <textarea rows={2} value={replyDraft} onChange={(e) => setReplyDraft(e.target.value)} className="w-full p-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
        </div>
      )}
    </div>
  );
}

// ---------------- 7. Brand-Isolated Analytics ----------------

export function HubAnalyticsView({ brand }: BrandOpsProps) {
  const [note, setNote] = useState("");
  const [snapshots, setSnapshots] = useState<Array<{
    id: number;
    platform: string;
    metric_quality: string;
    reach: number;
    impressions: number;
    views: number;
    likes: number;
    comments: number;
    shares: number;
    saves: number;
    clicks: number;
    follower_delta: number;
  }>>([]);

  useEffect(() => {
    apiFetch<{ isolation_note: string; snapshots: typeof snapshots }>(`/api/hub/brands/${brand.id}/analytics`).then((d) => {
      setNote(d.isolation_note);
      setSnapshots(d.snapshots);
    });
  }, [brand.id]);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-olive-500" /> {brand.name} — Analytics
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">{note}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {snapshots.map((s) => (
          <div key={s.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-sm">{s.platform}</span>
              <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 font-semibold text-[10px]">
                {s.metric_quality}
              </span>
            </div>
            <div className="grid grid-cols-4 gap-2 text-center">
              {[
                ["Reach", s.reach],
                ["Views", s.views],
                ["Likes", s.likes],
                ["Clicks", s.clicks],
              ].map(([lbl, val]) => (
                <div key={String(lbl)} className="p-2 rounded bg-[var(--bg-muted)]">
                  <div className="text-[10px] text-[var(--text-secondary)]">{lbl}</div>
                  <div className="font-semibold text-sm">{s.metric_quality === "Unavailable" ? "—" : val}</div>
                </div>
              ))}
            </div>
            <div className="text-[11px] text-[var(--text-secondary)]">
              Verified provider metrics activate only after official Phase 2 OAuth account connection. Never estimated or merged across brands.
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------------- 8. Campaigns ----------------

export function HubCampaignsView({ brand }: BrandOpsProps) {
  const [campaigns, setCampaigns] = useState<Array<{
    id: number;
    name: string;
    product: string;
    occasion: string;
    location: string;
    utm_source: string;
    utm_medium: string;
    utm_campaign: string;
    status: string;
  }>>([]);
  const [name, setName] = useState("");
  const [product, setProduct] = useState("");
  const [occasion, setOccasion] = useState("");
  const [location, setLocation] = useState("");

  const load = useCallback(() => {
    apiFetch<{ campaigns: typeof campaigns }>(`/api/hub/brands/${brand.id}/campaigns`).then((d) => setCampaigns(d.campaigns));
  }, [brand.id]);

  useEffect(() => {
    load();
  }, [load]);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    await apiFetch(`/api/hub/brands/${brand.id}/campaigns`, {
      method: "POST",
      body: JSON.stringify({ name, product, occasion, location }),
    });
    setName("");
    setProduct("");
    setOccasion("");
    setLocation("");
    load();
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Megaphone className="w-5 h-5 text-olive-500" /> {brand.name} — Campaigns
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          Brand-scoped campaign briefs, product/occasion tags, and default UTM parameters.
        </p>
      </div>
      <form onSubmit={create} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] grid grid-cols-1 sm:grid-cols-5 gap-2 text-xs">
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Campaign name" className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
        <input value={product} onChange={(e) => setProduct(e.target.value)} placeholder="Product / Listing" className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
        <input value={occasion} onChange={(e) => setOccasion(e.target.value)} placeholder="Occasion" className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
        <input value={location} onChange={(e) => setLocation(e.target.value)} placeholder="Location" className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
        <button type="submit" className="px-3 py-1.5 rounded bg-olive-600 hover:bg-olive-500 text-white font-semibold">
          + Add Campaign
        </button>
      </form>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
        {campaigns.map((c) => (
          <div key={c.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-1">
            <div className="font-semibold text-sm">{c.name}</div>
            <div className="text-[var(--text-secondary)]">{c.product} • {c.occasion} • {c.location}</div>
            <div className="font-mono text-[11px] text-olive-400">
              utm_source={c.utm_source} &amp; utm_medium={c.utm_medium} &amp; utm_campaign={c.utm_campaign}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------------- 9. Social Accounts & Provider Adapter Matrix ----------------

export function HubSocialAccountsView({ brand }: BrandOpsProps) {
  const [providers, setProviders] = useState<HubProviderSpec[]>([]);
  const [groups, setGroups] = useState<Array<{ provider_group: string; label: string; configured: boolean; source: string }>>([]);
  const [accounts, setAccounts] = useState<Array<{
    id: number;
    provider_slug: string;
    account_name: string;
    handle: string;
    external_account_id: string;
    auth_method: string;
    mode: string;
    status: string;
    capabilities: Record<string, boolean>;
    discovered_targets: Array<{ external_id: string; name: string; handle?: string }>;
    last_error: string;
  }>>([]);
  const [credInputs, setCredInputs] = useState<Record<string, { client_id: string; client_secret: string }>>({});
  const [testingId, setTestingId] = useState<number | null>(null);
  const [testFeedback, setTestFeedback] = useState<Record<number, { ok: boolean; text: string }>>({});
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = useCallback(() => {
    apiFetch<{ providers: HubProviderSpec[]; provider_groups: typeof groups }>("/api/hub/providers").then((d) => {
      setProviders(d.providers);
      setGroups(d.provider_groups || []);
    });
    apiFetch<{ accounts: typeof accounts }>(`/api/hub/brands/${brand.id}/social-accounts`).then((d) => setAccounts(d.accounts));
  }, [brand.id]);

  useEffect(() => {
    load();
  }, [load]);

  const saveAppCreds = async (group: string) => {
    setMsg("");
    setErr("");
    const inp = credInputs[group] || { client_id: "", client_secret: "" };
    try {
      await apiFetch(`/api/hub/providers/${group}/app-credentials`, {
        method: "POST",
        body: JSON.stringify({ client_id: inp.client_id, client_secret: inp.client_secret }),
      });
      setCredInputs((prev) => ({ ...prev, [group]: { client_id: "", client_secret: "" } }));
      setMsg(`Saved encrypted server-side App ID & Secret for "${group}". You can now click Connect Live OAuth below.`);
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Failed to save credentials");
    }
  };

  const connect = async (slug: string, mode: "demo" | "live") => {
    setMsg("");
    setErr("");
    try {
      if (mode === "live") {
        const res = await apiFetch<{ ok: boolean; authorization_url?: string; message: string }>(
          `/api/hub/brands/${brand.id}/social-accounts/oauth/start`,
          {
            method: "POST",
            body: JSON.stringify({ provider_slug: slug, mode: "live" }),
          }
        );
        if (res.ok && res.authorization_url) {
          window.location.href = res.authorization_url;
          return;
        }
        setErr(res.message);
        return;
      }
      const res = await apiFetch<{ connected: boolean; message: string }>(`/api/hub/brands/${brand.id}/social-accounts/connect`, {
        method: "POST",
        body: JSON.stringify({ provider_slug: slug, mode: "demo" }),
      });
      setMsg(res.message);
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Connection error");
    }
  };

  const testConn = async (acctId: number) => {
    setMsg("");
    setErr("");
    setTestingId(acctId);
    try {
      const res = await apiFetch<{ ok: boolean; detail: string; status: string }>(
        `/api/hub/brands/${brand.id}/social-accounts/${acctId}/test`,
        { method: "POST" }
      );
      setTestFeedback((prev) => ({
        ...prev,
        [acctId]: { ok: res.ok, text: `${res.status}: ${res.detail}` },
      }));
      if (res.ok) setMsg(`${res.status}: ${res.detail}`);
      else setErr(`${res.status}: ${res.detail}`);
      load();
    } catch (ex: unknown) {
      const text = ex instanceof Error ? ex.message : "Test connection failed";
      setTestFeedback((prev) => ({ ...prev, [acctId]: { ok: false, text } }));
      setErr(text);
    } finally {
      setTestingId(null);
    }
  };

  const refreshTok = async (acctId: number) => {
    setMsg("");
    setErr("");
    try {
      const res = await apiFetch<{ ok: boolean; message?: string; expires_at?: string }>(
        `/api/hub/brands/${brand.id}/social-accounts/${acctId}/refresh`,
        { method: "POST" }
      );
      if (res.ok) {
        const text = `Token refreshed cleanly (expires: ${res.expires_at}).`;
        setTestFeedback((prev) => ({ ...prev, [acctId]: { ok: true, text } }));
        setMsg(text);
      } else {
        const text = res.message || "Refresh failed";
        setTestFeedback((prev) => ({ ...prev, [acctId]: { ok: false, text } }));
        setErr(text);
      }
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Refresh failed");
    }
  };

  const selectTarget = async (acctId: number, target: { external_id: string; name: string; handle?: string }) => {
    try {
      await apiFetch(`/api/hub/brands/${brand.id}/social-accounts/${acctId}/select-target`, {
        method: "POST",
        body: JSON.stringify(target),
      });
      setMsg(`Bound "${target.name}" exclusively to ${brand.name}.`);
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Failed to select target");
    }
  };

  const revokeConn = async (acctId: number) => {
    try {
      await apiFetch(`/api/hub/brands/${brand.id}/social-accounts/${acctId}/revoke`, { method: "POST" });
      setMsg("Revoked & wiped encrypted server-side tokens.");
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Revoke failed");
    }
  };

  const disconnect = async (acctId: number) => {
    try {
      await apiFetch(`/api/hub/brands/${brand.id}/social-accounts/${acctId}/disconnect`, { method: "POST" });
      setMsg("Account disconnected.");
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Disconnect failed");
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Plug className="w-5 h-5 text-olive-500" /> {brand.name} — Social Accounts & Official OAuth Setup
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          Official OAuth 2.0 + PKCE per provider. Developer secrets are encrypted at rest on the backend and never exposed to the browser.
        </p>
      </div>

      {err && <div className="p-3 rounded-xl border border-red-500/35 bg-red-500/10 text-xs text-red-300">{err}</div>}
      {msg && <div className="p-3 rounded-xl border border-emerald-500/35 bg-emerald-500/10 text-xs text-emerald-300">{msg}</div>}

      {/* Step 1: Developer App Credentials Vault */}
      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
        <div className="font-semibold text-sm flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-olive-500" /> Step 1: Developer App Credentials (Stored Encrypted Server-Side)
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {groups
            .filter((g) => !["tiktok", "linkedin"].includes(g.provider_group))
            .map((g) => {
              const inp = credInputs[g.provider_group] || { client_id: "", client_secret: "" };
              const groupProviders = providers.filter((p) => p.provider_group === g.provider_group);
              return (
                <div key={g.provider_group} className="p-3 rounded-xl bg-[var(--bg-muted)] space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-semibold">{g.label}</span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${g.configured ? "bg-emerald-500/15 text-emerald-400" : "bg-amber-500/15 text-amber-300"}`}>
                      {g.configured ? `Configured (${g.source})` : "Setup Needed"}
                    </span>
                  </div>
                  <div className="text-[10px] font-mono text-[var(--text-secondary)] space-y-0.5">
                    {g.provider_group === "google" && <div>Sign-In Callback: http://localhost:3000/api/auth/google/callback</div>}
                    {groupProviders.map((gp) => (
                      <div key={gp.slug}>{gp.slug} Callback: {gp.default_redirect_uri}</div>
                    ))}
                  </div>
                  {g.provider_group === "x_twitter" ? (
                    <div className="text-[11px] text-amber-300">
                      X API requires paid credits/tier for posting &amp; analytics. Disabled under ₹0 policy.
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 sm:grid-cols-5 gap-1.5">
                      <input
                        value={inp.client_id}
                        onChange={(e) => setCredInputs((prev) => ({ ...prev, [g.provider_group]: { ...inp, client_id: e.target.value } }))}
                        placeholder="Client / App ID"
                        className="sm:col-span-2 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                      />
                      <input
                        type="password"
                        value={inp.client_secret}
                        onChange={(e) => setCredInputs((prev) => ({ ...prev, [g.provider_group]: { ...inp, client_secret: e.target.value } }))}
                        placeholder="Client / App Secret"
                        className="sm:col-span-2 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                      />
                      <button
                        type="button"
                        onClick={() => saveAppCreds(g.provider_group)}
                        className="px-2.5 py-1 rounded bg-olive-600 hover:bg-olive-500 text-white font-semibold"
                      >
                        Save
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
        </div>
      </div>

      {/* Connected Accounts for Active Brand */}
      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
        <div className="font-semibold text-sm">Step 2: Connected Accounts for {brand.name}</div>
        {accounts.length === 0 ? (
          <div className="p-4 rounded-lg border border-dashed border-[var(--border-subtle)] text-[var(--text-secondary)]">
            No live accounts connected yet for {brand.name}. Click Connect Live OAuth below.
          </div>
        ) : (
          accounts.map((a) => {
            const fb = testFeedback[a.id];
            return (
              <div key={a.id} className="p-3 rounded-lg bg-[var(--bg-muted)] space-y-2">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div>
                    <div className="font-semibold">{a.account_name} {a.handle ? `(${a.handle})` : ""}</div>
                    <div className="text-[11px] text-[var(--text-secondary)]">
                      Adapter: {a.provider_slug} • Auth: {a.auth_method} • Mode: {a.mode.toUpperCase()} • Status: <strong className="text-olive-400">{a.status}</strong>
                    </div>
                    {a.last_error && <div className="text-[11px] text-red-400">{a.last_error}</div>}
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    <button
                      type="button"
                      onClick={() => testConn(a.id)}
                      disabled={testingId === a.id}
                      className="px-2.5 py-1 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-panel)] disabled:opacity-50"
                    >
                      {testingId === a.id ? "Testing..." : "Test Connection"}
                    </button>
                    {a.mode === "live" && (
                      <button type="button" onClick={() => refreshTok(a.id)} className="px-2.5 py-1 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-panel)]">
                        Refresh Token
                      </button>
                    )}
                    <button type="button" onClick={() => connect(a.provider_slug, a.mode === "live" ? "live" : "demo")} className="px-2.5 py-1 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-panel)]">
                      Reconnect
                    </button>
                    {a.mode === "live" && (
                      <button type="button" onClick={() => revokeConn(a.id)} className="px-2.5 py-1 rounded bg-amber-600/20 text-amber-300 hover:bg-amber-600/35">
                        Revoke
                      </button>
                    )}
                    <button type="button" onClick={() => disconnect(a.id)} className="px-2.5 py-1 rounded bg-red-500/15 text-red-400 hover:bg-red-500/25">
                      Disconnect
                    </button>
                  </div>
                </div>
                {fb && (
                  <div className={`p-2 rounded text-[11px] border ${fb.ok ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-300" : "border-amber-500/40 bg-amber-500/10 text-amber-200"}`}>
                    {fb.text}
                  </div>
                )}
                {a.discovered_targets && a.discovered_targets.length > 0 && (
                  <div className="flex flex-wrap items-center gap-2 pt-1 border-t border-[var(--border-subtle)]">
                    <span className="text-[11px] text-[var(--text-secondary)]">Select Page / Channel for {brand.name}:</span>
                    {a.discovered_targets.map((t) => (
                      <button
                        key={t.external_id}
                        type="button"
                        onClick={() => selectTarget(a.id, t)}
                        className={`px-2 py-0.5 rounded border text-[11px] ${
                          a.external_account_id === t.external_id ? "bg-olive-600 text-white border-olive-500" : "border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                        }`}
                      >
                        {t.name} {t.handle || ""}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>

      {/* Capability Matrix & Live Connect Buttons */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
        {providers.filter((p) => !["demo_mock", "linkedin", "tiktok"].includes(p.slug)).map((p) => (
          <div key={p.slug} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
            <div className="flex items-center justify-between gap-2">
              <span className="font-semibold text-sm">{p.provider_name}</span>
              <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${p.configured ? "bg-emerald-500/15 text-emerald-400" : "bg-olive-500/15 text-olive-400"}`}>
                {p.configured ? "App Ready" : p.phase}
              </span>
            </div>
            <div className="text-[11px] text-[var(--text-secondary)]">
              Auth: <span className="font-mono">{p.auth_method}</span> • Char limit: {p.character_limit} • Env: {p.env_var_names.join(", ") || "None"}
            </div>
            <div className="text-[11px] text-[var(--text-secondary)]">{p.limitations}</div>
            <div className="flex flex-wrap gap-1.5 text-[10px]">
              {Object.entries(p.capabilities).map(([cap, ok]) => (
                <span key={cap} className={`px-1.5 py-0.5 rounded ${ok ? "bg-emerald-500/15 text-emerald-300" : "bg-[var(--bg-muted)] text-[var(--text-secondary)]"}`}>
                  {cap}: {ok ? "Yes" : "No"}
                </span>
              ))}
            </div>
            <div className="flex flex-wrap gap-2 pt-1">
              {!p.requires_paid_tier && (
                <button
                  type="button"
                  onClick={() => connect(p.slug, "live")}
                  className="px-3 py-1.5 rounded bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold"
                >
                  Connect Live OAuth →
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------------- 10. Brand Settings & Unlimited Brand Creator ----------------

export function HubBrandSettingsView({ brand, onBrandsChanged, onSelectBrand }: BrandOpsProps) {
  const [allBrands, setAllBrands] = useState<HubBrand[]>([]);
  const [edit, setEdit] = useState<HubBrand>(brand);
  const [newName, setNewName] = useState("");
  const [newTagline, setNewTagline] = useState("");
  const [newWebsite, setNewWebsite] = useState("");
  const [newCta, setNewCta] = useState("");
  const [newVoice, setNewVoice] = useState("");
  const [msg, setMsg] = useState("");

  useEffect(() => {
    setEdit(brand);
  }, [brand]);

  const loadAll = useCallback(() => {
    apiFetch<{ brands: HubBrand[] }>("/api/hub/brands?include_archived=true").then((d) => setAllBrands(d.brands));
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const saveCurrent = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch(`/api/hub/brands/${brand.id}`, {
      method: "PATCH",
      body: JSON.stringify({
        name: edit.name,
        tagline: edit.tagline,
        logo_url: edit.logo_url,
        primary_color: edit.primary_color,
        secondary_color: edit.secondary_color,
        website: edit.website,
        timezone: edit.timezone,
        cta_text: edit.cta_text,
        brand_voice: edit.brand_voice,
        watermark_text: edit.watermark_text,
        require_approval: edit.require_approval,
      }),
    });
    setMsg(`Saved settings for ${edit.name}.`);
    onBrandsChanged?.();
    loadAll();
  };

  const createBrand = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newName.trim()) return;
    const res = await apiFetch<{ brand: HubBrand }>("/api/hub/brands", {
      method: "POST",
      body: JSON.stringify({
        name: newName,
        tagline: newTagline,
        website: newWebsite,
        cta_text: newCta,
        brand_voice: newVoice,
        timezone: "Asia/Kolkata",
      }),
    });
    setNewName("");
    setNewTagline("");
    setNewWebsite("");
    setNewCta("");
    setNewVoice("");
    setMsg(`Created new brand workspace "${res.brand.name}".`);
    onBrandsChanged?.();
    onSelectBrand?.(res.brand.id);
    loadAll();
  };

  const toggleArchive = async (b: HubBrand) => {
    await apiFetch(`/api/hub/brands/${b.id}/${b.is_archived ? "restore" : "archive"}`, { method: "POST" });
    onBrandsChanged?.();
    loadAll();
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Palette className="w-5 h-5 text-olive-500" /> Brand Settings & Unlimited Workspaces
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          Manage {brand.name} branding, create unlimited new brands, or archive/restore workspaces cleanly.
        </p>
      </div>
      {msg && <div className="p-2.5 rounded-lg bg-emerald-500/15 text-emerald-300 text-xs">{msg}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <form onSubmit={saveCurrent} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2.5 text-xs">
          <div className="font-semibold text-sm">Edit Active Brand: {brand.name}</div>
          <div className="grid grid-cols-2 gap-2">
            <label>Name<input value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
            <label>Website<input value={edit.website} onChange={(e) => setEdit({ ...edit, website: e.target.value })} className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
            <label>Primary Color<input type="color" value={edit.primary_color} onChange={(e) => setEdit({ ...edit, primary_color: e.target.value })} className="w-full mt-1 h-8 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
            <label>Secondary Color<input type="color" value={edit.secondary_color} onChange={(e) => setEdit({ ...edit, secondary_color: e.target.value })} className="w-full mt-1 h-8 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
            <label>Timezone<input value={edit.timezone} onChange={(e) => setEdit({ ...edit, timezone: e.target.value })} className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
            <label>Watermark Text<input value={edit.watermark_text} onChange={(e) => setEdit({ ...edit, watermark_text: e.target.value })} className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
          </div>
          <label className="block">Tagline<input value={edit.tagline} onChange={(e) => setEdit({ ...edit, tagline: e.target.value })} className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
          <label className="block">Default CTA<input value={edit.cta_text} onChange={(e) => setEdit({ ...edit, cta_text: e.target.value })} className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
          <label className="block">Brand Voice<textarea rows={2} value={edit.brand_voice} onChange={(e) => setEdit({ ...edit, brand_voice: e.target.value })} className="w-full mt-1 p-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" /></label>
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={edit.require_approval} onChange={(e) => setEdit({ ...edit, require_approval: e.target.checked })} className="accent-olive-500" />
            Require approval before scheduling/publishing
          </label>
          <button type="submit" className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-semibold">
            Save Brand Settings
          </button>
        </form>

        <div className="space-y-4">
          <form onSubmit={createBrand} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2.5 text-xs">
            <div className="font-semibold text-sm flex items-center gap-1.5"><Plus className="w-4 h-4 text-olive-500" /> Create New Brand Workspace</div>
            <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="Brand Name (e.g. Olive Commercial)" className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <input value={newTagline} onChange={(e) => setNewTagline(e.target.value)} placeholder="Tagline" className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <input value={newWebsite} onChange={(e) => setNewWebsite(e.target.value)} placeholder="Website URL" className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <input value={newCta} onChange={(e) => setNewCta(e.target.value)} placeholder="Default CTA" className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <input value={newVoice} onChange={(e) => setNewVoice(e.target.value)} placeholder="Brand voice guidelines" className="w-full px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <button type="submit" className="px-4 py-2 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold">
              Create Brand Workspace
            </button>
          </form>

          <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
            <div className="font-semibold text-sm">All Brand Workspaces ({allBrands.length})</div>
            {allBrands.map((b) => (
              <div key={b.id} className="p-2.5 rounded-lg bg-[var(--bg-muted)] flex items-center justify-between gap-2">
                <div>
                  <span className="font-semibold">{b.name}</span>
                  {b.is_archived && <span className="ml-2 text-[10px] text-amber-400 uppercase">(Archived)</span>}
                </div>
                <div className="flex gap-1.5">
                  {!b.is_archived && (
                    <button onClick={() => onSelectBrand?.(b.id)} className="px-2 py-1 rounded bg-olive-600 text-white">
                      Switch
                    </button>
                  )}
                  <button onClick={() => toggleArchive(b)} className="px-2 py-1 rounded border border-[var(--border-subtle)] inline-flex items-center gap-1">
                    {b.is_archived ? <><RotateCcw className="w-3 h-3" /> Restore</> : <><Archive className="w-3 h-3" /> Archive</>}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

// ---------------- 11. Brand Team & Permissions ----------------

export function HubTeamView({ brand }: BrandOpsProps) {
  const [members, setMembers] = useState<Array<{ id: number; user_id: number; name: string; email: string; role: string }>>([]);
  const [roles, setRoles] = useState<string[]>([]);
  const [allUsers, setAllUsers] = useState<Array<{ id: number; name: string; email: string }>>([]);
  const [selectedUserId, setSelectedUserId] = useState<number | null>(null);
  const [selectedRole, setSelectedRole] = useState("Creator");

  const load = useCallback(() => {
    apiFetch<{ roles: string[]; members: typeof members }>(`/api/hub/brands/${brand.id}/members`).then((d) => {
      setRoles(d.roles);
      setMembers(d.members);
    });
    apiFetch<{ users: typeof allUsers }>("/api/team/users").then((d) => {
      setAllUsers(d.users);
      if (d.users.length > 0 && !selectedUserId) setSelectedUserId(d.users[0].id);
    });
  }, [brand.id, selectedUserId]);

  useEffect(() => {
    load();
  }, [load]);

  const upsert = async (userId: number, role: string) => {
    await apiFetch(`/api/hub/brands/${brand.id}/members`, {
      method: "POST",
      body: JSON.stringify({ user_id: userId, role }),
    });
    load();
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Users className="w-5 h-5 text-olive-500" /> {brand.name} — Team & Permissions
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          Brand-scoped roles: Owner, Admin, Editor, Creator, Approver, Viewer.
        </p>
      </div>
      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] flex flex-wrap gap-2 text-xs">
        <select value={selectedUserId ?? ""} onChange={(e) => setSelectedUserId(Number(e.target.value))} className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]">
          {allUsers.map((u) => (
            <option key={u.id} value={u.id}>{u.name} ({u.email})</option>
          ))}
        </select>
        <select value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]">
          {roles.map((r) => (
            <option key={r}>{r}</option>
          ))}
        </select>
        <button onClick={() => selectedUserId && upsert(selectedUserId, selectedRole)} className="px-3 py-1.5 rounded bg-olive-600 text-white font-semibold">
          Assign to {brand.name}
        </button>
      </div>

      <div className="space-y-2 text-xs">
        {members.map((m) => (
          <div key={m.id} className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] flex items-center justify-between gap-2">
            <div>
              <div className="font-semibold">{m.name}</div>
              <div className="text-[11px] text-[var(--text-secondary)]">{m.email}</div>
            </div>
            <select value={m.role} onChange={(e) => upsert(m.user_id, e.target.value)} className="px-2.5 py-1 rounded border border-olive-500/40 bg-olive-500/10 text-olive-300 font-medium">
              {roles.map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------------- 12. Brand Audit Log ----------------

export function HubAuditLogView({ brand }: BrandOpsProps) {
  const [logs, setLogs] = useState<Array<{ id: number; user_email: string; action: string; resource_type: string; resource_id: string; details: Record<string, unknown>; created_at: string }>>([]);

  useEffect(() => {
    apiFetch<{ logs: typeof logs }>(`/api/hub/brands/${brand.id}/audit-logs`)
      .then((d) => setLogs(d.logs))
      .catch(() => {});
  }, [brand.id]);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <ScrollText className="w-5 h-5 text-olive-500" /> {brand.name} — Audit Log
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          Immutable log of brand creation, licensed uploads, Video Studio renders, approvals, and schedules.
        </p>
      </div>
      <div className="space-y-1.5 text-xs">
        {logs.length === 0 ? (
          <div className="p-6 rounded-xl border border-dashed border-[var(--border-subtle)] text-center text-[var(--text-secondary)]">
            No audit events recorded yet for {brand.name}.
          </div>
        ) : (
          logs.map((l) => (
            <div key={l.id} className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] flex flex-wrap justify-between gap-2">
              <div>
                <span className="font-semibold text-olive-400">{l.action}</span> ({l.resource_type} #{l.resource_id}) — {l.user_email}
              </div>
              <span className="text-[var(--text-secondary)] font-mono">{new Date(l.created_at).toLocaleString()}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
