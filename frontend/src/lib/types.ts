export type ModuleId =
  | "dashboard"
  | "hub-calendar"
  | "hub-composer"
  | "hub-video-studio"
  | "hub-media-library"
  | "hub-approvals"
  | "hub-inbox"
  | "hub-analytics"
  | "hub-campaigns"
  | "hub-social-accounts"
  | "hub-brand-settings"
  | "hub-team"
  | "hub-audit"
  | "projects"
  | "film-studio"
  | "video-editor"
  | "image-studio"
  | "graphic-designer"
  | "voice-studio"
  | "avatar-studio"
  | "property-studio"
  | "media-library"
  | "brand-kit"
  | "ai-automation"
  | "social-planner"
  | "analytics"
  | "gpu-manager"
  | "model-manager"
  | "ai-gateway"
  | "integrations"
  | "team-management"
  | "settings";

export interface UserInfo {
  id: number;
  name: string;
  email: string;
  role: string;
  preferred_language?: "hinglish" | "hindi" | "english";
  permissions: string[];
}

export interface HardwareTelemetry {
  os: string;
  processor: string;
  cpu_cores_physical: number;
  cpu_cores_logical: number;
  cpu_usage_pct: number;
  ram_total_gb: number;
  ram_available_gb: number;
  ram_used_pct: number;
  disk_free_gb: number;
  cuda_available: boolean;
  integrated_gpu: string;
  ffmpeg_available: boolean;
}

export interface MediaAsset {
  id: number;
  title: string;
  media_type: "image" | "video" | "audio" | "subtitle" | "poster";
  category: string;
  mime_type: string;
  width: number;
  height: number;
  duration_sec: number;
  file_size_bytes: number;
  is_ai_generated: boolean;
  is_virtual_staging: boolean;
  reality_lock_score: number | null;
  reality_lock_passed: boolean | null;
  property_id: number | null;
  meta: Record<string, unknown>;
  created_at: string;
}

export interface PropertyListing {
  id: number;
  external_id: string;
  title: string;
  sector: string;
  society: string;
  property_type: string;
  listing_type: string;
  bhk: string;
  floor: string;
  furnishing: string;
  price_display: string;
  size_sqft: string;
  availability: string;
  amenities: string[];
  verified_description: string;
  reality_lock_enabled: boolean;
  asset_count: number;
  preview_asset_id: number | null;
  assets: Array<{
    id: number;
    title: string;
    media_type: string;
    category: string;
    width: number;
    height: number;
    file_size_bytes: number;
  }>;
}

export interface BrandKit {
  id: number;
  name: string;
  tagline: string;
  primary_color: string;
  secondary_color: string;
  accent_color: string;
  font_heading: string;
  font_body: string;
  watermark_text: string;
  website: string;
  contact_phone: string;
  contact_email: string;
  social_handles: Record<string, string>;
  is_default: boolean;
}

export interface GPUProvider {
  id: number;
  slug: string;
  name: string;
  status: string;
  gpu_model: string;
  vram_gb: number;
  requires_card: boolean;
  quota_label: string;
  quota_remaining_pct: number;
  session_limit_hours: number;
  commercial_allowed: boolean;
  automation_mode: string;
  storage_limit_gb: number;
  supported_models: string[];
  notes: string;
  has_token: boolean;
  masked_token: string;
}

export interface GPUJob {
  id: number;
  job_key: string;
  task_type: string;
  model_id: string;
  provider_slug: string;
  status: string;
  progress: number;
  vram_required_gb: number;
  payload: Record<string, unknown>;
  result: Record<string, unknown>;
  has_notebook: boolean;
  error_message: string;
  retry_count: number;
  created_by: string;
  created_at: string;
}

export interface AIModel {
  id: number;
  model_key: string;
  name: string;
  category: string;
  version: string;
  repo_id: string;
  license_name: string;
  commercial_permitted: boolean;
  commercial_notes: string;
  min_vram_gb: number;
  cpu_compatible: boolean;
  quantization: string;
  runtime_backend: string;
  enabled: boolean;
}

