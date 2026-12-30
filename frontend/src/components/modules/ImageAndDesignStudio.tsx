"use client";

import React, { useEffect, useState } from "react";
import { Download, Image as ImageIcon, Layers, Paintbrush, Scissors, Sparkles } from "lucide-react";
import { apiFetch, mediaFileUrl } from "@/lib/api";
import { useLanguage } from "@/lib/LanguageContext";
import type { MediaAsset } from "@/lib/types";

export function ImageStudioView() {
  const { t } = useLanguage();
  const [prompt, setPrompt] = useState("Minimalist architectural sunlight interior render, warm oak and olive tones");
  const [modelKey, setModelKey] = useState("flux.1-schnell");
  const [assets, setAssets] = useState<MediaAsset[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [cutoutId, setCutoutId] = useState<number | null>(null);
  const [jobResp, setJobResp] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    apiFetch<{ assets: MediaAsset[] }>("/api/media?media_type=image&limit=40").then((d) => {
      setAssets(d.assets);
      if (d.assets.length > 0) setSelectedId(d.assets[0].id);
    });
  }, []);

  const runGpuImageGen = async () => {
    const res = await apiFetch<Record<string, unknown>>("/api/gpu/jobs", {
      method: "POST",
      body: JSON.stringify({ task_type: "text_to_image", model_key: modelKey, payload: { prompt } }),
    });
    setJobResp(res);
  };

  const runCpuCutout = async () => {
    if (!selectedId) return;
    const res = await apiFetch<{ asset_id: number }>("/api/media/remove-bg", {
      method: "POST",
      body: JSON.stringify({ asset_id: selectedId }),
    });
    setCutoutId(res.asset_id);
  };

  const runCpuInpaint = async () => {
    if (!selectedId) return;
    const res = await apiFetch<{ asset_id: number }>("/api/media/inpaint", {
      method: "POST",
      body: JSON.stringify({ asset_id: selectedId, x_pct: 0.42, y_pct: 0.42, w_pct: 0.14, h_pct: 0.14 }),
    });
    setCutoutId(res.asset_id);
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-semibold flex items-center gap-2">
          <ImageIcon className="w-5 h-5 text-olive-500" /> {t("img.title")}
        </h1>
        <p className="text-xs text-[var(--text-secondary)]">
          {t("img.sub")}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
          <div className="text-sm font-semibold">{t("img.genTitle")}</div>
          <select
            value={modelKey}
            onChange={(e) => setModelKey(e.target.value)}
            className="w-full px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
          >
            <option value="flux.1-schnell">FLUX.1 [schnell] (Apache 2.0 — Commercial OK)</option>
            <option value="sdxl-1.0">SDXL 1.0 (Open RAIL++-M — Commercial OK)</option>
            <option value="qwen-image-edit-v1">Qwen-Image-Edit v1 (Apache 2.0)</option>
          </select>
          <textarea
            rows={3}
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            className="w-full p-2.5 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
          />
          <button
            onClick={runGpuImageGen}
            className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-xs font-medium flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" /> {t("img.dispatchBtn")}
          </button>
          {jobResp && (
            <div className="p-2.5 rounded-lg bg-[var(--bg-muted)] text-xs space-y-1">
              <div>{t("common.status")}: <strong>{String(jobResp.status)}</strong> ({String(jobResp.provider_slug)})</div>
              {Boolean(jobResp.error_message) && <div className="text-amber-300">{String(jobResp.error_message)}</div>}
            </div>
          )}
        </div>

        <div className="p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3">
          <div className="text-sm font-semibold flex items-center gap-1.5">
            <Scissors className="w-4 h-4 text-gold-400" /> {t("img.cutoutTitle")}
          </div>
          <select
            value={selectedId ?? ""}
            onChange={(e) => setSelectedId(Number(e.target.value))}
            className="w-full px-3 py-2 rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-canvas)] text-xs"
          >
            {assets.map((a) => (
              <option key={a.id} value={a.id}>
                #{a.id} — {a.title}
              </option>
            ))}
          </select>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={runCpuCutout}
              className="px-4 py-2 rounded-lg bg-gold-500 hover:bg-gold-400 text-olive-950 font-semibold text-xs"
            >
              {t("img.removeBg")}
            </button>
            <button
              onClick={runCpuInpaint}
              className="px-4 py-2 rounded-lg border border-[var(--border-subtle)] hover:bg-[var(--bg-muted)] font-medium text-xs"
            >
              {t("img.inpaint")}
            </button>
          </div>
          {cutoutId && (
            <img src={mediaFileUrl(cutoutId)} alt="Processed Output" className="w-full h-48 object-contain rounded-lg bg-[var(--bg-muted)]" />
          )}
        </div>
      </div>
    </div>
  );
}

