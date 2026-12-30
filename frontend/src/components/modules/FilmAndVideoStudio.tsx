"use client";

import React, { useEffect, useState } from "react";
import { Clapperboard, Film, Play, Scissors, Sliders, Sparkles, Upload } from "lucide-react";
import { API_BASE, apiFetch, mediaFileUrl } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";
import type { MediaAsset } from "@/lib/types";

export function FilmStudioView() {
  const { t } = useLanguage();
  const [prompt, setPrompt] = useState(
    "Slow architectural dolly-in across a sunlit Gurgaon builder floor living room, preserving exact window layout"
  );
  const [negPrompt, setNegPrompt] = useState("distorted walls, extra furniture, swimming pool, unrealistic sky");
  const [modelKey, setModelKey] = useState("wan2.1-t2v-1.3b");
  const [cameraMove, setCameraMove] = useState("Slow Dolly Push-In");
  const [aspect, setAspect] = useState("9:16");
  const [preset, setPreset] = useState("Architectural Daylight");
  const [filmMode, setFilmMode] = useState<"text_to_video" | "image_to_video" | "clip_extend">("text_to_video");
  const [refImages, setRefImages] = useState<MediaAsset[]>([]);
  const [firstFrameId, setFirstFrameId] = useState<number | null>(null);
  const [lastFrameId, setLastFrameId] = useState<number | null>(null);
  const [recentJobs, setRecentJobs] = useState<Array<{ id: number; job_key: string; status: string; provider_slug: string }>>([]);
  const [scenes, setScenes] = useState<Array<{ id: number; title: string; prompt: string; camera: string }>>([
    { id: 1, title: "Scene 1 — Living Room Reveal", prompt: "Warm morning light through balcony", camera: "Pan Right" },
    { id: 2, title: "Scene 2 — Modular Kitchen", prompt: "Clean architectural framing", camera: "Slow Dolly In" },
  ]);
  const [jobResult, setJobResult] = useState<Record<string, unknown> | null>(null);
  const [cpuVideoId, setCpuVideoId] = useState<number | null>(null);
  const [cpuBusy, setCpuBusy] = useState(false);
  const [err, setErr] = useState("");

  useEffect(() => {
    apiFetch<{ assets: MediaAsset[] }>("/api/media?media_type=image&limit=40").then((d) => {
      setRefImages(d.assets);
      const preferred = d.assets.find((a) => a.category === "property") || d.assets[0];
      if (preferred) setFirstFrameId(preferred.id);
    }).catch(() => {});
    apiFetch<{ jobs: typeof recentJobs }>("/api/gpu/jobs").then((d) => setRecentJobs(d.jobs.slice(0, 5))).catch(() => {});
  }, []);

  const renderInstantCpuClip = async () => {
    const ids = [firstFrameId, lastFrameId].filter((x): x is number => x !== null);
    if (ids.length === 0) {
      setErr(t("film.errNoRef"));
      return;
    }
    setErr("");
    setCpuBusy(true);
    try {
      const res = await apiFetch<{ asset_id: number; duration_sec: number }>("/api/studio/reel", {
        method: "POST",
        body: JSON.stringify({
          asset_ids: ids,
          title: prompt.slice(0, 36) || "Olive AI Film Scene",
          subtitle_lines: [`${cameraMove} • ${preset}`, "Olive Estate • Verified Media"],
          aspect,
          seconds_per_slide: 3.0,
          fps: 24,
          output_format: "mp4",
        }),
      });
      setCpuVideoId(res.asset_id);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : t("film.errCpuFail"));
    } finally {
      setCpuBusy(false);
    }
  };

  const dispatchScene = async () => {
    setErr("");
    try {
      const res = await apiFetch<Record<string, unknown>>("/api/gpu/jobs", {
        method: "POST",
        body: JSON.stringify({
          task_type: filmMode,
          model_key: modelKey,
          payload: {
            prompt: `${prompt} | Camera: ${cameraMove} | Preset: ${preset}`,
            negative_prompt: negPrompt,
            aspect,
            first_frame_asset_id: firstFrameId,
            last_frame_asset_id: lastFrameId,
          },
        }),
      });
      setJobResult(res);
      apiFetch<{ jobs: typeof recentJobs }>("/api/gpu/jobs").then((d) => setRecentJobs(d.jobs.slice(0, 5))).catch(() => {});
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : t("film.errDispatchFail"));
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <Clapperboard className="w-5 h-5 text-olive-500" /> {t("film.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("film.sub")}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="text-[11px] text-[var(--text-secondary)]">{t("film.modelLabel")}</label>
              <select
                value={modelKey}
                onChange={(e) => setModelKey(e.target.value)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
              >
                <option value="wan2.1-t2v-1.3b">Wan 2.1 (1.3B Apache 2.0)</option>
                <option value="ltx-video-2b">LTX-Video 2B (Apache 2.0)</option>
                <option value="wan2.2-14b-fp8">Wan 2.2 14B FP8 (Apache 2.0)</option>
                <option value="hunyuan-video-fp8">HunyuanVideo 13B FP8 (24GB+)</option>
              </select>
            </div>
            <div>
              <label className="text-[11px] text-[var(--text-secondary)]">{t("film.cameraLabel")}</label>
              <select
                value={cameraMove}
                onChange={(e) => setCameraMove(e.target.value)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
              >
                <option>Slow Dolly Push-In</option>
                <option>Smooth Gimbal Pan</option>
                <option>Architectural Tilt-Up</option>
                <option>Locked Tripod Static</option>
              </select>
            </div>
            <div>
              <label className="text-[11px] text-[var(--text-secondary)]">{t("film.aspectPreset")}</label>
              <div className="flex gap-2 mt-1">
                <select
                  value={aspect}
                  onChange={(e) => setAspect(e.target.value)}
                  className="w-24 px-2 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
                >
                  <option>9:16</option>
                  <option>16:9</option>
                  <option>1:1</option>
                </select>
                <select
                  value={preset}
                  onChange={(e) => setPreset(e.target.value)}
                  className="flex-1 px-2 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
                >
                  <option>Architectural Daylight</option>
                  <option>Golden Hour Warm</option>
                  <option>Documentary Clean</option>
                </select>
              </div>
            </div>
          </div>

          <div>
            <label className="text-[11px] text-[var(--text-secondary)]">{t("film.promptLabel")}</label>
            <textarea
              rows={3}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="w-full mt-1 p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
            />
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
            <label>
              {t("film.modeLabel")}
              <select
                value={filmMode}
                onChange={(e) => setFilmMode(e.target.value as typeof filmMode)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="text_to_video">Text-to-Video</option>
                <option value="image_to_video">Image-to-Video (Reference)</option>
                <option value="clip_extend">Clip Extension</option>
              </select>
            </label>
            <label>
              {t("film.firstFrame")}
              <select
                value={firstFrameId ?? ""}
                onChange={(e) => setFirstFrameId(e.target.value ? Number(e.target.value) : null)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="">None (Text only)</option>
                {refImages.map((im) => (
                  <option key={im.id} value={im.id}>
                    #{im.id} {im.title}
                  </option>
                ))}
              </select>
            </label>
            <label>
              {t("film.lastFrame")}
              <select
                value={lastFrameId ?? ""}
                onChange={(e) => setLastFrameId(e.target.value ? Number(e.target.value) : null)}
                className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="">None (Auto end)</option>
                {refImages.map((im) => (
                  <option key={im.id} value={im.id}>
                    #{im.id} {im.title}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div>
            <label className="text-[11px] text-[var(--text-secondary)]">{t("film.negPrompt")}</label>
            <input
              value={negPrompt}
              onChange={(e) => setNegPrompt(e.target.value)}
              className="w-full mt-1 px-2.5 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
            />
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              onClick={renderInstantCpuClip}
              disabled={cpuBusy}
              className="px-4 py-2 rounded-lg bg-gold-500 hover:bg-gold-400 disabled:opacity-50 text-olive-950 text-xs font-semibold flex items-center gap-2"
            >
              <Play className="w-4 h-4" /> {cpuBusy ? t("film.renderingCpu") : t("film.renderCpuBtn")}
            </button>
            <button
              onClick={dispatchScene}
              className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-xs font-medium flex items-center gap-2"
            >
              <Sparkles className="w-4 h-4" /> {t("film.exportGpuBtn")}
            </button>
          </div>

          {cpuVideoId && (
            <div className="p-3 rounded-lg border border-emerald-500/30 bg-emerald-500/5 space-y-2 text-xs">
              <div className="font-semibold text-emerald-400">
                {t("film.videoReady", { id: cpuVideoId })}
              </div>
              <video key={cpuVideoId} src={mediaFileUrl(cpuVideoId)} controls className="w-full max-h-72 rounded-lg bg-black" />
            </div>
          )}

          {err && <div className="text-xs text-red-400">{err}</div>}
          {jobResult && (
            <div className="p-3 rounded-lg bg-[var(--bg-muted)] text-xs space-y-1.5">
              <div className="font-semibold">
                Notebook: <span className="font-mono">{String(jobResult.job_key)}</span> • {t("common.status")}:{" "}
                <span className="text-amber-400 uppercase">{String(jobResult.status)}</span>
              </div>
              <div className="text-[var(--text-secondary)]">
                Free GPU: {String(jobResult.provider_slug)}
              </div>
              {Boolean(jobResult.has_notebook) && (
                <a
                  href={`${API_BASE}/api/gpu/jobs/${String(
                    jobResult.id
                  )}/notebook`}
                  className="inline-block px-3 py-1.5 rounded bg-gold-500 text-olive-950 font-semibold mt-1"
                >
                  {t("film.downloadNotebook")}
                </a>
              )}
            </div>
          )}
        </div>

        {/* Storyboard Timeline */}
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold">{t("film.storyboard")}</h2>
            <button
              onClick={() =>
                setScenes((s) => [
                  ...s,
                  { id: s.length + 1, title: `Scene ${s.length + 1}`, prompt: "Balcony exterior view", camera: "Static" },
                ])
              }
              className="text-xs px-2 py-1 rounded bg-[var(--bg-muted)] hover:bg-olive-500/20"
            >
              {t("film.addScene")}
            </button>
          </div>
          <div className="space-y-2">
            {scenes.map((sc) => (
              <div key={sc.id} className="p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs">
                <div className="font-semibold">{sc.title}</div>
                <div className="text-[11px] text-[var(--text-secondary)]">{sc.prompt}</div>
                <div className="text-[10px] text-olive-400 mt-1">Camera: {sc.camera}</div>
              </div>
            ))}
          </div>
          {recentJobs.length > 0 && (
            <div className="pt-2 border-t border-[var(--border-subtle)] space-y-1.5 text-[11px]">
              <div className="font-semibold">{t("film.history")}</div>
              {recentJobs.map((j) => (
                <div key={j.id} className="flex justify-between text-[var(--text-secondary)]">
                  <span className="font-mono truncate max-w-[140px]">{j.job_key}</span>
                  <span className="text-amber-400">{j.status}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export function VideoEditorView() {
  const { t } = useLanguage();
  const [videos, setVideos] = useState<MediaAsset[]>([]);
  const [audios, setAudios] = useState<MediaAsset[]>([]);
  const [selectedVideoId, setSelectedVideoId] = useState<number | null>(null);
  const [mergeClipIds, setMergeClipIds] = useState<number[]>([]);
  const [selectedAudioId, setSelectedAudioId] = useState<number | null>(null);
  const [trimStart, setTrimStart] = useState(0);
  const [trimDuration, setTrimDuration] = useState(8);
  const [speed, setSpeed] = useState(1.0);
  const [brightness, setBrightness] = useState(0.0);
  const [contrast, setContrast] = useState(1.05);
  const [saturation, setSaturation] = useState(1.05);
  const [resolution, setResolution] = useState("720p");
  const [format, setFormat] = useState("mp4");
  const [stabilize, setStabilize] = useState(false);
  const [cropAspect, setCropAspect] = useState("original");
  const [watermarkText, setWatermarkText] = useState("OLIVE ESTATE | GURGAON");
  const [chromaKey, setChromaKey] = useState("");
  const [history, setHistory] = useState<Array<{ speed: number; brightness: number; contrast: number; saturation: number }>>([]);
  const [redoStack, setRedoStack] = useState<Array<{ speed: number; brightness: number; contrast: number; saturation: number }>>([]);
  const [exportedId, setExportedId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  const pushHistory = () => {
    setHistory((h) => [...h.slice(-15), { speed, brightness, contrast, saturation }]);
    setRedoStack([]);
  };

  const undo = () => {
    if (history.length === 0) return;
    const prev = history[history.length - 1];
    setRedoStack((r) => [...r, { speed, brightness, contrast, saturation }]);
    setHistory((h) => h.slice(0, -1));
    setSpeed(prev.speed);
    setBrightness(prev.brightness);
    setContrast(prev.contrast);
    setSaturation(prev.saturation);
  };

  const redo = () => {
    if (redoStack.length === 0) return;
    const next = redoStack[redoStack.length - 1];
    setHistory((h) => [...h, { speed, brightness, contrast, saturation }]);
    setRedoStack((r) => r.slice(0, -1));
    setSpeed(next.speed);
    setBrightness(next.brightness);
    setContrast(next.contrast);
    setSaturation(next.saturation);
  };

  const applyTemplate = (preset: string) => {
    pushHistory();
    if (preset === "reel") {
      setCropAspect("9:16");
      setSpeed(1.1);
      setContrast(1.08);
      setSaturation(1.12);
    } else if (preset === "luxury") {
      setCropAspect("original");
      setSpeed(0.9);
      setBrightness(0.03);
      setContrast(1.1);
      setSaturation(1.08);
    } else {
      setCropAspect("original");
      setSpeed(1.0);
      setBrightness(0.0);
      setContrast(1.0);
      setSaturation(1.0);
    }
  };

  useEffect(() => {
    apiFetch<{ assets: MediaAsset[] }>("/api/media?media_type=video&limit=60").then((d) => {
      setVideos(d.assets);
      if (d.assets.length > 0) setSelectedVideoId(d.assets[0].id);
    });
    apiFetch<{ assets: MediaAsset[] }>("/api/media?media_type=audio&limit=40").then((d) => {
      setAudios(d.assets);
    });
  }, []);

  const toggleMergeClip = (id: number) => {
    setMergeClipIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const autosaveProject = async () => {
    await apiFetch("/api/projects/1", {
      method: "PATCH",
      body: JSON.stringify({
        timeline_state: {
          clip_ids: mergeClipIds.length > 0 ? mergeClipIds : selectedVideoId ? [selectedVideoId] : [],
          trimStart,
          trimDuration,
          speed,
          brightness,
          contrast,
          saturation,
          cropAspect,
          stabilize,
        },
      }),
    }).catch(() => {});
    setMsg(t("editor.savedToast"));
  };

  const exportTimeline = async () => {
    const activeClips = mergeClipIds.length > 0 ? mergeClipIds : selectedVideoId ? [selectedVideoId] : [];
    if (activeClips.length === 0) return;
    setBusy(true);
    setMsg(t("editor.msgRendering", { count: activeClips.length }));
    try {
      const res = await apiFetch<{ asset_id: number; elapsed_ms: number; file_size_bytes: number }>(
        "/api/studio/video-edit",
        {
          method: "POST",
          body: JSON.stringify({
            clip_asset_ids: activeClips,
            trim_start: trimStart,
            trim_duration: trimDuration,
            speed,
            brightness,
            contrast,
            saturation,
            stabilize,
            crop_aspect: cropAspect,
            chroma_key_hex: chromaKey,
            watermark_text: watermarkText,
            resolution,
            output_format: format,
            audio_asset_id: selectedAudioId,
            title: `Olive Cut (${resolution})`,
          }),
        }
      );
      setExportedId(res.asset_id);
      setMsg(t("editor.msgExported", { fmt: format.toUpperCase(), kb: Math.round(res.file_size_bytes / 1024), ms: res.elapsed_ms }));
    } catch (e: unknown) {
      setMsg(e instanceof Error ? e.message : t("editor.msgExportErr"));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Film className="w-5 h-5 text-olive-500" /> {t("editor.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("editor.sub")}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={undo}
            disabled={history.length === 0}
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] disabled:opacity-40 text-xs"
          >
            {t("editor.undo")}
          </button>
          <button
            onClick={redo}
            disabled={redoStack.length === 0}
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] disabled:opacity-40 text-xs"
          >
            {t("editor.redo")}
          </button>
          <select
            onChange={(e) => e.target.value && applyTemplate(e.target.value)}
            defaultValue=""
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs"
          >
            <option value="">{t("editor.templates")}</option>
            <option value="reel">9:16 Property Reel Cut</option>
            <option value="luxury">Warm Luxury Floor</option>
            <option value="clean">Reset Neutral</option>
          </select>
          <button
            onClick={autosaveProject}
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] text-xs"
          >
            {t("editor.autosave")}
          </button>
          <button
            onClick={exportTimeline}
            disabled={busy || (!selectedVideoId && mergeClipIds.length === 0)}
            className="px-4 py-2 rounded-lg bg-gold-500 hover:bg-gold-400 disabled:opacity-50 text-olive-950 font-semibold text-xs flex items-center gap-2"
          >
            <Play className="w-3.5 h-3.5" /> {busy ? t("editor.rendering") : t("editor.exportBtn", { res: resolution, fmt: format.toUpperCase() })}
          </button>
        </div>
      </div>

      {msg && <div className="p-2.5 rounded-lg bg-olive-500/15 border border-olive-500/30 text-xs">{msg}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Media Bin */}
        <div className="lg:col-span-3 p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 max-h-[420px] overflow-y-auto">
          <div className="text-xs font-semibold flex items-center justify-between">
            <span className="flex items-center gap-1.5">
              <Upload className="w-3.5 h-3.5 text-olive-500" /> {t("editor.clips", { count: videos.length })}
            </span>
            {mergeClipIds.length > 0 && (
              <span className="text-[10px] text-gold-400">{mergeClipIds.length} queued to merge</span>
            )}
          </div>
          {videos.map((v) => (
            <div
              key={v.id}
              onClick={() => setSelectedVideoId(v.id)}
              className={`w-full text-left p-2 rounded-lg text-xs border transition cursor-pointer flex items-center gap-2 ${
                selectedVideoId === v.id ? "border-olive-500 bg-olive-500/10" : "border-transparent hover:bg-[var(--bg-muted)]"
              }`}
            >
              <input
                type="checkbox"
                checked={mergeClipIds.includes(v.id)}
                onChange={(e) => {
                  e.stopPropagation();
                  toggleMergeClip(v.id);
                }}
                title="Include in multi-clip merge"
                className="accent-gold-500"
              />
              <div className="min-w-0 flex-1">
                <div className="font-medium truncate">{v.title}</div>
                <div className="text-[10px] text-[var(--text-secondary)]">
                  {Math.round(v.file_size_bytes / 1024)} KB
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Program Monitor */}
        <div className="lg:col-span-5 p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
          <div className="text-xs font-semibold">{t("editor.monitor")}</div>
          {exportedId ? (
            <video key={exportedId} src={mediaFileUrl(exportedId)} controls className="w-full h-72 rounded-lg bg-black" />
          ) : selectedVideoId ? (
            <video key={selectedVideoId} src={mediaFileUrl(selectedVideoId)} controls className="w-full h-72 rounded-lg bg-black" />
          ) : (
            <div className="h-72 rounded-lg bg-black/30 flex items-center justify-center text-xs text-[var(--text-secondary)]">
              {t("editor.noClip")}
            </div>
          )}
        </div>

        {/* Inspector */}
        <div className="lg:col-span-4 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="font-semibold flex items-center gap-1.5">
            <Sliders className="w-3.5 h-3.5 text-olive-500" /> {t("editor.controls")}
          </div>
          <div className="grid grid-cols-2 gap-2">
            <label>
              {t("editor.trimStart")}
              <input
                type="number"
                value={trimStart}
                onChange={(e) => setTrimStart(Number(e.target.value))}
                className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              />
            </label>
            <label>
              {t("editor.duration")}
              <input
                type="number"
                value={trimDuration}
                onChange={(e) => setTrimDuration(Number(e.target.value))}
                className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              />
            </label>
          </div>
          <label className="block">
            {t("editor.speed", { val: speed.toFixed(2) })}
            <input
              type="range"
              min="0.5"
              max="2.0"
              step="0.05"
              value={speed}
              onChange={(e) => setSpeed(Number(e.target.value))}
              className="w-full accent-olive-500"
            />
          </label>
          <label className="block">
            {t("editor.brightness", { val: brightness.toFixed(2) })}
            <input
              type="range"
              min="-0.3"
              max="0.3"
              step="0.02"
              value={brightness}
              onChange={(e) => setBrightness(Number(e.target.value))}
              className="w-full accent-olive-500"
            />
          </label>
          <label className="block">
            {t("editor.contrastSat", { c: contrast.toFixed(2), s: saturation.toFixed(2) })}
            <div className="flex gap-2">
              <input
                type="range"
                min="0.7"
                max="1.5"
                step="0.05"
                value={contrast}
                onChange={(e) => setContrast(Number(e.target.value))}
                className="w-1/2 accent-olive-500"
              />
              <input
                type="range"
                min="0.5"
                max="1.6"
                step="0.05"
                value={saturation}
                onChange={(e) => setSaturation(Number(e.target.value))}
                className="w-1/2 accent-olive-500"
              />
            </div>
          </label>
          <div className="grid grid-cols-2 gap-2">
            <select
              value={resolution}
              onChange={(e) => setResolution(e.target.value)}
              className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              <option value="720p">720p HD</option>
              <option value="1080p">1080p Full HD</option>
              <option value="4k">4K UHD</option>
            </select>
            <select
              value={format}
              onChange={(e) => setFormat(e.target.value)}
              className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              <option value="mp4">MP4 (H.264)</option>
              <option value="webm">WebM (VP9)</option>
            </select>
          </div>
          <select
            value={selectedAudioId ?? ""}
            onChange={(e) => setSelectedAudioId(e.target.value ? Number(e.target.value) : null)}
            className="w-full px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          >
            <option value="">{t("editor.keepAudio")}</option>
            {audios.map((a) => (
              <option key={a.id} value={a.id}>
                {a.title}
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-2">
            <select
              value={cropAspect}
              onChange={(e) => setCropAspect(e.target.value)}
              className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              <option value="original">Crop: Original</option>
              <option value="9:16">Crop: 9:16 Reel</option>
              <option value="1:1">Crop: 1:1 Square</option>
              <option value="16:9">Crop: 16:9 Wide</option>
            </select>
            <label className="flex items-center gap-1.5 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)] cursor-pointer">
              <input
                type="checkbox"
                checked={stabilize}
                onChange={(e) => setStabilize(e.target.checked)}
                className="accent-olive-500"
              />
              <span>{t("editor.stabilize")}</span>
            </label>
          </div>
          <input
            value={watermarkText}
            onChange={(e) => setWatermarkText(e.target.value)}
            placeholder={t("editor.watermarkPh")}
            className="w-full px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
          <input
            value={chromaKey}
            onChange={(e) => setChromaKey(e.target.value)}
            placeholder={t("editor.chromaPh")}
            className="w-full px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
          />
        </div>
      </div>

      {/* Multi-Track Timeline Strip */}
      <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
        <div className="text-xs font-semibold flex items-center gap-2">
          <Scissors className="w-3.5 h-3.5 text-olive-500" /> {t("editor.timeline")}
        </div>
        <div className="space-y-1.5 text-[11px]">
          <div className="flex items-center gap-2">
            <span className="w-20 text-[var(--text-secondary)]">V1 Video</span>
            <div className="flex-1 h-8 rounded bg-olive-600/30 border border-olive-500/50 px-3 flex items-center justify-between">
              <span>{videos.find((v) => v.id === selectedVideoId)?.title || "No clip selected"}</span>
              <span>
                {trimStart}s → {trimDuration > 0 ? `${trimStart + trimDuration}s` : "End"} ({speed}x)
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-20 text-[var(--text-secondary)]">A1 Voice/BGM</span>
            <div className="flex-1 h-7 rounded bg-gold-500/20 border border-gold-500/40 px-3 flex items-center">
              <span>{audios.find((a) => a.id === selectedAudioId)?.title || "Original Clip Audio"}</span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-20 text-[var(--text-secondary)]">T1 Overlay</span>
            <div className="flex-1 h-6 rounded bg-[var(--bg-muted)] px-3 flex items-center text-[var(--text-secondary)]">
              Olive Estate Watermark & Verified Subtitles Track
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