export interface WorkflowDef {
  id: number;
  name: string;
  description: string;
  schedule_cron: string;
  is_active: boolean;
  nodes: Array<{ id: string; type: string; label: string; x: number; y: number }>;
  edges: Array<{ from: string; to: string }>;
}

export interface SocialPost {
  id: number;
  platform: string;
  title: string;
  caption: string;
  hashtags: string;
  media_asset_id: number | null;
  property_id: number | null;
  scheduled_for: string | null;
  approval_status: string;
  publish_status: string;
  approved_by: string;
  error_detail: string;
  created_at: string;
}

export interface IntegrationItem {
  id: number;
  slug: string;
  name: string;
  category: string;
  status: string;
  free_tier_notes: string;
  endpoint_url: string;
  has_credentials: boolean;
  last_error: string;
}

export interface HubBrand {
  id: number;
  slug: string;
  name: string;
  tagline: string;
  logo_url: string;
  primary_color: string;
  secondary_color: string;
  accent_color: string;
  website: string;
  timezone: string;
  cta_text: string;
  brand_voice: string;
  watermark_text: string;
  is_archived: boolean;
  publishing_paused: boolean;
  require_approval: boolean;
  created_at: string;
}

export interface HubMediaAsset {
  id: number;
  brand_id: number;
  title: string;
  media_type: "image" | "video" | "audio";
  category: string;
  folder: string;
  tags: string[];
  product_name: string;
  occasion: string;
  campaign_name: string;
  mime_type: string;
  width: number;
  height: number;
  duration_sec: number;
  file_size_bytes: number;
  is_original: boolean;
  parent_asset_id: number | null;
  rights_status: "verified" | "missing" | "expired";
  license: {
    source_url: string;
    creator_source: string;
    commercial_use: boolean;
    editing_permitted: boolean;
    license_expiry: string | null;
    rights_confirmed: boolean;
    notes: string;
  } | null;
  created_at: string;
}

export interface HubVideoProject {
  id: number;
  brand_id: number;
  source_asset_id: number;
  title: string;
  current_version: number;
  status: string;
  template_name: string;
  versions: Array<{
    id: number;
    version_number: number;
    label: string;
    rendered_asset_id: number | null;
    cover_asset_id: number | null;
    render_status: string;
    playable_verified: boolean;
    error_message: string;
    edit_spec: Record<string, unknown>;
    created_at: string;
  }>;
}

export interface HubPost {
  id: number;
  brand_id: number;
  campaign_id: number | null;
  platform: string;
  title: string;
  caption: string;
  hashtags: string;
  media_asset_id: number | null;
  scheduled_for: string | null;
  timezone: string;
  workflow_state: string;
  approval_status: string;
  publish_status: string;
  approved_by: string;
  utm_params: Record<string, string>;
  tags_meta: Record<string, string>;
  error_detail: string;
  created_by: string;
  created_at: string;
  targets: Array<{
    id: number;
    platform: string;
    caption: string;
    hashtags: string;
    media_asset_id: number | null;
    utm_url: string;
    warnings: string[];
    status: string;
  }>;
  approvals: Array<{
    id: number;
    action: string;
    actor_email: string;
    comment: string;
    created_at: string;
  }>;
  publish_jobs: Array<{
    id: number;
    idempotency_key: string;
    mode: string;
    status: string;
    notice: string;
    scheduled_for: string | null;
    last_error: string;
  }>;
}

export interface HubProviderSpec {
  slug: string;
  provider_group: string;
  provider_name: string;
  auth_method: string;
  authorization_url: string;
  token_url: string;
  default_redirect_uri: string;
  scopes: string[];
  env_var_names: string[];
  configured: boolean;
  config_source: string;
  missing_env_vars: string[];
  capabilities: Record<string, boolean>;
  token_refresh_logic: string;
  webhook_support: { supported: boolean; events: string[] };
  rate_limit_notes: string;
  publish_methods: string[];
  analytics_methods: string[];
  inbox_methods: string[];
  requires_app_review: boolean;
  requires_paid_tier: boolean;
  phase: string;
  last_error: string;
  limitations: string;
  character_limit: number;
  supported_aspects: string[];
}
