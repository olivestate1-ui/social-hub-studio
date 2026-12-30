"use client";

import React, { useEffect, useState } from "react";
import {
  Bot,
  Brain,
  CheckCircle2,
  Cpu,
  History,
  Maximize2,
  MessageSquare,
  Mic,
  Minimize2,
  Plus,
  Send,
  ShieldCheck,
  Sparkles,
  Trash2,
  X,
} from "lucide-react";
import { apiFetch, mediaFileUrl } from "@/lib/api";
import { STUDIO_LANGUAGES, type StudioLanguage } from "@/lib/i18n";
import { useLanguage } from "@/lib/LanguageContext";
import type { MediaAsset, PropertyListing } from "@/lib/types";

interface ChatMsg {
  id: number;
  role: "user" | "assistant";
  content: string;
  agent_plan?: string[];
  execution_steps?: Array<{ agent: string; status: string; detail: string }>;
  qc_report?: {
    qc_status?: string;
    flagged_count?: number;
    checks?: Array<{ check: string; status: string; detail: string }>;
  };
  generated_assets?: Array<{ id: number; title: string; media_type: string }>;
  provider_used?: string;
  requires_confirmation?: boolean;
  confirmed?: boolean;
}

interface LLMProvider {
  id: number;
  slug: string;
  name: string;
  status: string;
  requires_card: boolean;
  default_model: string;
  models_supported: string[];
  has_key: boolean;
  quota_remaining_pct: number;
  success_count: number;
  failure_count: number;
  notes: string;
  last_error: string;
}

interface MemoryItem {
  id: number;
  scope: string;
  memory_key: string;
  memory_value: string;
  approved_count: number;
}

