"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  Calendar as CalendarIcon,
  Check,
  CheckCircle2,
  Clock,
  FileVideo,
  Film,
  FolderOpen,
  Layers,
  Lock,
  PauseCircle,
  Play,
  Plus,
  RefreshCw,
  RotateCcw,
  Send,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Upload,
  Video,
  X,
} from "lucide-react";
import { apiFetch, mediaFileUrl } from "@/lib/api";
import type {
  HubBrand,
  HubMediaAsset,
  HubPost,
  HubVideoProject,
  ModuleId,
} from "@/lib/types";

interface BrandProps {
  brand: HubBrand;
  onNavigate?: (id: ModuleId) => void;
  onBrandUpdated?: () => void;
}

const PLATFORM_META: Record<string, { charLimit: number; aspects: string[]; note: string }> = {
  Instagram: { charLimit: 2200, aspects: ["9:16", "4:5", "1:1"], note: "Reels / Feed • Meta App Review required for live publish" },
  Facebook: { charLimit: 63206, aspects: ["9:16", "1:1", "4:5", "16:9"], note: "Facebook Pages Graph API" },
  YouTube: { charLimit: 5000, aspects: ["9:16", "16:9"], note: "Video only (Shorts / Standard)" },
  Threads: { charLimit: 500, aspects: ["9:16", "4:5", "1:1", "16:9"], note: "500 char cap • Meta Threads API (HTTPS callback required)" },
  Pinterest: { charLimit: 500, aspects: ["9:16", "2:3", "1:1"], note: "Requires licensed media & Trial/Standard access" },
  "Google Business Profile": { charLimit: 1500, aspects: ["4:3", "1:1", "16:9"], note: "Photos/Updates only • Requires GBP API approval" },
};

// ---------------- 1. Brand-Scoped Dashboard ----------------

export function HubDashboardView({ brand, onNavigate }: BrandProps) {
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [err, setErr] = useState("");

  useEffect(() => {
    apiFetch<{ counts: Record<string, number> }>(`/api/hub/brands/${brand.id}/dashboard`)
      .then((d) => setCounts(d.counts))
      .catch((e) => setErr(e.message));
  }, [brand.id]);

  return (
    <div className="space-y-5">
      <div
        className="rounded-2xl border p-5 text-white shadow-lg"
        style={{
          borderColor: `${brand.secondary_color}55`,
          background: `linear-gradient(135deg, ${brand.primary_color} 0%, #10160d 100%)`,
        }}
      >
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1.5">
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-black/30 border border-white/15 text-xs">
              <span className="w-2 h-2 rounded-full bg-amber-400" />
              Brand Workspace #{brand.id} • {brand.timezone}
              {brand.publishing_paused && (
                <span className="ml-1 px-1.5 py-0.5 rounded bg-red-500/80 text-white text-[10px] font-semibold">
                  PUBLISHING PAUSED
                </span>
              )}
            </div>
            <h1 className="text-2xl font-semibold tracking-tight">{brand.name} — Social Hub</h1>
            <p className="text-xs sm:text-sm text-white/80 max-w-2xl">
              {brand.tagline || "Isolated brand workspace with separate media rights, Video Studio, drafts, approvals, and local Demo calendar."}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => onNavigate?.("hub-media-library")}
              className="px-3.5 py-2 rounded-lg bg-white text-olive-950 font-semibold text-xs flex items-center gap-1.5 hover:opacity-90"
            >
              <Upload className="w-3.5 h-3.5" /> Upload Licensed Video
            </button>
            <button
              onClick={() => onNavigate?.("hub-video-studio")}
              className="px-3.5 py-2 rounded-lg bg-black/35 border border-white/20 text-white font-medium text-xs flex items-center gap-1.5 hover:bg-black/50"
            >
              <Film className="w-3.5 h-3.5" /> Video Studio
            </button>
            <button
              onClick={() => onNavigate?.("hub-composer")}
              className="px-3.5 py-2 rounded-lg bg-black/35 border border-white/20 text-white font-medium text-xs flex items-center gap-1.5 hover:bg-black/50"
            >
              <Plus className="w-3.5 h-3.5" /> Create Post
            </button>
          </div>
        </div>
      </div>

      {err && <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-xs text-red-400">{err}</div>}

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[
          { label: "Licensed Media", val: counts.licensed_assets ?? 0, sub: `${counts.media_assets ?? 0} total assets`, target: "hub-media-library" as ModuleId },
          { label: "Video Projects", val: counts.video_projects ?? 0, sub: "Non-destructive versions", target: "hub-video-studio" as ModuleId },
          { label: "Pending Approvals", val: counts.pending_approvals ?? 0, sub: `${counts.posts_total ?? 0} brand posts`, target: "hub-approvals" as ModuleId },
          { label: "Demo Scheduled", val: counts.demo_scheduled ?? 0, sub: "Demo only — not published", target: "hub-calendar" as ModuleId },
        ].map((k) => (
          <button
            key={k.label}
            onClick={() => onNavigate?.(k.target)}
            className="text-left p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:border-olive-500/60 transition"
          >
            <div className="text-[11px] text-[var(--text-secondary)]">{k.label}</div>
            <div className="text-2xl font-semibold mt-1">{k.val}</div>
            <div className="text-[11px] text-olive-400 mt-0.5">{k.sub}</div>
          </button>
        ))}
      </div>

      <div className="p-4 rounded-xl border border-amber-500/30 bg-amber-500/5 text-xs space-y-1.5">
        <div className="font-semibold flex items-center gap-2 text-amber-300">
          <ShieldCheck className="w-4 h-4" /> Phase 1 Local-First Boundaries (Zero Paid APIs)
        </div>
        <ul className="list-disc pl-5 text-[var(--text-secondary)] space-y-0.5">
          <li><strong>Demo Mode Active:</strong> Files, Video Studio renders, and scheduled posts stay local. Nothing is published externally.</li>
          <li>Data does not automatically sync across devices, and background publishing does not continue when the browser/local server is closed.</li>
          <li>Live social publishing, webhooks, and verified provider metrics require Phase 2 secure backend OAuth callbacks and official provider approvals.</li>
        </ul>
      </div>
    </div>
  );
}