export function GraphicDesignerView() {
  const { t } = useLanguage();
  const presets: Record<string, { w: number; h: number; label: string }> = {
    square: { w: 1080, h: 1080, label: "Instagram Square (1080×1080)" },
    portrait: { w: 1080, h: 1350, label: "Instagram Portrait (1080×1350)" },
    story: { w: 1080, h: 1920, label: "Reel / WhatsApp Story (1080×1920)" },
    youtube: { w: 1280, h: 720, label: "YouTube Thumbnail (1280×720)" },
    linkedin: { w: 1200, h: 628, label: "LinkedIn Banner (1200×628)" },
  };
  const [presetKey, setPresetKey] = useState("square");
  const [headline, setHeadline] = useState("LUXURY 3 BHK FLOOR • SECTOR 57");
  const [subline, setSubline] = useState("Olive Estate • Your Gateway to Gurgaon Real Estate.");
  const [badgeText, setBadgeText] = useState("FOR RENT • VERIFIED");
  const [headlinePos, setHeadlinePos] = useState({ x: 80, y: 892 });
  const [badgePos, setBadgePos] = useState({ x: 700, y: 46 });
  const [dragging, setDragging] = useState<"headline" | "badge" | null>(null);
  const [bgColor, setBgColor] = useState("#f5f7f0");
  const [accentColor, setAccentColor] = useState("#42562e");
  const [format, setFormat] = useState("png");
  const [assets, setAssets] = useState<MediaAsset[]>([]);
  const [photoId, setPhotoId] = useState<number | null>(null);
  const [renderedId, setRenderedId] = useState<number | null>(null);

  const dims = presets[presetKey] || presets.square;

  useEffect(() => {
    apiFetch<{ assets: MediaAsset[] }>("/api/media?media_type=image&limit=40").then((d) => {
      setAssets(d.assets);
      const preferred = d.assets.find((a) => a.category === "property") || d.assets[0];
      if (preferred) setPhotoId(preferred.id);
    });
  }, []);

  const exportDesign = async () => {
    const photoH = Math.round(dims.h * 0.56);
    const footerY = Math.max(220, dims.h - 210);
    const layers = [
      { type: "rect", x: 0, y: 0, width: dims.w, height: 140, color: accentColor, radius: 0 },
      { type: "text", x: 48, y: 42, text: "OLIVE ESTATE", font_size: 40, color: "#ffffff", bold: true },
      { type: "rect", x: badgePos.x, y: badgePos.y, width: 320, height: 48, color: "#d4af37", radius: 22 },
      { type: "text", x: badgePos.x + 20, y: badgePos.y + 11, text: badgeText, font_size: 20, color: "#171f10", bold: true },
      ...(photoId ? [{ type: "image", asset_id: photoId, x: 48, y: 170, width: dims.w - 96, height: photoH }] : []),
      { type: "rect", x: 48, y: footerY, width: dims.w - 96, height: 175, color: "#171f10", radius: 16 },
      { type: "text", x: headlinePos.x, y: Math.min(dims.h - 110, headlinePos.y), text: headline, font_size: 34, color: "#d4af37", bold: true },
      { type: "text", x: 80, y: footerY + 104, text: subline, font_size: 22, color: "#e8ede0", bold: false },
    ];
    const res = await apiFetch<{ asset_id: number }>("/api/studio/design-export", {
      method: "POST",
      body: JSON.stringify({
        width: dims.w,
        height: dims.h,
        background_color: bgColor,
        layers,
        output_format: format,
        title: `${headline} (${presetKey})`,
      }),
    });
    setRenderedId(res.asset_id);
  };

  const handleCanvasPointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!dragging) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const rx = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const ry = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
    const cx = Math.round(rx * dims.w);
    const cy = Math.round(ry * dims.h);
    if (dragging === "headline") setHeadlinePos({ x: cx, y: cy });
    if (dragging === "badge") setBadgePos({ x: cx, y: cy });
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-semibold flex items-center gap-2">
            <Paintbrush className="w-5 h-5 text-olive-500" /> {t("gfx.title")}
          </h1>
          <p className="text-xs text-[var(--text-secondary)]">
            {t("gfx.sub")}
          </p>
        </div>
        <button
          onClick={exportDesign}
          className="px-4 py-2 rounded-lg bg-olive-600 hover:bg-olive-500 text-white text-xs font-medium flex items-center gap-1.5"
        >
          <Download className="w-3.5 h-3.5" /> {t("gfx.exportBtn", { w: dims.w, h: dims.h, fmt: format.toUpperCase() })}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-4 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] space-y-3 text-xs">
          <div className="font-semibold flex items-center gap-1.5">
            <Layers className="w-3.5 h-3.5 text-olive-500" /> {t("gfx.inspector")}
          </div>
          <label className="block">
            {t("gfx.sizeLabel")}
            <select
              value={presetKey}
              onChange={(e) => {
                setPresetKey(e.target.value);
                setRenderedId(null);
              }}
              className="w-full mt-1 px-2.5 py-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              {Object.entries(presets).map(([k, v]) => (
                <option key={k} value={k}>
                  {v.label}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            {t("gfx.photoLayer")}
            <select
              value={photoId ?? ""}
              onChange={(e) => {
                setPhotoId(Number(e.target.value));
                setRenderedId(null);
              }}
              className="w-full mt-1 px-2.5 py-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            >
              {assets.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.title}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            {t("gfx.badgeText")}
            <input
              value={badgeText}
              onChange={(e) => {
                setBadgeText(e.target.value);
                setRenderedId(null);
              }}
              className="w-full mt-1 px-2.5 py-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label className="block">
            {t("gfx.headline")}
            <input
              value={headline}
              onChange={(e) => {
                setHeadline(e.target.value);
                setRenderedId(null);
              }}
              className="w-full mt-1 px-2.5 py-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <label className="block">
            {t("gfx.tagline")}
            <input
              value={subline}
              onChange={(e) => {
                setSubline(e.target.value);
                setRenderedId(null);
              }}
              className="w-full mt-1 px-2.5 py-2 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
            />
          </label>
          <div className="grid grid-cols-3 gap-2">
            <label>
              {t("gfx.bgColor")}
              <input type="color" value={bgColor} onChange={(e) => setBgColor(e.target.value)} className="w-full h-8 mt-1" />
            </label>
            <label>
              {t("gfx.brandBar")}
              <input type="color" value={accentColor} onChange={(e) => setAccentColor(e.target.value)} className="w-full h-8 mt-1" />
            </label>
            <label>
              {t("gfx.formatLabel")}
              <select
                value={format}
                onChange={(e) => setFormat(e.target.value)}
                className="w-full mt-1 px-2 py-1.5 rounded border border-[var(--border-subtle)] bg-[var(--bg-canvas)]"
              >
                <option value="png">PNG</option>
                <option value="jpeg">JPEG</option>
                <option value="webp">WebP</option>
              </select>
            </label>
          </div>
        </div>

        <div className="lg:col-span-8 p-4 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-panel)] flex flex-col items-center justify-center min-h-[440px]">
          {renderedId ? (
            <div className="space-y-2 text-center">
              <img src={mediaFileUrl(renderedId)} alt="Rendered Graphic" className="max-h-[400px] rounded-xl shadow-md" />
              <div className="flex items-center justify-center gap-4 text-xs">
                <a href={mediaFileUrl(renderedId)} download className="text-olive-400 hover:underline inline-flex items-center gap-1">
                  <Download className="w-3.5 h-3.5" /> {t("gfx.downloadCreative")}
                </a>
                <button onClick={() => setRenderedId(null)} className="text-[var(--text-secondary)] hover:underline">
                  {t("gfx.backCanvas")}
                </button>
              </div>
            </div>
          ) : (
            <div
              onPointerMove={handleCanvasPointerMove}
              onPointerUp={() => setDragging(null)}
              onPointerLeave={() => setDragging(null)}
              className="relative w-full max-w-[440px] rounded-xl shadow-lg overflow-hidden flex flex-col justify-between border border-[var(--border-subtle)] select-none"
              style={{ backgroundColor: bgColor, aspectRatio: `${dims.w} / ${dims.h}` }}
            >
              <div className="px-5 py-3.5 text-white font-bold tracking-wide text-sm" style={{ backgroundColor: accentColor }}>
                OLIVE ESTATE
              </div>
              <div
                onPointerDown={() => setDragging("badge")}
                style={{
                  left: `${(badgePos.x / dims.w) * 100}%`,
                  top: `${(badgePos.y / dims.h) * 100}%`,
                }}
                className="absolute z-10 cursor-move px-2.5 py-1 rounded-full bg-gold-500 text-olive-950 font-bold text-[10px] shadow"
                title="Drag badge"
              >
                {badgeText}
              </div>
              <div className="p-3 flex-1 flex items-center justify-center overflow-hidden">
                {photoId && <img src={mediaFileUrl(photoId)} alt="Preview" className="w-full h-full object-cover rounded-lg pointer-events-none" />}
              </div>
              <div className="mx-3 mb-3 p-3 rounded-lg bg-[#171f10] text-white">
                <div
                  onPointerDown={() => setDragging("headline")}
                  className="text-xs font-bold text-gold-400 truncate cursor-move"
                  title="Drag headline offset"
                >
                  {headline}
                </div>
                <div className="text-[10px] text-olive-200 truncate">{subline}</div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