export function AssistantPanel({
  open,
  onClose,
  activeModule,
}: {
  open: boolean;
  onClose: () => void;
  activeModule: string;
}) {
  const { lang, setLang, speechLang, t } = useLanguage();
  const [tab, setTab] = useState<"chat" | "history" | "memory" | "agents">("chat");
  const [wide, setWide] = useState(false);
  const [convId, setConvId] = useState<number | null>(null);
  const [conversations, setConversations] = useState<Array<{ id: number; title: string; updated_at: string }>>([]);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [listening, setListening] = useState(false);

  const [properties, setProperties] = useState<PropertyListing[]>([]);
  const [assets, setAssets] = useState<MediaAsset[]>([]);
  const [selectedPropId, setSelectedPropId] = useState<number | null>(null);
  const [selectedAssetId, setSelectedAssetId] = useState<number | null>(null);
  const [preferredLLM, setPreferredLLM] = useState("");

  const [agents, setAgents] = useState<Array<{ id: string; name: string; role: string }>>([]);
  const [providers, setProviders] = useState<LLMProvider[]>([]);
  const [keyInputs, setKeyInputs] = useState<Record<string, string>>({});
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [memKey, setMemKey] = useState("");
  const [memVal, setMemVal] = useState("");
  const [memScope, setMemScope] = useState("style");

  const loadMeta = () => {
    apiFetch<{ properties: PropertyListing[] }>("/api/properties").then((d) => {
      setProperties(d.properties);
      if (!selectedPropId && d.properties.length > 0) setSelectedPropId(d.properties[0].id);
    }).catch(() => {});
    apiFetch<{ assets: MediaAsset[] }>("/api/media?limit=30").then((d) => setAssets(d.assets)).catch(() => {});
    apiFetch<{ conversations: typeof conversations }>("/api/assistant/conversations").then((d) => setConversations(d.conversations)).catch(() => {});
    apiFetch<{ agents: typeof agents }>("/api/assistant/agents").then((d) => setAgents(d.agents)).catch(() => {});
    apiFetch<{ providers: LLMProvider[] }>("/api/assistant/providers").then((d) => setProviders(d.providers)).catch(() => {});
    apiFetch<{ memories: MemoryItem[] }>("/api/assistant/memory").then((d) => setMemories(d.memories)).catch(() => {});
  };

  useEffect(() => {
    if (open) loadMeta();
  }, [open]);

  const sendMessage = async (textOverride?: string) => {
    const text = (textOverride ?? input).trim();
    if (!text || busy) return;
    setInput("");
    const tempUser: ChatMsg = { id: Date.now(), role: "user", content: text };
    setMessages((m) => [...m, tempUser]);
    setBusy(true);
    try {
      const res = await apiFetch<{ conversation_id: number; message: ChatMsg }>("/api/assistant/chat", {
        method: "POST",
        body: JSON.stringify({
          conversation_id: convId,
          message: `${text}`,
          property_id: selectedPropId,
          asset_id: selectedAssetId,
          preferred_llm: preferredLLM,
          language: lang,
        }),
      });
      setConvId(res.conversation_id);
      setMessages((m) => [...m, res.message]);
      loadMeta();
    } catch (e: unknown) {
      setMessages((m) => [
        ...m,
        { id: Date.now() + 1, role: "assistant", content: e instanceof Error ? e.message : "Assistant error" },
      ]);
    } finally {
      setBusy(false);
    }
  };

  const startVoiceCommand = () => {
    const w = window as unknown as {
      SpeechRecognition?: new () => {
        lang: string;
        onresult: (ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onend: () => void;
        start: () => void;
      };
      webkitSpeechRecognition?: new () => {
        lang: string;
        onresult: (ev: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
        onend: () => void;
        start: () => void;
      };
    };
    const SR = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!SR) {
      setInput(t("asst.cmd1"));
      return;
    }
    const rec = new SR();
    rec.lang = speechLang;
    setListening(true);
    rec.onresult = (ev) => {
      const transcript = ev.results[0][0].transcript;
      setInput(transcript);
    };
    rec.onend = () => setListening(false);
    rec.start();
  };

  const openConversation = async (id: number) => {
    setConvId(id);
    const res = await apiFetch<{ messages: ChatMsg[] }>(`/api/assistant/conversations/${id}/messages`);
    setMessages(res.messages);
    setTab("chat");
  };

  const confirmAction = async (msgId: number) => {
    const res = await apiFetch<{ detail: string }>(`/api/assistant/confirm/${msgId}`, { method: "POST" });
    setMessages((prev) =>
      prev.map((m) => (m.id === msgId ? { ...m, confirmed: true, content: `${m.content}\n\n✅ ${res.detail}` } : m))
    );
  };

  const saveProviderKey = async (slug: string) => {
    await apiFetch(`/api/assistant/providers/${slug}/configure`, {
      method: "POST",
      body: JSON.stringify({ api_key: keyInputs[slug] || "" }),
    });
    loadMeta();
  };

  const saveMemory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!memKey.trim() || !memVal.trim()) return;
    await apiFetch("/api/assistant/memory", {
      method: "POST",
      body: JSON.stringify({ scope: memScope, memory_key: memKey, memory_value: memVal }),
    });
    setMemKey("");
    setMemVal("");
    loadMeta();
  };

  const deleteMemory = async (id: number) => {
    await apiFetch(`/api/assistant/memory/${id}`, { method: "DELETE" });
    loadMeta();
  };

  if (!open) return null;

  return (
    <div
      className={`fixed top-0 right-0 z-50 h-screen ${
        wide ? "w-full max-w-4xl" : "w-full max-w-[470px]"
      } border-l border-[var(--border-subtle)] bg-[var(--bg-panel)] shadow-2xl flex flex-col`}
    >
      {/* Header */}
      <div className="px-4 h-14 border-b border-[var(--border-subtle)] flex items-center justify-between">
        <div className="flex items-center gap-2 min-w-0">
          <div className="w-7 h-7 rounded-lg bg-olive-600 text-gold-400 flex items-center justify-center">
            <Bot className="w-4 h-4" />
          </div>
          <div className="min-w-0">
            <div className="text-xs font-semibold truncate">{t("asst.title")}</div>
            <div className="text-[10px] text-emerald-400 truncate">
              11 Agents • {STUDIO_LANGUAGES.find((l) => l.id === lang)?.label} • {activeModule}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => {
              setConvId(null);
              setMessages([]);
              setTab("chat");
            }}
            title={t("asst.newChat")}
            className="p-1.5 rounded hover:bg-[var(--bg-muted)] text-[var(--text-secondary)]"
          >
            <Plus className="w-4 h-4" />
          </button>
          <button
            onClick={() => setWide((w) => !w)}
            title={t("asst.toggleWidth")}
            className="p-1.5 rounded hover:bg-[var(--bg-muted)] text-[var(--text-secondary)]"
          >
            {wide ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>
          <button
            onClick={onClose}
            title={t("common.close")}
            className="p-1.5 rounded hover:bg-[var(--bg-muted)] text-[var(--text-secondary)]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="grid grid-cols-4 border-b border-[var(--border-subtle)] text-[11px] font-medium">
        {[
          { id: "chat" as const, label: t("asst.tabChat"), icon: MessageSquare },
          { id: "history" as const, label: t("asst.tabHistory"), icon: History },
          { id: "memory" as const, label: t("asst.tabMemory"), icon: Brain },
          { id: "agents" as const, label: t("asst.tabAgents"), icon: Cpu },
        ].map((tabItem) => (
          <button
            key={tabItem.id}
            onClick={() => setTab(tabItem.id)}
            className={`py-2 flex items-center justify-center gap-1 border-b-2 transition ${
              tab === tabItem.id
                ? "border-olive-500 text-olive-400 bg-olive-500/5"
                : "border-transparent text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            }`}
          >
            <tabItem.icon className="w-3.5 h-3.5" /> {tabItem.label}
          </button>
        ))}
      </div>

      {/* Body */}
      {tab === "chat" && (
        <>
          {/* Context Bar */}
          <div className="p-2.5 border-b border-[var(--border-subtle)] bg-[var(--bg-canvas)] grid grid-cols-4 gap-1.5 text-[11px]">
            <select
              value={lang}
              onChange={(e) => setLang(e.target.value as StudioLanguage)}
              className="px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)] truncate font-medium"
            >
              {STUDIO_LANGUAGES.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.label}
                </option>
              ))}
            </select>
            <select
              value={selectedPropId ?? ""}
              onChange={(e) => setSelectedPropId(e.target.value ? Number(e.target.value) : null)}
              className="px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)] truncate"
            >
              <option value="">{t("asst.autoProperty")}</option>
              {properties.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
            <select
              value={selectedAssetId ?? ""}
              onChange={(e) => setSelectedAssetId(e.target.value ? Number(e.target.value) : null)}
              className="px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)] truncate"
            >
              <option value="">{t("asst.attachAsset")}</option>
              {assets.map((a) => (
                <option key={a.id} value={a.id}>
                  #{a.id} {a.title}
                </option>
              ))}
            </select>
            <select
              value={preferredLLM}
              onChange={(e) => setPreferredLLM(e.target.value)}
              className="px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)] truncate"
            >
              <option value="">{t("asst.autoLlm")}</option>
              {providers
                .filter((p) => !p.requires_card)
                .map((p) => (
                  <option key={p.slug} value={p.slug}>
                    {p.name}
                  </option>
                ))}
            </select>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-3 space-y-3 text-xs">
            {messages.length === 0 && (
              <div className="space-y-3 pt-4">
                <div className="p-3 rounded-xl border border-olive-500/25 bg-olive-500/5 space-y-1">
                  <div className="font-semibold flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4 text-gold-400" /> {t("asst.welcomeTitle")}
                  </div>
                  <p className="text-[11px] text-[var(--text-secondary)]">
                    {t("asst.welcomeBody")}
                  </p>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {[
                    t("asst.cmd1"),
                    t("asst.cmd2"),
                    t("asst.cmd3"),
                    t("asst.cmd4"),
                    t("asst.cmd5"),
                    t("asst.cmd6"),
                    t("asst.cmd7"),
                  ].map((cmd) => (
                    <button
                      key={cmd}
                      onClick={() => sendMessage(cmd)}
                      className="text-left px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-muted)] hover:border-olive-500/60 text-[11px]"
                    >
                      {cmd}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((m) => (
              <div
                key={m.id}
                className={`rounded-xl p-3 space-y-2 ${
                  m.role === "user"
                    ? "bg-olive-600 text-white ml-8"
                    : "bg-[var(--bg-muted)] border border-[var(--border-subtle)] mr-3"
                }`}
              >
                <div className="whitespace-pre-wrap leading-relaxed">{m.content}</div>

                {m.agent_plan && m.agent_plan.length > 0 && (
                  <div className="flex flex-wrap gap-1 pt-1">
                    {m.agent_plan.map((ag) => (
                      <span key={ag} className="px-1.5 py-0.5 rounded bg-olive-500/15 text-olive-400 text-[10px]">
                        {ag}
                      </span>
                    ))}
                  </div>
                )}

                {m.execution_steps && m.execution_steps.length > 0 && (
                  <div className="space-y-1 text-[10px] text-[var(--text-secondary)] border-t border-[var(--border-subtle)] pt-1.5">
                    {m.execution_steps.map((st, idx) => (
                      <div key={idx}>
                        • <strong>{st.agent}</strong> [{st.status}]: {st.detail}
                      </div>
                    ))}
                  </div>
                )}

                {m.qc_report && m.qc_report.qc_status && (
                  <div className="p-2 rounded bg-[var(--bg-canvas)] text-[10px] flex items-center justify-between">
                    <span className="inline-flex items-center gap-1 font-semibold text-emerald-400">
                      <CheckCircle2 className="w-3 h-3" /> QC Audit: {m.qc_report.qc_status.toUpperCase()}
                    </span>
                    <span>{m.provider_used}</span>
                  </div>
                )}

                {m.generated_assets && m.generated_assets.length > 0 && (
                  <div className="grid grid-cols-1 gap-2 pt-1">
                    {m.generated_assets.map((ga) => (
                      <div key={ga.id} className="rounded-lg overflow-hidden border border-[var(--border-subtle)] bg-black/20 p-1.5">
                        <div className="text-[10px] font-medium mb-1 truncate">#{ga.id} {ga.title}</div>
                        {ga.media_type === "image" && (
                          <img src={mediaFileUrl(ga.id)} alt={ga.title} className="max-h-44 w-full object-contain rounded" />
                        )}
                        {ga.media_type === "video" && (
                          <video src={mediaFileUrl(ga.id)} controls className="max-h-48 w-full rounded bg-black" />
                        )}
                        {ga.media_type === "audio" && (
                          <audio src={mediaFileUrl(ga.id)} controls className="w-full h-8" />
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {m.requires_confirmation && !m.confirmed && (
                  <button
                    onClick={() => confirmAction(m.id)}
                    className="px-3 py-1.5 rounded-lg bg-gold-500 text-olive-950 font-semibold text-[11px]"
                  >
                    {t("asst.confirmAction")}
                  </button>
                )}
              </div>
            ))}
            {busy && <div className="text-[11px] text-olive-400 animate-pulse">{t("asst.executing")}</div>}
          </div>

          {/* Input */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="p-3 border-t border-[var(--border-subtle)] flex items-center gap-2"
          >
            <button
              type="button"
              onClick={startVoiceCommand}
              title={t("asst.voiceTooltip")}
              className={`p-2 rounded-lg border border-[var(--border-subtle)] ${
                listening ? "bg-red-500/20 text-red-400" : "hover:bg-[var(--bg-muted)]"
              }`}
            >
              <Mic className="w-4 h-4" />
            </button>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={t("asst.inputPlaceholder")}
              className="flex-1 px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
            />
            <button
              type="submit"
              disabled={busy || !input.trim()}
              className="p-2 rounded-lg bg-olive-600 hover:bg-olive-500 disabled:opacity-40 text-white"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </>
      )}

      {tab === "history" && (
        <div className="flex-1 overflow-y-auto p-3 space-y-2 text-xs">
          {conversations.length === 0 ? (
            <div className="text-[var(--text-secondary)]">{t("asst.noHistory")}</div>
          ) : (
            conversations.map((c) => (
              <button
                key={c.id}
                onClick={() => openConversation(c.id)}
                className="w-full text-left p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] hover:border-olive-500/50"
              >
                <div className="font-medium truncate">{c.title}</div>
                <div className="text-[10px] text-[var(--text-secondary)]">{new Date(c.updated_at).toLocaleString()}</div>
              </button>
            ))
          )}
        </div>
      )}

      {tab === "memory" && (
        <div className="flex-1 overflow-y-auto p-3 space-y-3 text-xs">
          <form onSubmit={saveMemory} className="p-3 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] space-y-2">
            <div className="font-semibold">{t("asst.addMemoryTitle")}</div>
            <div className="grid grid-cols-2 gap-2">
              <select
                value={memScope}
                onChange={(e) => setMemScope(e.target.value)}
                className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
              >
                <option value="company">Company Branding</option>
                <option value="style">Approved Style</option>
                <option value="user">User Preference</option>
                <option value="workflow">Workflow Rule</option>
              </select>
              <input
                value={memKey}
                onChange={(e) => setMemKey(e.target.value)}
                placeholder={t("asst.memKeyPlaceholder")}
                className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
              />
            </div>
            <input
              value={memVal}
              onChange={(e) => setMemVal(e.target.value)}
              placeholder={t("asst.memValPlaceholder")}
              className="w-full px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
            />
            <button type="submit" className="px-3 py-1.5 rounded bg-olive-600 text-white font-medium">
              {t("asst.saveMemory")}
            </button>
          </form>

          {memories.map((mem) => (
            <div key={mem.id} className="p-2.5 rounded-lg bg-[var(--bg-muted)] space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] text-olive-400">
                  [{mem.scope}] {mem.memory_key}
                </span>
                <button onClick={() => deleteMemory(mem.id)} className="text-[var(--text-secondary)] hover:text-red-400">
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
              <div>{mem.memory_value}</div>
            </div>
          ))}
        </div>
      )}

      {tab === "agents" && (
        <div className="flex-1 overflow-y-auto p-3 space-y-4 text-xs">
          <div className="space-y-2">
            <div className="font-semibold flex items-center gap-1.5">
              <ShieldCheck className="w-4 h-4 text-emerald-400" /> {t("asst.freeLlmTitle")}
            </div>
            {providers.map((p) => (
              <div key={p.id} className="p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-semibold">{p.name}</span>
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] ${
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
                <div className="text-[10px] text-[var(--text-secondary)]">{p.notes}</div>
                {!p.requires_card && (p.slug === "gemini-free" || p.slug === "groq-free") && (
                  <div className="flex gap-1.5 pt-1">
                    <input
                      type="password"
                      value={keyInputs[p.slug] || ""}
                      onChange={(e) => setKeyInputs((k) => ({ ...k, [p.slug]: e.target.value }))}
                      placeholder={p.has_key ? "Free API key saved (encrypted)" : "Paste free API key (no card)"}
                      className="flex-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
                    />
                    <button onClick={() => saveProviderKey(p.slug)} className="px-2.5 py-1 rounded bg-olive-600 text-white">
                      {t("common.save")}
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="space-y-1.5">
            <div className="font-semibold">{t("asst.agentsHeading")}</div>
            {agents.map((a) => (
              <div key={a.id} className="p-2 rounded bg-[var(--bg-muted)]">
                <div className="font-semibold">{a.name}</div>
                <div className="text-[10px] text-[var(--text-secondary)]">{a.role}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
