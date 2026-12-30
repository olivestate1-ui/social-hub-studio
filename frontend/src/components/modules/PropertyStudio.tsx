"use client";

import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  Film,
  Image as ImageIcon,
  Layers,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Volume2,
  Wand2,
} from "lucide-react";
import { apiFetch, mediaFileUrl } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";
import type { PropertyListing } from "@/lib/types";

export function PropertyStudioView() {
  const { lang, t } = useLanguage();
  const [properties, setProperties] = useState<PropertyListing[]>([]);
  const [selected, setSelected] = useState<PropertyListing | null>(null);
  const [selectedAssetId, setSelectedAssetId] = useState<number | null>(null);
  const [search, setSearch] = useState("");
  const [busy, setBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");
  const [virtualStaging, setVirtualStaging] = useState(false);
  const [analysis, setAnalysis] = useState<Record<string, unknown> | null>(null);
  const [enhancedResult, setEnhancedResult] = useState<{
    enhanced_asset_id: number;
    depth_asset_id: number | null;
    reality_lock: { ssim: number; edge_iou: number; reality_lock_score: number; passed: boolean; verdict: string };
    elapsed_ms: number;
  } | null>(null);
  const [generatedOutputs, setGeneratedOutputs] = useState<{
    posterId?: number;
    reelId?: number;
    audioId?: number;
    comparisonId?: number;
    perspectiveId?: number;
    panoId?: number;
    waPosterId?: number;
    bulkCount?: number;
    script?: string;
    caption?: string;
    hashtags?: string;
  }>({});
  const [comparePropId, setComparePropId] = useState<number | null>(null);

  const loadProperties = async () => {
    const data = await apiFetch<{ properties: PropertyListing[] }>(
      `/api/properties?search=${encodeURIComponent(search)}`
    );
    setProperties(data.properties);
    if (!selected && data.properties.length > 0) {
      setSelected(data.properties[0]);
      const firstImg = data.properties[0].assets.find((a) => a.media_type === "image");
      setSelectedAssetId(firstImg?.id ?? null);
    }
  };

  useEffect(() => {
    loadProperties();
  }, [search]);

  const selectProp = (p: PropertyListing) => {
    setSelected(p);
    const firstImg = p.assets.find((a) => a.media_type === "image");
    setSelectedAssetId(firstImg?.id ?? null);
    setAnalysis(null);
    setEnhancedResult(null);
    setGeneratedOutputs({});
  };

  const runRescan = async () => {
    setBusy(true);
    setStatusMsg(t("prop.msgRescanning"));
    try {
      const r = await apiFetch<{ added_properties: number; added_assets: number }>("/api/properties/rescan", {
        method: "POST",
      });
      setStatusMsg(t("prop.msgRescanned", { props: r.added_properties, assets: r.added_assets }));
      await loadProperties();
    } finally {
      setBusy(false);
    }
  };

  const runAnalyzeAndEnhance = async () => {
    if (!selectedAssetId) return;
    setBusy(true);
    setStatusMsg(t("prop.msgEnhancing"));
    try {
      const a = await apiFetch<{ analysis: Record<string, unknown> }>("/api/media/analyze", {
        method: "POST",
        body: JSON.stringify({ asset_id: selectedAssetId }),
      });
      setAnalysis(a.analysis);

      const enh = await apiFetch<NonNullable<typeof enhancedResult>>("/api/media/enhance", {
        method: "POST",
        body: JSON.stringify({
          asset_id: selectedAssetId,
          lighting_strength: 0.45,
          sharpness_strength: 0.35,
          white_balance: true,
          depth_estimate_preview: true,
        }),
      });
      setEnhancedResult(enh);
      setStatusMsg(
        t("prop.msgEnhanced", {
          status: enh.reality_lock.passed ? "PASSED" : "FLAGGED",
          score: enh.reality_lock.reality_lock_score,
          ms: enh.elapsed_ms,
        })
      );
    } catch (e: unknown) {
      setStatusMsg(e instanceof Error ? e.message : t("prop.msgEnhanceErr"));
    } finally {
      setBusy(false);
    }
  };

  const runPoster = async () => {
    if (!selected || !selectedAssetId) return;
    setBusy(true);
    setStatusMsg(t("prop.msgPosterBusy"));
    try {
      const res = await apiFetch<{ asset_id: number; elapsed_ms: number }>("/api/studio/poster", {
        method: "POST",
        body: JSON.stringify({
          asset_id: enhancedResult?.enhanced_asset_id ?? selectedAssetId,
          property_id: selected.id,
          preset: "instagram_portrait",
          output_format: "png",
          is_virtual_staging: virtualStaging,
        }),
      });
      setGeneratedOutputs((prev) => ({ ...prev, posterId: res.asset_id }));
      setStatusMsg(t("prop.msgPosterDone", { ms: res.elapsed_ms }));
    } catch (e: unknown) {
      setStatusMsg(e instanceof Error ? e.message : t("prop.msgPosterErr"));
    } finally {
      setBusy(false);
    }
  };

  const runReelAndVoice = async () => {
    if (!selected) return;
    const imgs = selected.assets.filter((a) => a.media_type === "image").slice(0, 6);
    if (imgs.length === 0) return;
    setBusy(true);
    setStatusMsg(t("prop.msgReelBusy"));
    try {
      const scr = await apiFetch<{ script: string; caption: string; hashtags: string; engine: string }>(
        "/api/studio/script",
        {
          method: "POST",
          body: JSON.stringify({ property_id: selected.id, language: lang, platform: "Instagram Reel" }),
        }
      );

      const vo = await apiFetch<{ asset_id: number }>("/api/studio/voice", {
        method: "POST",
        body: JSON.stringify({
          text: scr.script,
          voice_id: lang === "hindi" ? "hi-IN-SwaraNeural" : "en-IN-NeerjaNeural",
          property_id: selected.id,
          title: `VO - ${selected.title}`,
        }),
      });

      const reel = await apiFetch<{ asset_id: number; duration_sec: number; elapsed_ms: number }>("/api/studio/reel", {
        method: "POST",
        body: JSON.stringify({
          property_id: selected.id,
          asset_ids: imgs.map((i) => i.id),
          aspect: "9:16",
          seconds_per_slide: 2.5,
          fps: 24,
          audio_asset_id: vo.asset_id,
          output_format: "mp4",
          is_virtual_staging: virtualStaging,
        }),
      });

      setGeneratedOutputs((prev) => ({
        ...prev,
        reelId: reel.asset_id,
        audioId: vo.asset_id,
        script: scr.script,
        caption: scr.caption,
        hashtags: scr.hashtags,
      }));
      setStatusMsg(t("prop.msgReelReady", { dur: reel.duration_sec, ms: reel.elapsed_ms }));
    } catch (e: unknown) {
      setStatusMsg(e instanceof Error ? e.message : t("prop.msgReelErr"));
    } finally {
      setBusy(false);
    }
  };

  const runPerspectiveFix = async () => {
    if (!selectedAssetId) return;
    setBusy(true);
    setStatusMsg(t("prop.msgPerspBusy"));
    try {
      const res = await apiFetch<{ asset_id: number; reality_lock: { reality_lock_score: number } }>(
        "/api/media/perspective",
        {
          method: "POST",
          body: JSON.stringify({ asset_id: selectedAssetId, vertical_tilt: 0.04, horizontal_tilt: 0.0 }),
        }
      );
      setGeneratedOutputs((p) => ({ ...p, perspectiveId: res.asset_id }));
      setStatusMsg(t("prop.msgPerspDone", { score: res.reality_lock.reality_lock_score }));
    } finally {
      setBusy(false);
    }
  };

  const runComparisonVideo = async () => {
    if (!selected || !comparePropId) return;
    setBusy(true);
    setStatusMsg(t("prop.msgCompBusy"));
    try {
      const res = await apiFetch<{ asset_id: number; elapsed_ms: number }>("/api/studio/comparison-video", {
        method: "POST",
        body: JSON.stringify({ property_a_id: selected.id, property_b_id: comparePropId, duration_sec: 4.5 }),
      });
      setGeneratedOutputs((p) => ({ ...p, comparisonId: res.asset_id }));
      setStatusMsg(t("prop.msgCompDone", { ms: res.elapsed_ms }));
    } finally {
      setBusy(false);
    }
  };

  const runBulkPosters = async () => {
    const ids = properties.slice(0, 5).map((p) => p.id);
    if (ids.length === 0) return;
    setBusy(true);
    setStatusMsg(t("prop.msgBulkBusy", { count: ids.length }));
    try {
      const res = await apiFetch<{ count: number }>("/api/studio/bulk-posters", {
        method: "POST",
        body: JSON.stringify({ property_ids: ids, preset: "instagram_portrait", output_format: "png" }),
      });
      setGeneratedOutputs((p) => ({ ...p, bulkCount: res.count }));
      setStatusMsg(t("prop.msgBulkDone", { count: res.count }));
    } finally {
      setBusy(false);
    }
  };

  const runPanoramaTour = async () => {
    if (!selectedAssetId) return;
    setBusy(true);
    setStatusMsg(t("prop.msgPanoBusy"));
    try {
      const res = await apiFetch<{ asset_id: number; elapsed_ms: number }>("/api/studio/panorama-tour", {
        method: "POST",
        body: JSON.stringify({ asset_id: selectedAssetId, duration_sec: 4.5 }),
      });
      setGeneratedOutputs((p) => ({ ...p, panoId: res.asset_id }));
      setStatusMsg(t("prop.msgPanoDone", { ms: res.elapsed_ms }));
    } finally {
      setBusy(false);
    }
  };

  const runCompleteEmployeeKit = async () => {
    if (!selected) return;
    setBusy(true);
    setStatusMsg(t("prop.msgKitBusy"));
    try {
      const res = await apiFetch<{
        ig_poster_asset_id: number;
        whatsapp_asset_id: number;
        voiceover_asset_id: number;
        reel_asset_id: number;
        script: string;
        caption: string;
        hashtags: string;
        social_drafts: Array<{ id: number; platform: string }>;
      }>(`/api/properties/${selected.id}/campaign-kit`, {
        method: "POST",
        body: JSON.stringify({ language: lang, voice_engine: "edge-tts" }),
      });
      setGeneratedOutputs((p) => ({
        ...p,
        posterId: res.ig_poster_asset_id,
        waPosterId: res.whatsapp_asset_id,
        audioId: res.voiceover_asset_id,
        reelId: res.reel_asset_id,
        script: res.script,
        caption: res.caption,
        hashtags: res.hashtags,
      }));
      setStatusMsg(t("prop.msgKitReady", { count: res.social_drafts.length }));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Building2 className="w-5 h-5 text-olive-500" /> {t("prop.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("prop.sub")}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <label className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs cursor-pointer">
            <input
              type="checkbox"
              checked={virtualStaging}
              onChange={(e) => setVirtualStaging(e.target.checked)}
              className="accent-amber-500"
            />
            <span>{t("prop.virtualStaging")}</span>
          </label>
          <button
            onClick={runRescan}
            disabled={busy}
            className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:bg-[var(--bg-muted)] text-xs font-medium flex items-center gap-1.5"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${busy ? "animate-spin" : ""}`} /> {t("prop.rescanBtn")}
          </button>
        </div>
      </div>

      {virtualStaging && (
        <div className="p-3 rounded-xl border border-amber-500/40 bg-amber-500/10 text-amber-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          {t("prop.stagingNotice")}
        </div>
      )}

      {statusMsg && (
        <div className="p-3 rounded-xl border border-olive-500/30 bg-olive-500/10 text-xs flex items-center justify-between">
          <span>{statusMsg}</span>
          {busy && <span className="text-olive-400 font-medium">{t("common.processing")}</span>}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Property List */}
        <div className="lg:col-span-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] p-3 space-y-3 max-h-[75vh] flex flex-col">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t("prop.searchPlaceholder")}
            className="w-full px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
          />
          <div className="overflow-y-auto space-y-1.5 pr-1 flex-1">
            {properties.map((p) => (
              <button
                key={p.id}
                onClick={() => selectProp(p)}
                className={`w-full text-left p-2.5 rounded-lg border transition flex items-center gap-3 ${
                  selected?.id === p.id
                    ? "border-olive-500 bg-olive-500/10"
                    : "border-transparent hover:bg-[var(--bg-muted)]"
                }`}
              >
                {p.preview_asset_id ? (
                  <img
                    src={mediaFileUrl(p.preview_asset_id)}
                    alt={p.title}
                    className="w-12 h-12 rounded-md object-cover shrink-0 bg-black/20"
                  />
                ) : (
                  <div className="w-12 h-12 rounded-md bg-[var(--bg-muted)] flex items-center justify-center shrink-0">
                    <Building2 className="w-5 h-5 text-[var(--text-secondary)]" />
                  </div>
                )}
                <div className="min-w-0 flex-1">
                  <div className="text-xs font-semibold truncate">{p.title}</div>
                  <div className="text-[11px] text-[var(--text-secondary)] truncate">
                    {p.bhk} • {p.sector} • {p.price_display}
                  </div>
                  <div className="text-[10px] text-olive-400 mt-0.5">{p.asset_count} verified media files</div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Workspace Inspector */}
        <div className="lg:col-span-8 space-y-4">
          {selected && (
            <>
              <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-[var(--bg-muted)]">
                        {selected.external_id}
                      </span>
                      <span className="inline-flex items-center gap-1 text-[11px] px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-400">
                        <ShieldCheck className="w-3 h-3" /> {t("prop.realityActive")}
                      </span>
                    </div>
                    <h2 className="text-base font-semibold mt-1">{selected.title}</h2>
                    <p className="text-xs text-[var(--text-secondary)]">{selected.verified_description}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-semibold text-gold-400">{selected.price_display}</div>
                    <div className="text-[11px] text-[var(--text-secondary)]">
                      {selected.bhk} • {selected.sector} • {selected.furnishing}
                    </div>
                  </div>
                </div>

                {/* Photo Filmstrip */}
                <div className="flex gap-2 overflow-x-auto pb-1">
                  {selected.assets.map((a) => (
                    <button
                      key={a.id}
                      onClick={() => a.media_type === "image" && setSelectedAssetId(a.id)}
                      className={`relative shrink-0 rounded-lg overflow-hidden border-2 transition ${
                        selectedAssetId === a.id ? "border-gold-400" : "border-transparent"
                      }`}
                    >
                      {a.media_type === "image" ? (
                        <img
                          src={mediaFileUrl(a.id)}
                          alt={a.title}
                          className="w-20 h-16 object-cover"
                        />
                      ) : (
                        <div className="w-20 h-16 bg-black/50 flex flex-col items-center justify-center text-[10px] text-white">
                          <Film className="w-4 h-4 mb-0.5" /> MP4
                        </div>
                      )}
                    </button>
                  ))}
                </div>

                {/* Action Pipeline Buttons */}
                <div className="flex flex-wrap gap-2 pt-2 border-t border-[var(--border-subtle)]">
                  <button
                    onClick={runAnalyzeAndEnhance}
                    disabled={busy || !selectedAssetId}
                    className="px-3.5 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 disabled:opacity-50 text-white text-xs font-medium flex items-center gap-1.5"
                  >
                    <Wand2 className="w-3.5 h-3.5" /> {t("prop.btnEnhance")}
                  </button>
                  <button
                    onClick={runPoster}
                    disabled={busy || !selectedAssetId}
                    className="px-3.5 py-2 rounded-lg bg-[var(--bg-muted)] hover:bg-olive-600/20 border border-[var(--border-subtle)] text-xs font-medium flex items-center gap-1.5"
                  >
                    <ImageIcon className="w-3.5 h-3.5 text-gold-400" /> {t("prop.btnPoster")}
                  </button>
                  <button
                    onClick={runReelAndVoice}
                    disabled={busy}
                    className="px-3.5 py-2 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 text-xs font-semibold flex items-center gap-1.5"
                  >
                    <Sparkles className="w-3.5 h-3.5" /> {t("prop.btnReel")}
                  </button>
                  <button
                    onClick={runPerspectiveFix}
                    disabled={busy || !selectedAssetId}
                    className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] text-xs font-medium"
                  >
                    {t("prop.btnPerspective")}
                  </button>
                  <button
                    onClick={runBulkPosters}
                    disabled={busy}
                    className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] text-xs font-medium"
                  >
                    {t("prop.btnBulk")}
                  </button>
                  <button
                    onClick={runPanoramaTour}
                    disabled={busy || !selectedAssetId}
                    className="px-3 py-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] text-xs font-medium"
                  >
                    {t("prop.btnPano")}
                  </button>
                  <button
                    onClick={runCompleteEmployeeKit}
                    disabled={busy}
                    className="px-3.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold"
                  >
                    {t("prop.btnKit")}
                  </button>
                </div>

                {/* Comparison Video Bar */}
                <div className="flex flex-wrap items-center gap-2 pt-2 text-xs">
                  <span className="text-[var(--text-secondary)]">{t("prop.compareLabel")}</span>
                  <select
                    value={comparePropId ?? ""}
                    onChange={(e) => setComparePropId(e.target.value ? Number(e.target.value) : null)}
                    className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] max-w-[240px]"
                  >
                    <option value="">{t("prop.compareSelect")}</option>
                    {properties
                      .filter((p) => p.id !== selected.id)
                      .map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.title} ({p.price_display})
                        </option>
                      ))}
                  </select>
                  <button
                    onClick={runComparisonVideo}
                    disabled={busy || !comparePropId}
                    className="px-3 py-1.5 rounded-lg bg-[var(--bg-muted)] hover:bg-olive-500/20 disabled:opacity-40 font-medium"
                  >
                    {t("prop.compareBtn")}
                  </button>
                </div>
              </div>

              {/* Comparison & Generated Outputs */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {selectedAssetId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold flex items-center justify-between">
                      <span>{t("prop.originalPhoto")}</span>
                      {analysis && (
                        <span className="text-[11px] text-olive-400">
                          Quality {String(analysis.quality_score)}/100 • Sharpness {String(analysis.sharpness)}
                        </span>
                      )}
                    </div>
                    <img
                      src={mediaFileUrl(selectedAssetId)}
                      alt="Original"
                      className="w-full h-56 object-contain rounded-lg bg-black/20"
                    />
                  </div>
                )}

                {enhancedResult && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold flex items-center justify-between">
                      <span>{t("prop.enhancedPhoto")}</span>
                      <span
                        className={`inline-flex items-center gap-1 text-[11px] px-2 py-0.5 rounded ${
                          enhancedResult.reality_lock.passed
                            ? "bg-emerald-500/15 text-emerald-400"
                            : "bg-red-500/15 text-red-400"
                        }`}
                      >
                        <CheckCircle2 className="w-3 h-3" /> SSIM {enhancedResult.reality_lock.ssim} • Score{" "}
                        {enhancedResult.reality_lock.reality_lock_score}
                      </span>
                    </div>
                    <img
                      src={mediaFileUrl(enhancedResult.enhanced_asset_id)}
                      alt="Enhanced"
                      className="w-full h-56 object-contain rounded-lg bg-black/20"
                    />
                    {enhancedResult.depth_asset_id && (
                      <div className="text-[11px] text-[var(--text-secondary)] flex items-center gap-1.5">
                        <Layers className="w-3.5 h-3.5 text-olive-400" />
                        CPU depth proxy generated (Asset #{enhancedResult.depth_asset_id})
                      </div>
                    )}
                  </div>
                )}

                {generatedOutputs.posterId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold">Olive Estate Branded Poster (1080×1350)</div>
                    <img
                      src={mediaFileUrl(generatedOutputs.posterId)}
                      alt="Generated Poster"
                      className="w-full h-64 object-contain rounded-lg bg-black/20"
                    />
                  </div>
                )}

                {generatedOutputs.reelId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold flex items-center justify-between">
                      <span>{t("prop.renderedReel")}</span>
                      <span className="text-[11px] text-emerald-400">CPU Rendered</span>
                    </div>
                    <video
                      src={mediaFileUrl(generatedOutputs.reelId)}
                      controls
                      className="w-full h-64 rounded-lg bg-black"
                    />
                    {generatedOutputs.audioId && (
                      <div className="flex items-center gap-2 text-xs pt-1">
                        <Volume2 className="w-4 h-4 text-olive-400" />
                        <audio src={mediaFileUrl(generatedOutputs.audioId)} controls className="h-8 flex-1" />
                      </div>
                    )}
                    {generatedOutputs.caption && (
                      <div className="p-2 rounded bg-[var(--bg-muted)] text-[11px] space-y-1">
                        <div className="font-semibold">{t("prop.captionReady")}</div>
                        <div>{generatedOutputs.caption}</div>
                        <div className="text-olive-400">{generatedOutputs.hashtags}</div>
                      </div>
                    )}
                  </div>
                )}

                {generatedOutputs.comparisonId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 md:col-span-2">
                    <div className="text-xs font-semibold">Side-by-Side Property Comparison Video (MP4)</div>
                    <video
                      src={mediaFileUrl(generatedOutputs.comparisonId)}
                      controls
                      className="w-full max-h-72 rounded-lg bg-black"
                    />
                  </div>
                )}

                {generatedOutputs.perspectiveId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold">Perspective-Corrected Photo</div>
                    <img
                      src={mediaFileUrl(generatedOutputs.perspectiveId)}
                      alt="Perspective Fixed"
                      className="w-full h-56 object-contain rounded-lg bg-black/20"
                    />
                  </div>
                )}

                {generatedOutputs.panoId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold">360 Panoramic Sweep Tour (MP4)</div>
                    <video
                      src={mediaFileUrl(generatedOutputs.panoId)}
                      controls
                      className="w-full h-56 rounded-lg bg-black"
                    />
                  </div>
                )}

                {generatedOutputs.waPosterId && (
                  <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                    <div className="text-xs font-semibold">WhatsApp / Story Creative (1080×1920)</div>
                    <img
                      src={mediaFileUrl(generatedOutputs.waPosterId)}
                      alt="WhatsApp Creative"
                      className="w-full h-56 object-contain rounded-lg bg-black/20"
                    />
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
