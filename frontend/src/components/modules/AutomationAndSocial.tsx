"use client";

import React, { useEffect, useState } from "react";
import {
  Calendar,
  Check,
  Download,
  GitBranch,
  Play,
  Send,
  ShieldAlert,
  Workflow,
  X,
} from "lucide-react";
import { API_BASE, apiFetch } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";
import type { PropertyListing, SocialPost, WorkflowDef } from "@/lib/types";

export function AutomationView() {
  const { t } = useLanguage();
  const [workflows, setWorkflows] = useState<WorkflowDef[]>([]);
  const [selected, setSelected] = useState<WorkflowDef | null>(null);
  const [properties, setProperties] = useState<PropertyListing[]>([]);
  const [propId, setPropId] = useState<number | null>(null);
  const [runLog, setRunLog] = useState<{ run_id: number; status: string; logs: string[] } | null>(null);
  const [runHistory, setRunHistory] = useState<Array<{ id: number; workflow_id: number; status: string; logs: string[]; started_at: string }>>([]);
  const [busy, setBusy] = useState(false);

  const loadRuns = () => {
    apiFetch<{ runs: typeof runHistory }>("/api/workflows/runs").then((d) => setRunHistory(d.runs)).catch(() => {});
  };

  useEffect(() => {
    apiFetch<{ workflows: WorkflowDef[] }>("/api/workflows").then((d) => {
      setWorkflows(d.workflows);
      if (d.workflows.length > 0) setSelected(d.workflows[0]);
    });
    apiFetch<{ properties: PropertyListing[] }>("/api/properties").then((d) => {
      setProperties(d.properties);
      if (d.properties.length > 0) setPropId(d.properties[0].id);
    });
    loadRuns();
  }, []);

  const addNodeToSelected = async (nodeType: string, label: string) => {
    if (!selected) return;
    const newId = `n${selected.nodes.length + 1}`;
    const lastId = selected.nodes.length > 0 ? selected.nodes[selected.nodes.length - 1].id : "";
    const updated: WorkflowDef = {
      ...selected,
      nodes: [...selected.nodes, { id: newId, type: nodeType, label, x: 100 + selected.nodes.length * 180, y: 140 }],
      edges: lastId ? [...selected.edges, { from: lastId, to: newId }] : selected.edges,
    };
    setSelected(updated);
  };

  const saveAsWorkflow = async () => {
    if (!selected) return;
    const res = await apiFetch<{ id: number; name: string }>("/api/workflows", {
      method: "POST",
      body: JSON.stringify({
        name: `${selected.name} (Custom)`,
        description: selected.description,
        schedule_cron: selected.schedule_cron,
        nodes: selected.nodes,
        edges: selected.edges,
      }),
    });
    const list = await apiFetch<{ workflows: WorkflowDef[] }>("/api/workflows");
    setWorkflows(list.workflows);
    const created = list.workflows.find((w) => w.id === res.id);
    if (created) setSelected(created);
  };

  const executeWorkflow = async () => {
    if (!selected) return;
    setBusy(true);
    try {
      const res = await apiFetch<{ run_id: number; status: string; logs: string[] }>(
        `/api/workflows/${selected.id}/run`,
        {
          method: "POST",
          body: JSON.stringify({ property_id: propId }),
        }
      );
      setRunLog(res);
      loadRuns();
    } finally {
      setBusy(false);
    }
  };

  const executeBulkWorkflow = async () => {
    if (!selected) return;
    setBusy(true);
    try {
      const ids = properties.slice(0, 3).map((p) => p.id);
      const res = await apiFetch<{ count: number; runs: Array<{ run_id: number; property_id: number; status: string }> }>(
        `/api/workflows/${selected.id}/run-bulk`,
        {
          method: "POST",
          body: JSON.stringify({ property_ids: ids }),
        }
      );
      setRunLog({
        run_id: res.runs[0]?.run_id || 0,
        status: "waiting_approval",
        logs: res.runs.map((r) => `Property #${r.property_id} -> Run #${r.run_id} (${r.status})`),
      });
      loadRuns();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Workflow className="w-5 h-5 text-olive-500" /> {t("auto.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("auto.sub")}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={propId ?? ""}
            onChange={(e) => setPropId(Number(e.target.value))}
            className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs max-w-[240px]"
          >
            {properties.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title}
              </option>
            ))}
          </select>
          <button
            onClick={executeWorkflow}
            disabled={busy || !selected}
            className="px-4 py-1.5 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold text-xs flex items-center gap-1.5"
          >
            <Play className="w-3.5 h-3.5" /> {busy ? t("auto.running") : t("auto.runBtn")}
          </button>
          <button
            onClick={executeBulkWorkflow}
            disabled={busy || !selected}
            className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:bg-[var(--bg-muted)] text-xs font-medium"
          >
            {t("auto.bulkBtn")}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-3 space-y-2">
          {workflows.map((wf) => (
            <button
              key={wf.id}
              onClick={() => setSelected(wf)}
              className={`w-full text-left p-3 rounded-xl border transition ${
                selected?.id === wf.id
                  ? "border-olive-500 bg-olive-500/10"
                  : "border-[var(--border-subtle)] bg-[var(--bg-panel)]"
              }`}
            >
              <div className="text-xs font-semibold">{wf.name}</div>
              <div className="text-[11px] text-[var(--text-secondary)] mt-1">{wf.description}</div>
              {wf.schedule_cron && (
                <div className="text-[10px] font-mono text-olive-400 mt-1.5">CRON: {wf.schedule_cron}</div>
              )}
            </button>
          ))}
        </div>

        <div className="lg:col-span-9 space-y-4">
          {selected && (
            <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="text-xs font-semibold flex items-center gap-1.5">
                  <GitBranch className="w-4 h-4 text-olive-500" /> {t("auto.graphTitle")}
                </div>
                <div className="flex flex-wrap gap-1.5 text-[11px]">
                  {[
                    { type: "ai_model", label: "AI Model Node" },
                    { type: "image_process", label: "Enhance / Resize" },
                    { type: "conditional", label: "Reality Lock Check" },
                    { type: "approval", label: "Approval Gate" },
                  ].map((tpl) => (
                    <button
                      key={tpl.type}
                      onClick={() => addNodeToSelected(tpl.type, tpl.label)}
                      className="px-2 py-1 rounded bg-[var(--bg-muted)] hover:bg-olive-500/20"
                    >
                      + {tpl.label}
                    </button>
                  ))}
                  <button
                    onClick={saveAsWorkflow}
                    className="px-2 py-1 rounded bg-olive-600 text-white"
                  >
                    {t("auto.saveCopy")}
                  </button>
                  <a
                    href={`${API_BASE}/api/workflows/${selected.id}/nodered-export`}
                    className="px-2 py-1 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)]"
                  >
                    Node-RED JSON
                  </a>
                  <a
                    href={`${API_BASE}/api/workflows/${selected.id}/comfyui-export`}
                    className="px-2 py-1 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)]"
                  >
                    ComfyUI JSON
                  </a>
                </div>
              </div>
              <div className="relative h-72 rounded-xl border border-dashed border-[var(--border-subtle)] bg-[var(--bg-canvas)] overflow-auto p-4">
                <div className="flex flex-wrap items-center gap-3">
                  {selected.nodes.map((node, i) => (
                    <React.Fragment key={node.id}>
                      <div className="px-3.5 py-2.5 rounded-xl border border-olive-500/40 bg-[var(--bg-panel)] shadow-sm min-w-[165px]">
                        <div className="text-[10px] uppercase tracking-wider text-olive-400 font-semibold">
                          {node.type}
                        </div>
                        <div className="text-xs font-medium mt-0.5">{node.label}</div>
                      </div>
                      {i < selected.nodes.length - 1 && (
                        <span className="text-[var(--text-secondary)] text-sm">→</span>
                      )}
                    </React.Fragment>
                  ))}
                </div>
              </div>
            </div>
          )}

          {runLog && (
            <div className="p-4 rounded-xl border border-emerald-500/30 bg-emerald-500/5 space-y-2 text-xs">
              <div className="font-semibold">
                Execution #{runLog.run_id} — Status:{" "}
                <span className="text-amber-400 uppercase">{runLog.status}</span>
              </div>
              <ul className="space-y-1 font-mono text-[11px] text-[var(--text-secondary)]">
                {runLog.logs.map((l, idx) => (
                  <li key={idx}>• {l}</li>
                ))}
              </ul>
            </div>
          )}

          {runHistory.length > 0 && (
            <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
              <div className="font-semibold">{t("auto.history", { count: runHistory.length })}</div>
              {runHistory.slice(0, 6).map((r) => (
                <div key={r.id} className="p-2 rounded bg-[var(--bg-muted)] flex justify-between">
                  <span>
                    Run #{r.id} (Workflow #{r.workflow_id}) • {r.logs[r.logs.length - 1] || ""}
                  </span>
                  <span className="text-amber-400 uppercase font-mono">{r.status}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export function SocialPlannerView() {
  const { t } = useLanguage();
  const [posts, setPosts] = useState<SocialPost[]>([]);
  const [platform, setPlatform] = useState("Instagram");
  const [title, setTitle] = useState("Sector 57 Luxury 3 BHK Showcase");
  const [caption, setCaption] = useState(
    "Verified 3 BHK Independent Floor in Sector 57, Gurgaon. Olive Estate — Your Gateway to Gurgaon Real Estate."
  );
  const [hashtags, setHashtags] = useState("#OliveEstate #GurgaonRealEstate #Sector57");
  const [scheduledFor, setScheduledFor] = useState("2026-12-15T10:30");
  const [viewMode, setViewMode] = useState<"queue" | "calendar">("queue");
  const [msg, setMsg] = useState("");

  const load = () => {
    apiFetch<{ posts: SocialPost[] }>("/api/social/posts").then((d) => setPosts(d.posts));
  };

  useEffect(() => {
    load();
  }, []);

  const createDraft = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    try {
      await apiFetch("/api/social/posts", {
        method: "POST",
        body: JSON.stringify({ platform, title, caption, hashtags, scheduled_for: scheduledFor || null }),
      });
      setMsg(t("social.queuedMsg"));
      load();
    } catch (err: unknown) {
      setMsg(err instanceof Error ? err.message : "Failed");
    }
  };

  const act = async (id: number, action: "approve" | "reject" | "publish") => {
    setMsg("");
    try {
      const res = await apiFetch<{ publish_status?: string; error_detail?: string }>(
        `/api/social/posts/${id}/${action}`,
        { method: "POST" }
      );
      if (res.error_detail) setMsg(res.error_detail);
      load();
    } catch (err: unknown) {
      setMsg(err instanceof Error ? err.message : "Action blocked");
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Calendar className="w-5 h-5 text-olive-500" /> {t("social.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("social.sub")}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setViewMode(viewMode === "queue" ? "calendar" : "queue")}
            className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:bg-[var(--bg-muted)] text-xs font-medium"
          >
            {viewMode === "queue" ? t("social.calendarView") : t("social.queueView")}
          </button>
          <a
            href={`${API_BASE}/api/social/metricool-csv`}
            className="px-3.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:bg-[var(--bg-muted)] text-xs font-medium inline-flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-gold-400" /> {t("social.exportCsv")}
          </a>
        </div>
      </div>

      {msg && (
        <div className="p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 text-xs text-amber-200 flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 shrink-0" /> {msg}
        </div>
      )}

      <form
        onSubmit={createDraft}
        className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] grid grid-cols-1 md:grid-cols-4 gap-3 text-xs"
      >
        <select
          value={platform}
          onChange={(e) => setPlatform(e.target.value)}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        >
          <option>Instagram</option>
          <option>Facebook</option>
          <option>Threads</option>
          <option>YouTube</option>
          <option>Google Business Profile</option>
          <option>LinkedIn</option>
          <option>Pinterest</option>
        </select>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder={t("social.titlePh")}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        />
        <input
          value={caption}
          onChange={(e) => setCaption(e.target.value)}
          placeholder={t("social.captionPh")}
          className="px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        />
        <div className="flex gap-2">
          <input
            type="datetime-local"
            value={scheduledFor}
            onChange={(e) => setScheduledFor(e.target.value)}
            className="flex-1 px-2 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
          <button
            type="submit"
            className="px-3 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium shrink-0"
          >
            {t("social.queueBtn")}
          </button>
        </div>
      </form>

      {viewMode === "calendar" ? (
        <div className="grid grid-cols-1 sm:grid-cols-7 gap-2 text-xs">
          {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day, idx) => (
            <div key={day} className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] min-h-[160px] space-y-2">
              <div className="font-semibold text-[var(--text-secondary)] border-b border-[var(--border-subtle)] pb-1">
                {day}
              </div>
              {posts
                .filter((_, pIdx) => pIdx % 7 === idx)
                .map((p) => (
                  <div key={p.id} className="p-2 rounded bg-[var(--bg-muted)] space-y-0.5">
                    <div className="font-semibold text-[10px] text-olive-400">{p.platform}</div>
                    <div className="truncate font-medium">{p.title}</div>
                    <div className="text-[10px] uppercase text-amber-400">{p.approval_status}</div>
                  </div>
                ))}
            </div>
          ))}
        </div>
      ) : (
      <div className="space-y-2">
        {posts.map((p) => (
          <div
            key={p.id}
            className="p-3.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs"
          >
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 rounded bg-olive-500/15 text-olive-400 font-semibold">{p.platform}</span>
                <span className="font-semibold">{p.title}</span>
                <span
                  className={`px-2 py-0.5 rounded text-[10px] uppercase font-medium ${
                    p.approval_status === "approved"
                      ? "bg-emerald-500/15 text-emerald-400"
                      : p.approval_status === "rejected"
                      ? "bg-red-500/15 text-red-400"
                      : "bg-amber-500/15 text-amber-400"
                  }`}
                >
                  {p.approval_status}
                </span>
              </div>
              <div className="text-[var(--text-secondary)]">{p.caption}</div>
              {p.error_detail && <div className="text-rose-400 text-[11px]">{p.error_detail}</div>}
            </div>
            <div className="flex items-center gap-2 shrink-0">
              {p.approval_status !== "approved" && (
                <button
                  onClick={() => act(p.id, "approve")}
                  className="px-2.5 py-1.5 rounded bg-emerald-600 hover:bg-emerald-500 text-white inline-flex items-center gap-1"
                >
                  <Check className="w-3.5 h-3.5" /> {t("social.approve")}
                </button>
              )}
              {p.approval_status === "pending_approval" && (
                <button
                  onClick={() => act(p.id, "reject")}
                  className="px-2.5 py-1.5 rounded bg-red-600/80 hover:bg-red-500 text-white inline-flex items-center gap-1"
                >
                  <X className="w-3.5 h-3.5" /> {t("social.reject")}
                </button>
              )}
              <button
                onClick={() => act(p.id, "publish")}
                className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] inline-flex items-center gap-1"
              >
                <Send className="w-3.5 h-3.5" /> {t("social.publish")}
              </button>
            </div>
          </div>
        ))}
      </div>
      )}
    </div>
  );
}
