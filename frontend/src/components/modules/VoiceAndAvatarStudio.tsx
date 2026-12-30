"use client";

import React, { useState } from "react";
import { AlertCircle, Mic, ShieldCheck, Sparkles, UserCheck, Volume2 } from "lucide-react";
import { apiFetch, mediaFileUrl } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";

export function VoiceStudioView() {
  const { t } = useLanguage();
  const [text, setText] = useState(
    "Namaste! Welcome to Olive Estate. Aaj hum dekh rahe hain Sector 57 Gurgaon mein ek spacious 3 BHK builder floor. Your Gateway to Gurgaon Real Estate."
  );
  const [voiceId, setVoiceId] = useState("en-IN-NeerjaNeural");
  const [rate, setRate] = useState("+0%");
  const [engine, setEngine] = useState("edge-tts");
  const [consentChecked, setConsentChecked] = useState(false);
  const [result, setResult] = useState<{
    asset_id: number;
    srt: string;
    engine_used: string;
    elapsed_ms: number;
  } | null>(null);
  const [enhancedId, setEnhancedId] = useState<number | null>(null);
  const [bgmId, setBgmId] = useState<number | null>(null);
  const [mixedId, setMixedId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);

  const synthesize = async () => {
    setBusy(true);
    setEnhancedId(null);
    setMixedId(null);
    try {
      const res = await apiFetch<NonNullable<typeof result>>("/api/studio/voice", {
        method: "POST",
        body: JSON.stringify({ text, voice_id: voiceId, rate, engine, title: `VO (${voiceId})` }),
      });
      setResult(res);
    } finally {
      setBusy(false);
    }
  };

  const denoiseAudio = async () => {
    if (!result) return;
    setBusy(true);
    try {
      const res = await apiFetch<{ asset_id: number }>("/api/studio/audio-enhance", {
        method: "POST",
        body: JSON.stringify({ audio_asset_id: result.asset_id, denoise: true, normalize: true }),
      });
      setEnhancedId(res.asset_id);
    } finally {
      setBusy(false);
    }
  };

  const createBgmAndMix = async () => {
    if (!result) return;
    setBusy(true);
    try {
      const bgm = await apiFetch<{ asset_id: number }>("/api/studio/generate-bgm", {
        method: "POST",
        body: JSON.stringify({ duration_sec: 14.0, mood: "warm" }),
      });
      setBgmId(bgm.asset_id);
      const mixed = await apiFetch<{ asset_id: number }>("/api/studio/audio-mix", {
        method: "POST",
        body: JSON.stringify({
          voice_asset_id: enhancedId || result.asset_id,
          bgm_asset_id: bgm.asset_id,
          bgm_volume: 0.22,
        }),
      });
      setMixedId(mixed.asset_id);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Mic className="w-5 h-5 text-olive-500" /> {t("voice.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("voice.sub")}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <label>
              {t("voice.langLabel")}
              <select
                value={voiceId}
                onChange={(e) => setVoiceId(e.target.value)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="en-IN-NeerjaNeural">Indian English / Hinglish — Neerja (Female)</option>
                <option value="en-IN-PrabhatNeural">Indian English / Hinglish — Prabhat (Male)</option>
                <option value="hi-IN-SwaraNeural">Hindi — Swara (Female)</option>
                <option value="hi-IN-MadhurNeural">Hindi — Madhur (Male)</option>
              </select>
            </label>
            <label>
              {t("voice.engineLabel")}
              <select
                value={engine}
                onChange={(e) => setEngine(e.target.value)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="edge-tts">Free Neural TTS (Preview + SRT)</option>
                <option value="sapi5-offline">Local Offline SAPI5 (Commercial Safe)</option>
              </select>
            </label>
            <label>
              {t("voice.paceLabel")}
              <select
                value={rate}
                onChange={(e) => setRate(e.target.value)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="-10%">Calm (-10%)</option>
                <option value="+0%">Natural (0%)</option>
                <option value="+10%">Energetic Reel (+10%)</option>
              </select>
            </label>
          </div>

          <textarea
            rows={4}
            value={text}
            onChange={(e) => setText(e.target.value)}
            className="w-full p-3 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />

          <div className="flex flex-wrap items-center justify-between gap-2">
            <button
              onClick={synthesize}
              disabled={busy}
              className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium flex items-center gap-1.5"
            >
              <Volume2 className="w-4 h-4" /> {busy ? t("voice.generating") : t("voice.genBtn")}
            </button>
            <span className="text-[11px] text-[var(--text-secondary)]">
              Kokoro-82M (Apache 2.0), AI4Bharat • GPU Manager
            </span>
          </div>

          {result && (
            <div className="p-3 rounded-lg bg-[var(--bg-muted)] space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-semibold">
                  Audio #{result.asset_id} ({result.engine_used})
                </span>
                <span className="text-emerald-400">{result.elapsed_ms} ms</span>
              </div>
              <audio src={mediaFileUrl(result.asset_id)} controls className="w-full h-9" />
              <div className="flex flex-wrap items-center gap-2">
                <button
                  onClick={denoiseAudio}
                  disabled={busy}
                  className="px-3 py-1 rounded bg-[var(--bg-canvas)] border border-[var(--border-subtle)] hover:bg-olive-500/15"
                >
                  {t("voice.denoise")}
                </button>
                <button
                  onClick={createBgmAndMix}
                  disabled={busy}
                  className="px-3 py-1 rounded bg-gold-500 text-olive-950 font-semibold"
                >
                  {t("voice.bgmMix")}
                </button>
                {enhancedId && <span className="text-emerald-400">Cleaned #{enhancedId}</span>}
                {bgmId && <span className="text-olive-400">BGM #{bgmId}</span>}
              </div>
              {enhancedId && <audio src={mediaFileUrl(enhancedId)} controls className="w-full h-9" />}
              {mixedId && (
                <div className="space-y-1">
                  <div className="text-[11px] font-semibold text-gold-400">Voice + BGM Master (#{mixedId})</div>
                  <audio src={mediaFileUrl(mixedId)} controls className="w-full h-9" />
                </div>
              )}
              <pre className="p-2 rounded bg-[var(--bg-canvas)] text-[11px] max-h-28 overflow-auto font-mono">
                {result.srt}
              </pre>
            </div>
          )}
        </div>

        {/* Voice Cloning Consent Policy */}
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="font-semibold flex items-center gap-1.5">
            <ShieldCheck className="w-4 h-4 text-emerald-400" /> {t("voice.cloningTitle")}
          </div>
          <p className="text-[var(--text-secondary)] leading-relaxed">
            {t("voice.cloningDesc")}
          </p>
          <label className="flex items-start gap-2 p-2.5 rounded-lg bg-[var(--bg-muted)] cursor-pointer">
            <input
              type="checkbox"
              checked={consentChecked}
              onChange={(e) => setConsentChecked(e.target.checked)}
              className="mt-0.5 accent-olive-500"
            />
            <span>{t("voice.consentLabel")}</span>
          </label>
          <button
            disabled={!consentChecked}
            className="w-full py-2 rounded-lg border border-[var(--border-subtle)] disabled:opacity-40 hover:bg-[var(--bg-muted)] font-medium"
          >
            {consentChecked ? t("voice.consentReady") : t("voice.consentLocked")}
          </button>
        </div>
      </div>
    </div>
  );
}

export function AvatarStudioView() {
  const { t } = useLanguage();
  const [presenterName, setPresenterName] = useState("Olive Digital Advisor (Synthetic)");
  const [scriptText, setScriptText] = useState(
    "Hello! Let me walk you through this verified 3 BHK builder floor in Sector 57, Gurgaon."
  );
  const [modelKey, setModelKey] = useState("musetalk-v1.5");
  const [jobRes, setJobRes] = useState<Record<string, unknown> | null>(null);

  const launchAvatarJob = async () => {
    const res = await apiFetch<Record<string, unknown>>("/api/gpu/jobs", {
      method: "POST",
      body: JSON.stringify({
        task_type: "avatar_lipsync",
        model_key: modelKey,
        payload: { presenter: presenterName, script: scriptText, synthetic_disclosure: true },
      }),
    });
    setJobRes(res);
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <UserCheck className="w-5 h-5 text-olive-500" /> {t("avatar.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("avatar.sub")}
        </p>
      </div>

      <div className="p-3 rounded-xl border border-amber-500/30 bg-amber-500/10 text-xs text-amber-300 flex items-center gap-2">
        <AlertCircle className="w-4 h-4 shrink-0" />
        {t("avatar.disclosure")}
      </div>

      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs max-w-3xl">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <label>
            {t("avatar.presenterLabel")}
            <input
              value={presenterName}
              onChange={(e) => setPresenterName(e.target.value)}
              className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            {t("avatar.engineLabel")}
            <select
              value={modelKey}
              onChange={(e) => setModelKey(e.target.value)}
              className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              <option value="musetalk-v1.5">MuseTalk v1.5 (MIT — Lip Sync)</option>
              <option value="liveportrait-mediapipe">LivePortrait + MediaPipe (MIT Safe)</option>
            </select>
          </label>
        </div>
        <label className="block">
          {t("avatar.scriptLabel")}
          <textarea
            rows={3}
            value={scriptText}
            onChange={(e) => setScriptText(e.target.value)}
            className="w-full mt-1 p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
        </label>
        <button
          onClick={launchAvatarJob}
          className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-medium flex items-center gap-1.5"
        >
          <Sparkles className="w-3.5 h-3.5" /> {t("avatar.queueBtn")}
        </button>

        {jobRes && (
          <div className="p-3 rounded-lg bg-[var(--bg-muted)] space-y-1">
            <div>
              Job: <span className="font-mono">{String(jobRes.job_key)}</span> • Status:{" "}
              <strong>{String(jobRes.status)}</strong>
            </div>
            {Boolean(jobRes.error_message) && <div className="text-amber-300">{String(jobRes.error_message)}</div>}
          </div>
        )}
      </div>
    </div>
  );
}