// ---------------- 2. Media Library & Rights ----------------

export function HubMediaLibraryView({ brand, onNavigate }: BrandProps) {
  const [assets, setAssets] = useState<HubMediaAsset[]>([]);
  const [search, setSearch] = useState("");
  const [mediaType, setMediaType] = useState("");
  const [rightsFilter, setRightsFilter] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [folder, setFolder] = useState("Campaigns");
  const [tags, setTags] = useState("reel,original");
  const [productName, setProductName] = useState("");
  const [occasion, setOccasion] = useState("");
  const [campaignName, setCampaignName] = useState("");
  const [sourceUrl, setSourceUrl] = useState("");
  const [creatorSource, setCreatorSource] = useState("In-house Production");
  const [commercialUse, setCommercialUse] = useState(true);
  const [editingPermitted, setEditingPermitted] = useState(true);
  const [licenseExpiry, setLicenseExpiry] = useState("");
  const [notes, setNotes] = useState("");
  const [rightsConfirmed, setRightsConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = useCallback(() => {
    const q = new URLSearchParams();
    if (search) q.set("search", search);
    if (mediaType) q.set("media_type", mediaType);
    if (rightsFilter) q.set("rights_status", rightsFilter);
    apiFetch<{ assets: HubMediaAsset[] }>(`/api/hub/brands/${brand.id}/media?${q.toString()}`)
      .then((d) => setAssets(d.assets))
      .catch((e) => setErr(e.message));
  }, [brand.id, search, mediaType, rightsFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    if (!file) {
      setErr("Choose an MP4 video or image file first.");
      return;
    }
    if (!rightsConfirmed) {
      setErr("You must check: 'I confirm that I have the right to edit and publish this asset.'");
      return;
    }
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("title", title || file.name);
      fd.append("folder", folder);
      fd.append("tags", tags);
      fd.append("product_name", productName);
      fd.append("occasion", occasion);
      fd.append("campaign_name", campaignName);
      fd.append("source_url", sourceUrl);
      fd.append("creator_source", creatorSource);
      fd.append("commercial_use", String(commercialUse));
      fd.append("editing_permitted", String(editingPermitted));
      fd.append("license_expiry", licenseExpiry);
      fd.append("license_notes", notes);
      fd.append("rights_confirmed", String(rightsConfirmed));

      const res = await apiFetch<{ id: number; title: string; rights_status: string }>(
        `/api/hub/brands/${brand.id}/media/upload`,
        { method: "POST", body: fd }
      );
      setMsg(`Uploaded #${res.id} "${res.title}" (Rights: ${res.rights_status}). Original file preserved.`);
      setFile(null);
      setTitle("");
      setRightsConfirmed(false);
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <FolderOpen className="w-5 h-5 text-olive-500" /> {brand.name} — Media Library & Rights
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            Original files are always preserved untouched. Rendered variants are stored separately with license lineage.
          </p>
        </div>
        <div className="flex flex-wrap gap-2 text-xs">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search media..."
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
          />
          <select
            value={mediaType}
            onChange={(e) => setMediaType(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
          >
            <option value="">All Types</option>
            <option value="video">Videos</option>
            <option value="image">Images</option>
          </select>
          <select
            value={rightsFilter}
            onChange={(e) => setRightsFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]"
          >
            <option value="">All Rights</option>
            <option value="verified">Verified</option>
            <option value="missing">Missing</option>
            <option value="expired">Expired</option>
          </select>
        </div>
      </div>

      <form onSubmit={handleUpload} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
        <div className="font-semibold text-sm flex items-center gap-2">
          <Upload className="w-4 h-4 text-olive-500" /> Upload Licensed Media (Video / Image)
        </div>
        {err && <div className="p-2.5 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400">{err}</div>}
        {msg && <div className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300">{msg}</div>}

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
          <label className="block">
            Media File (MP4 / Image)
            <input
              type="file"
              accept="video/*,image/*"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="w-full mt-1 text-xs"
            />
          </label>
          <label>
            Asset Title
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Harvest Walkthrough MP4"
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            Folder
            <input
              value={folder}
              onChange={(e) => setFolder(e.target.value)}
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            Tags (comma separated)
            <input
              value={tags}
              onChange={(e) => setTags(e.target.value)}
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            Product / Property
            <input
              value={productName}
              onChange={(e) => setProductName(e.target.value)}
              placeholder="e.g. Sector 57 Floor / Olive Oil"
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            Occasion / Campaign
            <input
              value={occasion}
              onChange={(e) => setOccasion(e.target.value)}
              placeholder="e.g. Launch / Festive"
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            Creator / Source
            <input
              value={creatorSource}
              onChange={(e) => setCreatorSource(e.target.value)}
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label>
            Source URL (optional)
            <input
              value={sourceUrl}
              onChange={(e) => setSourceUrl(e.target.value)}
              placeholder="https://..."
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 items-center">
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={commercialUse} onChange={(e) => setCommercialUse(e.target.checked)} className="accent-olive-500" />
            Commercial-use permission recorded
          </label>
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={editingPermitted} onChange={(e) => setEditingPermitted(e.target.checked)} className="accent-olive-500" />
            Editing permission recorded
          </label>
          <label>
            License Expiry (optional)
            <input
              type="date"
              value={licenseExpiry}
              onChange={(e) => setLicenseExpiry(e.target.value)}
              className="w-full mt-1 px-2.5 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
        </div>

        <input
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="License notes (e.g. shot by brand team, royalty-free commercial license ID)"
          className="w-full px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
        />

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-1">
          <label className="flex items-center gap-2 font-medium text-emerald-300 cursor-pointer">
            <input
              type="checkbox"
              checked={rightsConfirmed}
              onChange={(e) => setRightsConfirmed(e.target.checked)}
              className="accent-emerald-500"
            />
            I confirm that I have the right to edit and publish this asset.
          </label>
          <button
            type="submit"
            disabled={busy}
            className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-semibold disabled:opacity-50"
          >
            {busy ? "Uploading..." : "Upload Licensed Asset"}
          </button>
        </div>
      </form>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {assets.length === 0 ? (
          <div className="col-span-full p-6 rounded-xl border border-dashed border-[var(--border-subtle)] text-center text-xs text-[var(--text-secondary)]">
            No media assets in {brand.name} yet. Upload a licensed MP4 or image above.
          </div>
        ) : (
          assets.map((a) => (
            <div key={a.id} className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] overflow-hidden text-xs flex flex-col">
              <div className="h-36 bg-black/30 flex items-center justify-center overflow-hidden">
                {a.media_type === "video" ? (
                  <video src={mediaFileUrl(a.id)} controls className="w-full h-full object-cover" />
                ) : (
                  <img src={mediaFileUrl(a.id)} alt={a.title} className="w-full h-full object-cover" />
                )}
              </div>
              <div className="p-3 space-y-1.5 flex-1 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between gap-1">
                    <span className="font-semibold truncate">{a.title}</span>
                    <span
                      className={`px-1.5 py-0.5 rounded text-[10px] font-semibold uppercase ${
                        a.rights_status === "verified"
                          ? "bg-emerald-500/15 text-emerald-400"
                          : "bg-red-500/15 text-red-400"
                      }`}
                    >
                      {a.rights_status}
                    </span>
                  </div>
                  <div className="text-[11px] text-[var(--text-secondary)] mt-0.5">
                    {a.is_original ? "Original" : "Rendered Variant"} • {a.folder} • {a.width}x{a.height}
                    {a.duration_sec > 0 ? ` • ${a.duration_sec}s` : ""}
                  </div>
                </div>
                {a.media_type === "video" && a.rights_status === "verified" && (
                  <button
                    onClick={() => onNavigate?.("hub-video-studio")}
                    className="w-full mt-1 py-1.5 rounded-lg bg-olive-600/20 hover:bg-olive-600/35 text-olive-300 font-medium"
                  >
                    Open in Video Studio
                  </button>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

// ---------------- 3. Built-In Non-Destructive Video Studio ----------------

export function HubVideoStudioView({ brand, onNavigate }: BrandProps) {
  const [videos, setVideos] = useState<HubMediaAsset[]>([]);
  const [projects, setProjects] = useState<HubVideoProject[]>([]);
  const [sourceId, setSourceId] = useState<number | null>(null);
  const [renderedId, setRenderedId] = useState<number | null>(null);
  const [coverId, setCoverId] = useState<number | null>(null);
  const [title, setTitle] = useState(`${brand.name} Reel Cut`);
  const [trimStart, setTrimStart] = useState(0);
  const [trimEnd, setTrimEnd] = useState(0);
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [preset, setPreset] = useState("instagram_reel");
  const [textOverlay, setTextOverlay] = useState("");
  const [textPosition, setTextPosition] = useState("bottom");
  const [textSize, setTextSize] = useState(34);
  const [textColor, setTextColor] = useState("#ffffff");
  const [textStart, setTextStart] = useState(0);
  const [textEnd, setTextEnd] = useState(0);
  const [watermarkText, setWatermarkText] = useState(brand.watermark_text || brand.name.toUpperCase());
  const [watermarkOpacity, setWatermarkOpacity] = useState(0.75);
  const [subtitles, setSubtitles] = useState<Array<{ start: number; end: number; text: string }>>([
    { start: 0, end: 2.5, text: `${brand.name} — Verified Story` },
  ]);
  const [muteAudio, setMuteAudio] = useState(false);
  const [audioVolume, setAudioVolume] = useState(1.0);
  const [fadeIn, setFadeIn] = useState(0.3);
  const [fadeOut, setFadeOut] = useState(0.3);
  const [speed, setSpeed] = useState(1.0);
  const [brightness, setBrightness] = useState(0.0);
  const [contrast, setContrast] = useState(1.0);
  const [saturation, setSaturation] = useState(1.0);
  const [coverTime, setCoverTime] = useState(0.5);
  const [aiPlan, setAiPlan] = useState<Record<string, unknown> | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const loadData = useCallback(() => {
    apiFetch<{ assets: HubMediaAsset[] }>(`/api/hub/brands/${brand.id}/media?media_type=video`).then((d) => {
      const originals = d.assets.filter((a) => a.is_original);
      const list = originals.length > 0 ? originals : d.assets;
      setVideos(list);
      if (list.length > 0 && !sourceId) setSourceId(list[0].id);
    });
    apiFetch<{ video_projects: HubVideoProject[] }>(`/api/hub/brands/${brand.id}/video-projects`).then((d) =>
      setProjects(d.video_projects)
    );
  }, [brand.id, sourceId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const applyPreset = (p: string) => {
    setPreset(p);
    if (p === "instagram_reel" || p === "facebook_reel" || p === "youtube_short" || p === "pinterest_idea") {
      setAspectRatio("9:16");
    } else if (p === "x_landscape") {
      setAspectRatio("16:9");
    } else if (p === "square_feed") {
      setAspectRatio("1:1");
    } else if (p === "portrait_feed") {
      setAspectRatio("4:5");
    }
  };

  const renderVideo = async () => {
    if (!sourceId) return;
    setBusy(true);
    setErr("");
    setMsg("");
    try {
      const res = await apiFetch<{
        rendered_asset_id: number;
        cover_asset_id: number | null;
        width: number;
        height: number;
        duration_sec: number;
        playable: boolean;
        file_size_bytes: number;
        elapsed_ms: number;
      }>(`/api/hub/brands/${brand.id}/video-studio/render`, {
        method: "POST",
        body: JSON.stringify({
          source_asset_id: sourceId,
          title,
          trim_start: trimStart,
          trim_end: trimEnd,
          aspect_ratio: aspectRatio,
          platform_preset: preset,
          text_overlay: textOverlay,
          text_color: textColor,
          text_size: textSize,
          text_position: textPosition,
          text_start: textStart,
          text_end: textEnd,
          watermark_text: watermarkText,
          watermark_opacity: watermarkOpacity,
          subtitle_cues: subtitles,
          mute_audio: muteAudio,
          audio_volume: audioVolume,
          audio_fade_in: fadeIn,
          audio_fade_out: fadeOut,
          speed,
          brightness,
          contrast,
          saturation,
          cover_time_sec: coverTime,
        }),
      });
      setRenderedId(res.rendered_asset_id);
      setCoverId(res.cover_asset_id);
      setMsg(
        `Rendered ${res.width}x${res.height} (${res.duration_sec}s, ${Math.round(res.file_size_bytes / 1024)} KB) in ${res.elapsed_ms} ms. Playability verified.`
      );
      loadData();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Render failed");
    } finally {
      setBusy(false);
    }
  };

  const fetchAiPlan = async () => {
    if (!sourceId) return;
    const res = await apiFetch<Record<string, unknown>>(
      `/api/hub/brands/${brand.id}/video-studio/ai-plan?asset_id=${sourceId}&platform=Instagram`,
      { method: "POST" }
    );
    setAiPlan(res);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Film className="w-5 h-5 text-olive-500" /> {brand.name} — Built-in Video Studio
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            Non-destructive FFmpeg editor. Preserves original MP4 and saves separate platform variants with version history.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={fetchAiPlan}
            disabled={!sourceId}
            className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] hover:bg-[var(--bg-muted)] text-xs flex items-center gap-1.5 disabled:opacity-40"
          >
            <Sparkles className="w-3.5 h-3.5 text-gold-400" /> AI Edit Plan (Advisory)
          </button>
          <button
            onClick={renderVideo}
            disabled={busy || !sourceId}
            className="px-4 py-1.5 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold text-xs flex items-center gap-1.5 disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5" /> {busy ? "Rendering..." : `Render ${aspectRatio} Variant`}
          </button>
          {renderedId && (
            <button
              onClick={() => onNavigate?.("hub-composer")}
              className="px-3 py-1.5 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-xs font-medium"
            >
              Use in Create Post →
            </button>
          )}
        </div>
      </div>

      {err && <div className="p-2.5 rounded-lg bg-red-500/10 border border-red-500/30 text-xs text-red-400">{err}</div>}
      {msg && <div className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-300">{msg}</div>}

      {aiPlan && (
        <div className="p-3 rounded-xl border border-gold-500/30 bg-gold-500/5 text-xs space-y-1">
          <div className="font-semibold text-gold-400">{String(aiPlan.mode_notice)}</div>
          <div>Suggested Hook: {String(aiPlan.suggested_hook)}</div>
          <div>Suggested Caption: {String(aiPlan.suggested_caption)}</div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Side-by-Side Preview */}
        <div className="lg:col-span-7 space-y-3">
          <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
            <div className="flex items-center justify-between gap-2">
              <span className="font-semibold">Source Licensed Video</span>
              <select
                value={sourceId ?? ""}
                onChange={(e) => setSourceId(e.target.value ? Number(e.target.value) : null)}
                className="px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] max-w-xs"
              >
                <option value="">Select licensed video...</option>
                {videos.map((v) => (
                  <option key={v.id} value={v.id}>
                    #{v.id} {v.title} ({v.rights_status})
                  </option>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <div className="text-[11px] text-[var(--text-secondary)] mb-1">Original (Preserved Untouched)</div>
                {sourceId ? (
                  <video key={`orig-${sourceId}`} src={mediaFileUrl(sourceId)} controls className="w-full h-64 rounded-lg bg-black" />
                ) : (
                  <div className="h-64 rounded-lg bg-black/30 flex items-center justify-center text-[var(--text-secondary)]">
                    Upload a licensed video in Media Library first
                  </div>
                )}
              </div>
              <div>
                <div className="text-[11px] text-[var(--text-secondary)] mb-1">
                  Rendered Output {renderedId ? `(#${renderedId})` : ""}
                </div>
                {renderedId ? (
                  <video key={`ren-${renderedId}`} src={mediaFileUrl(renderedId)} controls className="w-full h-64 rounded-lg bg-black" />
                ) : (
                  <div className="h-64 rounded-lg bg-black/30 flex items-center justify-center text-[var(--text-secondary)]">
                    Click &ldquo;Render {aspectRatio} Variant&rdquo; to preview
                  </div>
                )}
              </div>
            </div>
            {coverId && (
              <div className="flex items-center gap-3 pt-1">
                <img src={mediaFileUrl(coverId)} alt="Cover frame" className="w-16 h-24 object-cover rounded border border-[var(--border-subtle)]" />
                <div className="text-[11px] text-[var(--text-secondary)]">
                  Cover thumbnail extracted at {coverTime}s (Asset #{coverId})
                </div>
              </div>
            )}
          </div>

          {/* Version History */}
          <div className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2 text-xs">
            <div className="font-semibold flex items-center gap-1.5">
              <Layers className="w-4 h-4 text-olive-500" /> Non-Destructive Version History
            </div>
            {projects.length === 0 ? (
              <div className="text-[var(--text-secondary)]">No rendered versions yet for {brand.name}.</div>
            ) : (
              projects.slice(0, 4).map((vp) => (
                <div key={vp.id} className="p-2.5 rounded-lg bg-[var(--bg-muted)] space-y-1">
                  <div className="flex justify-between font-medium">
                    <span>{vp.title} (Source #{vp.source_asset_id})</span>
                    <span className="text-olive-400">{vp.status}</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {vp.versions.map((v) => (
                      <button
                        key={v.id}
                        onClick={() => v.rendered_asset_id && setRenderedId(v.rendered_asset_id)}
                        className="px-2 py-0.5 rounded bg-[var(--bg-panel)] border border-[var(--border-subtle)] text-[11px] hover:border-olive-500"
                      >
                        {v.label} • {v.render_status} {v.playable_verified ? "✓" : ""}
                      </button>
                    ))}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Controls Inspector */}
        <div className="lg:col-span-5 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="font-semibold text-sm">Edit & Platform Presets</div>
          <label className="block">
            Edit Title
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <div className="grid grid-cols-2 gap-2">
            <label>
              Platform Preset
              <select
                value={preset}
                onChange={(e) => applyPreset(e.target.value)}
                className="w-full mt-1 px-2 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="instagram_reel">Instagram Reel (9:16)</option>
                <option value="facebook_reel">Facebook Reel (9:16)</option>
                <option value="youtube_short">YouTube Short (9:16)</option>
                <option value="pinterest_idea">Pinterest Video (9:16)</option>
                <option value="portrait_feed">Portrait Feed (4:5)</option>
                <option value="square_feed">Square Post (1:1)</option>
                <option value="x_landscape">X / Wide (16:9)</option>
              </select>
            </label>
            <label>
              Aspect Ratio
              <select
                value={aspectRatio}
                onChange={(e) => setAspectRatio(e.target.value)}
                className="w-full mt-1 px-2 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="9:16">9:16 Vertical</option>
                <option value="1:1">1:1 Square</option>
                <option value="4:5">4:5 Portrait</option>
                <option value="16:9">16:9 Landscape</option>
                <option value="original">Original</option>
              </select>
            </label>
          </div>

          <div className="grid grid-cols-3 gap-2">
            <label>
              Trim Start (s)
              <input type="number" step="0.1" min="0" value={trimStart} onChange={(e) => setTrimStart(Number(e.target.value))} className="w-full mt-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
            <label>
              Trim End (s, 0=end)
              <input type="number" step="0.1" min="0" value={trimEnd} onChange={(e) => setTrimEnd(Number(e.target.value))} className="w-full mt-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
            <label>
              Cover Frame (s)
              <input type="number" step="0.1" min="0" value={coverTime} onChange={(e) => setCoverTime(Number(e.target.value))} className="w-full mt-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
          </div>

          <div className="pt-2 border-t border-[var(--border-subtle)] space-y-2">
            <div className="font-semibold">Text Overlay & Brand Watermark</div>
            <div className="grid grid-cols-2 gap-2">
              <input value={textOverlay} onChange={(e) => setTextOverlay(e.target.value)} placeholder="On-screen headline text..." className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
              <select value={textPosition} onChange={(e) => setTextPosition(e.target.value)} className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]">
                <option value="top">Top</option>
                <option value="center">Center</option>
                <option value="bottom">Bottom</option>
              </select>
              <input value={textColor} onChange={(e) => setTextColor(e.target.value)} placeholder="#ffffff" className="px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
              <input type="number" value={textSize} onChange={(e) => setTextSize(Number(e.target.value))} placeholder="Font px" className="px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </div>
            <div className="grid grid-cols-2 gap-2">
              <input value={watermarkText} onChange={(e) => setWatermarkText(e.target.value)} placeholder="Brand watermark" className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
              <label className="flex items-center gap-2">
                Opacity {watermarkOpacity.toFixed(2)}
                <input type="range" min="0.1" max="1" step="0.05" value={watermarkOpacity} onChange={(e) => setWatermarkOpacity(Number(e.target.value))} className="flex-1 accent-olive-500" />
              </label>
            </div>
          </div>

          <div className="pt-2 border-t border-[var(--border-subtle)] space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-semibold">Editable Subtitles</span>
              <button
                type="button"
                onClick={() => setSubtitles((s) => [...s, { start: 2.5, end: 5.0, text: "" }])}
                className="px-2 py-0.5 rounded bg-[var(--bg-muted)] hover:bg-olive-500/20"
              >
                + Add Cue
              </button>
            </div>
            {subtitles.map((cue, idx) => (
              <div key={idx} className="grid grid-cols-12 gap-1.5 items-center">
                <input
                  type="number"
                  step="0.1"
                  value={cue.start}
                  onChange={(e) => setSubtitles((all) => all.map((c, i) => (i === idx ? { ...c, start: Number(e.target.value) } : c)))}
                  className="col-span-2 px-1.5 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                />
                <input
                  type="number"
                  step="0.1"
                  value={cue.end}
                  onChange={(e) => setSubtitles((all) => all.map((c, i) => (i === idx ? { ...c, end: Number(e.target.value) } : c)))}
                  className="col-span-2 px-1.5 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                />
                <input
                  value={cue.text}
                  onChange={(e) => setSubtitles((all) => all.map((c, i) => (i === idx ? { ...c, text: e.target.value } : c)))}
                  placeholder="Subtitle line..."
                  className="col-span-7 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                />
                <button
                  type="button"
                  onClick={() => setSubtitles((all) => all.filter((_, i) => i !== idx))}
                  className="col-span-1 text-red-400 hover:text-red-300"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>

          <div className="pt-2 border-t border-[var(--border-subtle)] grid grid-cols-2 gap-2">
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={muteAudio} onChange={(e) => setMuteAudio(e.target.checked)} className="accent-olive-500" />
              Mute Audio
            </label>
            <label>
              Volume ({audioVolume.toFixed(1)}x)
              <input type="range" min="0" max="2" step="0.1" value={audioVolume} onChange={(e) => setAudioVolume(Number(e.target.value))} className="w-full accent-olive-500" />
            </label>
            <label>
              Fade-in (s)
              <input type="number" step="0.1" min="0" value={fadeIn} onChange={(e) => setFadeIn(Number(e.target.value))} className="w-full mt-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
            <label>
              Fade-out (s)
              <input type="number" step="0.1" min="0" value={fadeOut} onChange={(e) => setFadeOut(Number(e.target.value))} className="w-full mt-1 px-2 py-1 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
            <label>
              Speed ({speed.toFixed(2)}x)
              <input type="range" min="0.5" max="2" step="0.05" value={speed} onChange={(e) => setSpeed(Number(e.target.value))} className="w-full accent-olive-500" />
            </label>
            <label>
              Contrast ({contrast.toFixed(2)})
              <input type="range" min="0.7" max="1.5" step="0.05" value={contrast} onChange={(e) => setContrast(Number(e.target.value))} className="w-full accent-olive-500" />
            </label>
          </div>
        </div>
      </div>
    </div>
  );
}

// ---------------- 4. Multi-Platform Composer ----------------

export function HubComposerView({ brand, onNavigate }: BrandProps) {
  const [assets, setAssets] = useState<HubMediaAsset[]>([]);
  const [selectedPlatforms, setSelectedPlatforms] = useState<string[]>(["Instagram", "YouTube"]);
  const [title, setTitle] = useState(`${brand.name} Showcase Post`);
  const [caption, setCaption] = useState(`${brand.tagline || brand.name} — ${brand.cta_text || "Discover verified stories."}`);
  const [hashtags, setHashtags] = useState(`#${brand.slug.replace(/-/g, "")} #SocialHub`);
  const [mediaId, setMediaId] = useState<number | null>(null);
  const [scheduledFor, setScheduledFor] = useState("2026-12-30T10:30");
  const [perPlatformCaption, setPerPlatformCaption] = useState<Record<string, string>>({});
  const [utmSource, setUtmSource] = useState("social_hub");
  const [utmMedium, setUtmMedium] = useState("organic_social");
  const [utmCampaign, setUtmCampaign] = useState(brand.slug);
  const [submitReview, setSubmitReview] = useState(true);
  const [recentPosts, setRecentPosts] = useState<HubPost[]>([]);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const loadComposerData = useCallback(() => {
    apiFetch<{ assets: HubMediaAsset[] }>(`/api/hub/brands/${brand.id}/media?rights_status=verified`).then((d) => {
      setAssets(d.assets);
      const preferred = d.assets.find((a) => !a.is_original && a.media_type === "video") || d.assets[0];
      if (preferred) setMediaId((prev) => prev ?? preferred.id);
    });
    apiFetch<{ posts: HubPost[] }>(`/api/hub/brands/${brand.id}/posts`).then((d) => setRecentPosts(d.posts.slice(0, 6)));
  }, [brand.id]);

  useEffect(() => {
    loadComposerData();
  }, [loadComposerData]);

  const togglePlatform = (p: string) => {
    setSelectedPlatforms((prev) => (prev.includes(p) ? prev.filter((x) => x !== p) : [...prev, p]));
  };

  const submitPost = async (asReview: boolean) => {
    if (busy) return;
    setMsg("");
    setErr("");
    if (selectedPlatforms.length === 0) {
      setErr("Select at least one platform.");
      return;
    }
    setBusy(true);
    try {
      const res = await apiFetch<{ post: HubPost; duplicate_warning?: string }>(`/api/hub/brands/${brand.id}/posts`, {
        method: "POST",
        body: JSON.stringify({
          title,
          caption,
          hashtags,
          media_asset_id: mediaId,
          scheduled_for: scheduledFor || null,
          timezone: brand.timezone || "Asia/Kolkata",
          utm_params: { utm_source: utmSource, utm_medium: utmMedium, utm_campaign: utmCampaign },
          submit_for_review: asReview,
          targets: selectedPlatforms.map((pl) => ({
            platform: pl,
            caption: perPlatformCaption[pl] || caption,
            hashtags,
            media_asset_id: mediaId,
            utm_url: brand.website ? `${brand.website}?utm_source=${pl.toLowerCase()}&utm_medium=${utmMedium}&utm_campaign=${utmCampaign}` : "",
          })),
        }),
      });
      setMsg(
        `Saved post #${res.post.id} (${res.post.workflow_state}).${res.duplicate_warning ? " Warning: " + res.duplicate_warning : ""}`
      );
      loadComposerData();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Failed to create draft");
    } finally {
      setBusy(false);
    }
  };

  const createDraft = async (e: React.FormEvent) => {
    e.preventDefault();
    await submitPost(submitReview);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <FileVideo className="w-5 h-5 text-olive-500" /> {brand.name} — Create Post (Multi-Platform Composer)
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            Customize captions per platform, check character & media warnings, attach UTM tracking, and route to Approvals.
          </p>
        </div>
        <button
          onClick={() => onNavigate?.("hub-approvals")}
          className="px-3 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] text-xs hover:bg-[var(--bg-muted)]"
        >
          Go to Approvals →
        </button>
      </div>

      {err && <div className="p-2.5 rounded-lg bg-red-500/10 border border-red-500/30 text-xs text-red-400">{err}</div>}
      {msg && <div className="p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-300">{msg}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <form onSubmit={createDraft} className="lg:col-span-7 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div>
            <div className="font-semibold mb-1.5">Select Target Platforms</div>
            <div className="flex flex-wrap gap-1.5">
              {Object.keys(PLATFORM_META).map((pl) => {
                const active = selectedPlatforms.includes(pl);
                return (
                  <button
                    key={pl}
                    type="button"
                    onClick={() => togglePlatform(pl)}
                    className={`px-2.5 py-1 rounded-lg border text-xs font-medium transition ${
                      active ? "bg-olive-600 text-white border-olive-500" : "border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                    }`}
                  >
                    {pl}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <label>
              Post Title
              <input value={title} onChange={(e) => setTitle(e.target.value)} className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
            <label>
              Licensed Media Asset
              <select
                value={mediaId ?? ""}
                onChange={(e) => setMediaId(e.target.value ? Number(e.target.value) : null)}
                className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="">No media attached</option>
                {assets.map((a) => (
                  <option key={a.id} value={a.id}>
                    #{a.id} {a.title} ({a.is_original ? "Original" : "Rendered"})
                  </option>
                ))}
              </select>
            </label>
          </div>

          <label className="block">
            Base Caption
            <textarea rows={3} value={caption} onChange={(e) => setCaption(e.target.value)} className="w-full mt-1 p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
          </label>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <label>
              Hashtags
              <input value={hashtags} onChange={(e) => setHashtags(e.target.value)} className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
            <label>
              Schedule Time ({brand.timezone})
              <input type="datetime-local" value={scheduledFor} onChange={(e) => setScheduledFor(e.target.value)} className="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            </label>
          </div>

          <div className="grid grid-cols-3 gap-2">
            <input value={utmSource} onChange={(e) => setUtmSource(e.target.value)} placeholder="utm_source" className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <input value={utmMedium} onChange={(e) => setUtmMedium(e.target.value)} placeholder="utm_medium" className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
            <input value={utmCampaign} onChange={(e) => setUtmCampaign(e.target.value)} placeholder="utm_campaign" className="px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]" />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
            <span className="text-[11px] text-[var(--text-secondary)]">
              Save as Draft for later edits or submit straight to Approvals.
            </span>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => submitPost(false)}
                className="px-4 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] hover:bg-[var(--bg-muted)] font-semibold disabled:opacity-50"
              >
                {busy ? "Saving..." : "Save as Draft"}
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => submitPost(true)}
                className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white font-semibold disabled:opacity-50"
              >
                {busy ? "Submitting..." : "Create & Submit for Review"}
              </button>
            </div>
          </div>

          {err && <div className="p-2.5 rounded-lg bg-red-500/10 border border-red-500/30 text-xs text-red-400">{err}</div>}
          {msg && (
            <div className="p-2.5 rounded-lg bg-emerald-500/15 border border-emerald-500/40 text-xs text-emerald-200 flex flex-wrap items-center justify-between gap-2">
              <span>{msg}</span>
              <button
                type="button"
                onClick={() => onNavigate?.("hub-approvals")}
                className="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white font-semibold"
              >
                Open in Approvals →
              </button>
            </div>
          )}

          {recentPosts.length > 0 && (
            <div className="pt-3 border-t border-[var(--border-subtle)] space-y-1.5">
              <div className="font-semibold text-[11px] text-[var(--text-secondary)]">
                Recent {brand.name} Drafts &amp; Posts ({recentPosts.length})
              </div>
              {recentPosts.map((rp) => (
                <div key={rp.id} className="p-2 rounded-lg bg-[var(--bg-muted)] flex items-center justify-between gap-2 text-[11px]">
                  <span className="truncate font-medium">#{rp.id} {rp.title} ({rp.platform})</span>
                  <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 font-semibold uppercase shrink-0">
                    {rp.workflow_state}
                  </span>
                </div>
              ))}
            </div>
          )}
        </form>

        {/* Per-Platform Previews & Overrides */}
        <div className="lg:col-span-5 space-y-3 text-xs">
          <div className="font-semibold text-sm">Platform-Specific Previews & Overrides</div>
          {selectedPlatforms.map((pl) => {
            const meta = PLATFORM_META[pl] || { charLimit: 2200, aspects: ["9:16"], note: "" };
            const txt = perPlatformCaption[pl] ?? caption;
            const overLimit = txt.length > meta.charLimit;
            return (
              <div key={pl} className="p-3 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-olive-400">{pl}</span>
                  <span className={`font-mono text-[11px] ${overLimit ? "text-red-400" : "text-[var(--text-secondary)]"}`}>
                    {txt.length} / {meta.charLimit} chars
                  </span>
                </div>
                <div className="text-[11px] text-[var(--text-secondary)]">{meta.note}</div>
                {overLimit && (
                  <div className="p-1.5 rounded bg-red-500/10 text-red-400 flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5" /> Exceeds {pl} character limit!
                  </div>
                )}
                <textarea
                  rows={2}
                  value={txt}
                  onChange={(e) => setPerPlatformCaption((prev) => ({ ...prev, [pl]: e.target.value }))}
                  className="w-full p-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
                />
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

// ---------------- 5. Calendar & Approvals ----------------

export function HubCalendarAndApprovalsView({
  brand,
  mode,
  onBrandUpdated,
}: BrandProps & { mode: "calendar" | "approvals" }) {
  const [posts, setPosts] = useState<HubPost[]>([]);
  const [viewType, setViewType] = useState<"month" | "week" | "list">("week");
  const [platformFilter, setPlatformFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [dragPostId, setDragPostId] = useState<number | null>(null);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = useCallback(() => {
    const q = new URLSearchParams();
    if (platformFilter) q.set("platform", platformFilter);
    if (statusFilter) q.set("status_filter", statusFilter);
    apiFetch<{ posts: HubPost[] }>(`/api/hub/brands/${brand.id}/posts?${q.toString()}`)
      .then((d) => setPosts(d.posts))
      .catch((e) => setErr(e.message));
  }, [brand.id, platformFilter, statusFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const act = async (postId: number, action: "submit" | "approve" | "request-changes" | "reopen") => {
    setMsg("");
    setErr("");
    try {
      await apiFetch(`/api/hub/brands/${brand.id}/posts/${postId}/${action}`, {
        method: "POST",
        body: JSON.stringify({ comment: `${action} via Social Hub` }),
      });
      setMsg(`Post #${postId} updated (${action}).`);
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Action failed");
    }
  };

  const scheduleDemo = async (post: HubPost, targetMode: "demo" | "live" = "demo") => {
    setMsg("");
    setErr("");
    try {
      const res = await apiFetch<{ job: { status: string; notice: string }; idempotent_replay: boolean }>(
        `/api/hub/brands/${brand.id}/posts/${post.id}/schedule`,
        {
          method: "POST",
          body: JSON.stringify({
            idempotency_key: `${targetMode}-${brand.id}-${post.id}-${post.scheduled_for || "now"}`,
            mode: targetMode,
          }),
        }
      );
      setMsg(
        `#${post.id}: ${res.job.notice}${res.idempotent_replay ? " — Idempotent replay (no duplicate created)" : ""}`
      );
      load();
    } catch (ex: unknown) {
      setErr(ex instanceof Error ? ex.message : "Action blocked");
    }
  };

  const togglePauseAll = async () => {
    await apiFetch(`/api/hub/brands/${brand.id}/pause-publishing?paused=${!brand.publishing_paused}`, {
      method: "POST",
    });
    onBrandUpdated?.();
  };

  const handleDropDay = async (dayIso: string) => {
    if (!dragPostId) return;
    const p = posts.find((x) => x.id === dragPostId);
    setDragPostId(null);
    if (!p || p.workflow_state === "Approved") {
      setErr("Approved posts are read-only unless reopened first.");
      return;
    }
    await apiFetch(`/api/hub/brands/${brand.id}/posts/${p.id}`, {
      method: "PATCH",
      body: JSON.stringify({
        title: p.title,
        caption: p.caption,
        hashtags: p.hashtags,
        scheduled_for: `${dayIso}T10:30:00`,
      }),
    }).catch((e) => setErr(e.message));
    load();
  };

  const days = ["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02", "2027-01-03"];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            {mode === "calendar" ? <CalendarIcon className="w-5 h-5 text-olive-500" /> : <CheckCircle2 className="w-5 h-5 text-olive-500" />}
            {brand.name} — {mode === "calendar" ? "Calendar & Demo Schedule" : "Approvals & Publish Gate"}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            Timezone: {brand.timezone} • Demo Mode only (local queue — never publishes without official Live OAuth).
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <button
            onClick={togglePauseAll}
            className={`px-3 py-1.5 rounded-lg border font-medium flex items-center gap-1.5 ${
              brand.publishing_paused ? "border-red-500 bg-red-500/15 text-red-300" : "border-[var(--border-subtle)] bg-[var(--bg-panel)]"
            }`}
          >
            <PauseCircle className="w-3.5 h-3.5" />
            {brand.publishing_paused ? "Publishing Paused (Click to Resume)" : "Pause All Publishing"}
          </button>
          {mode === "calendar" && (
            <div className="inline-flex rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)] p-0.5">
              {(["month", "week", "list"] as const).map((v) => (
                <button
                  key={v}
                  onClick={() => setViewType(v)}
                  className={`px-2.5 py-1 rounded capitalize ${viewType === v ? "bg-olive-600 text-white" : ""}`}
                >
                  {v}
                </button>
              ))}
            </div>
          )}
          <select value={platformFilter} onChange={(e) => setPlatformFilter(e.target.value)} className="px-2 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
            <option value="">All Platforms</option>
            {Object.keys(PLATFORM_META).map((p) => (
              <option key={p}>{p}</option>
            ))}
          </select>
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="px-2 py-1.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-panel)]">
            <option value="">All States</option>
            {["Draft", "In Review", "Changes Requested", "Approved", "Scheduled"].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      {err && (
        <div className="p-3 rounded-xl border border-red-500/35 bg-red-500/10 text-xs text-red-300 flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 shrink-0" /> {err}
        </div>
      )}
      {msg && (
        <div className="p-3 rounded-xl border border-emerald-500/35 bg-emerald-500/10 text-xs text-emerald-300 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" /> {msg}
        </div>
      )}

      {mode === "calendar" && viewType !== "list" && (
        <div className={`grid gap-2 text-xs ${viewType === "week" ? "grid-cols-1 sm:grid-cols-7" : "grid-cols-2 sm:grid-cols-7"}`}>
          {days.map((d) => {
            const dayPosts = posts.filter((p) => (p.scheduled_for || "").startsWith(d));
            return (
              <div
                key={d}
                onDragOver={(e) => e.preventDefault()}
                onDrop={() => handleDropDay(d)}
                className="p-2.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] min-h-[150px] space-y-2"
              >
                <div className="font-mono text-[11px] font-semibold text-[var(--text-secondary)] border-b border-[var(--border-subtle)] pb-1">
                  {d}
                </div>
                {dayPosts.map((p) => (
                  <div
                    key={p.id}
                    draggable={p.workflow_state !== "Approved"}
                    onDragStart={() => setDragPostId(p.id)}
                    className="p-2 rounded-lg bg-[var(--bg-muted)] border border-olive-500/25 space-y-1 cursor-grab"
                  >
                    <div className="font-semibold truncate">{p.title}</div>
                    <div className="text-[10px] text-olive-400">{p.platform}</div>
                    <div className="text-[10px] uppercase font-medium text-amber-300">{p.workflow_state}</div>
                    {p.publish_status === "demo_scheduled" && (
                      <div className="text-[10px] text-emerald-400 font-semibold">Demo only — not published</div>
                    )}
                  </div>
                ))}
              </div>
            );
          })}
        </div>
      )}

      <div className="space-y-2.5">
        {posts.length === 0 ? (
          <div className="p-6 rounded-xl border border-dashed border-[var(--border-subtle)] text-center text-xs text-[var(--text-secondary)]">
            No posts in {brand.name} yet. Create a draft in Create Post first.
          </div>
        ) : (
          posts.map((p) => (
            <div key={p.id} className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs">
              <div className="space-y-1 min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="px-2 py-0.5 rounded bg-olive-500/15 text-olive-400 font-semibold">{p.platform}</span>
                  <span className="font-semibold">{p.title}</span>
                  <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 text-[10px] font-semibold uppercase">
                    {p.workflow_state}
                  </span>
                  {p.workflow_state === "Approved" && (
                    <span className="inline-flex items-center gap-1 text-[10px] text-emerald-400">
                      <Lock className="w-3 h-3" /> Read-only (Approved by {p.approved_by})
                    </span>
                  )}
                  {p.publish_status === "demo_scheduled" && (
                    <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 text-[10px] font-semibold">
                      Demo only — not published
                    </span>
                  )}
                </div>
                <div className="text-[var(--text-secondary)] truncate">{p.caption}</div>
                {p.scheduled_for && (
                  <div className="text-[11px] text-[var(--text-secondary)] flex items-center gap-1">
                    <Clock className="w-3 h-3" /> {p.scheduled_for} ({p.timezone})
                  </div>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-1.5 shrink-0">
                {p.workflow_state === "Draft" && (
                  <button onClick={() => act(p.id, "submit")} className="px-2.5 py-1.5 rounded bg-olive-600 text-white">
                    Submit Review
                  </button>
                )}
                {(p.workflow_state === "In Review" || p.workflow_state === "Changes Requested") && (
                  <>
                    <button onClick={() => act(p.id, "approve")} className="px-2.5 py-1.5 rounded bg-emerald-600 hover:bg-emerald-500 text-white inline-flex items-center gap-1">
                      <Check className="w-3.5 h-3.5" /> Approve
                    </button>
                    <button onClick={() => act(p.id, "request-changes")} className="px-2.5 py-1.5 rounded bg-amber-600/80 hover:bg-amber-500 text-white inline-flex items-center gap-1">
                      <RefreshCw className="w-3.5 h-3.5" /> Request Changes
                    </button>
                  </>
                )}
                {p.workflow_state === "Approved" && (
                  <button onClick={() => act(p.id, "reopen")} className="px-2.5 py-1.5 rounded border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] inline-flex items-center gap-1">
                    <RotateCcw className="w-3.5 h-3.5" /> Reopen
                  </button>
                )}
                <button
                  onClick={() => scheduleDemo(p, "demo")}
                  className="px-2.5 py-1.5 rounded bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold inline-flex items-center gap-1"
                >
                  <Send className="w-3.5 h-3.5" /> Demo Schedule
                </button>
                <button
                  onClick={() => scheduleDemo(p, "live")}
                  className="px-2.5 py-1.5 rounded border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-300 font-semibold inline-flex items-center gap-1"
                >
                  <Send className="w-3.5 h-3.5" /> Publish Live (OAuth)
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
