"""SQLAlchemy ORM models for Olive AI Studio."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(40), nullable=False, default="Viewer")
    preferred_language = Column(String(20), nullable=False, default="hinglish")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class SessionRecord(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    jti = Column(String(80), unique=True, index=True, nullable=False)
    user_agent = Column(String(255), default="")
    revoked = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=True, index=True)
    user_id = Column(Integer, nullable=True)
    user_email = Column(String(180), default="system")
    action = Column(String(100), nullable=False)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(80), default="")
    details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, index=True, nullable=False)
    name = Column(String(140), nullable=False)
    tagline = Column(String(255), default="")
    logo_url = Column(String(500), default="")
    primary_color = Column(String(20), default="#42562e")
    secondary_color = Column(String(20), default="#d4af37")
    accent_color = Column(String(20), default="#f5f7f0")
    website = Column(String(255), default="")
    timezone = Column(String(80), default="Asia/Kolkata", nullable=False)
    cta_text = Column(String(160), default="")
    brand_voice = Column(Text, default="")
    watermark_text = Column(String(120), default="")
    is_archived = Column(Boolean, default=False, nullable=False)
    publishing_paused = Column(Boolean, default=False, nullable=False)
    require_approval = Column(Boolean, default=True, nullable=False)
    settings_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)


class BrandMembership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    role = Column(String(40), nullable=False, default="Viewer")  # Owner, Admin, Editor, Creator, Approver, Viewer
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class BrandKit(Base):
    __tablename__ = "brand_kits"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    tagline = Column(String(255), default="")
    primary_color = Column(String(20), default="#42562e")
    secondary_color = Column(String(20), default="#d4af37")
    accent_color = Column(String(20), default="#f5f7f0")
    font_heading = Column(String(80), default="Inter")
    font_body = Column(String(80), default="Inter")
    logo_path = Column(String(500), default="")
    watermark_text = Column(String(120), default="OLIVE ESTATE | GURGAON")
    website = Column(String(255), default="")
    contact_phone = Column(String(80), default="")
    contact_email = Column(String(120), default="")
    social_handles = Column(JSON, default=dict)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=True, index=True, default=1)
    name = Column(String(180), nullable=False)
    module = Column(String(60), default="real-estate")
    description = Column(Text, default="")
    status = Column(String(40), default="draft")  # draft, in_review, approved, archived
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=True)
    brand_kit_id = Column(Integer, ForeignKey("brand_kits.id"), nullable=True)
    timeline_state = Column(JSON, default=dict)
    canvas_state = Column(JSON, default=dict)
    storyboard_state = Column(JSON, default=dict)
    allowed_roles = Column(JSON, default=list)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class PropertyListing(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(100), unique=True, index=True, nullable=False)
    title = Column(String(220), nullable=False)
    sector = Column(String(100), default="")
    society = Column(String(160), default="")
    property_type = Column(String(80), default="Independent Floor")
    listing_type = Column(String(30), default="Rent")  # Rent, Sale
    bhk = Column(String(30), default="")
    floor = Column(String(50), default="")
    furnishing = Column(String(60), default="Semi-Furnished")
    price_display = Column(String(80), default="")
    size_sqft = Column(String(60), default="")
    availability = Column(String(60), default="Available")
    amenities = Column(JSON, default=list)
    verified_description = Column(Text, default="")
    source_folder = Column(String(500), default="")
    reality_lock_enabled = Column(Boolean, default=True, nullable=False)
    confidential_owner_note = Column(Text, default="")  # never exposed to public/social
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    assets = relationship("MediaAsset", back_populates="property_listing")


class MediaAsset(Base):
    __tablename__ = "media_assets"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=True, index=True, default=1)
    title = Column(String(220), nullable=False)
    media_type = Column(String(30), nullable=False)  # image, video, audio, subtitle, poster
    category = Column(String(60), default="property")  # property, render, voiceover, poster, virtual_staging
    folder = Column(String(120), default="General")
    tags = Column(JSON, default=list)
    product_name = Column(String(140), default="")
    occasion = Column(String(120), default="")
    campaign_name = Column(String(140), default="")
    file_path = Column(String(600), nullable=False)
    mime_type = Column(String(80), default="")
    width = Column(Integer, default=0)
    height = Column(Integer, default=0)
    duration_sec = Column(Float, default=0.0)
    file_size_bytes = Column(Integer, default=0)
    sha256 = Column(String(64), default="", index=True)
    is_original = Column(Boolean, default=True, nullable=False)
    parent_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=True)
    is_ai_generated = Column(Boolean, default=False)
    is_virtual_staging = Column(Boolean, default=False)
    reality_lock_score = Column(Float, nullable=True)
    reality_lock_passed = Column(Boolean, nullable=True)
    meta = Column(JSON, default=dict)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    property_listing = relationship("PropertyListing", back_populates="assets")


class GPUProvider(Base):
    __tablename__ = "gpu_providers"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(60), unique=True, index=True, nullable=False)
    name = Column(String(120), nullable=False)
    status = Column(String(40), nullable=False)  # Available, Busy, Offline, Quota Exhausted, Manual Execution Required, Not Eligible
    gpu_model = Column(String(120), default="")
    vram_gb = Column(Float, default=0.0)
    requires_card = Column(Boolean, default=False, nullable=False)
    quota_label = Column(String(160), default="")
    quota_remaining_pct = Column(Float, default=100.0)
    session_limit_hours = Column(Float, default=0.0)
    commercial_allowed = Column(Boolean, default=True)
    automation_mode = Column(String(60), default="local")  # local, api, notebook_manual, blocked
    storage_limit_gb = Column(Float, default=0.0)
    supported_models = Column(JSON, default=list)
    notes = Column(Text, default="")
    encrypted_token = Column(Text, default="")
    last_checked = Column(DateTime, default=_utcnow)


class GPUJob(Base):
    __tablename__ = "gpu_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_key = Column(String(80), unique=True, index=True, nullable=False)
    task_type = Column(String(80), nullable=False)
    model_id = Column(String(120), default="")
    provider_slug = Column(String(60), default="local-cpu")
    status = Column(String(40), default="queued")  # queued, running, completed, failed, paused_quota, manual_required
    progress = Column(Integer, default=0)
    vram_required_gb = Column(Float, default=0.0)
    payload = Column(JSON, default=dict)
    result = Column(JSON, default=dict)
    checkpoint_path = Column(String(500), default="")
    notebook_path = Column(String(500), default="")
    error_message = Column(Text, default="")
    retry_count = Column(Integer, default=0)
    created_by = Column(String(120), default="system")
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)


class AIModel(Base):
    __tablename__ = "ai_models"

    id = Column(Integer, primary_key=True, index=True)
    model_key = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(140), nullable=False)
    category = Column(String(60), nullable=False)
    version = Column(String(80), default="")
    repo_id = Column(String(180), default="")
    license_name = Column(String(100), nullable=False)
    commercial_permitted = Column(Boolean, default=True, nullable=False)
    commercial_notes = Column(Text, default="")
    min_vram_gb = Column(Float, default=0.0)
    cpu_compatible = Column(Boolean, default=False)
    quantization = Column(String(60), default="FP16")
    runtime_backend = Column(String(80), default="remote-gpu")
    enabled = Column(Boolean, default=True)
    benchmark_summary = Column(JSON, default=dict)


class WorkflowDefinition(Base):
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(160), nullable=False)
    description = Column(Text, default="")
    schedule_cron = Column(String(60), default="")
    is_active = Column(Boolean, default=True)
    nodes = Column(JSON, default=list)
    edges = Column(JSON, default=list)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    status = Column(String(40), default="running")  # running, waiting_approval, completed, failed
    logs = Column(JSON, default=list)
    outputs = Column(JSON, default=dict)
    started_at = Column(DateTime, default=_utcnow, nullable=False)
    finished_at = Column(DateTime, nullable=True)


class SocialPost(Base):
    __tablename__ = "social_posts"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=True, index=True, default=1)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)
    platform = Column(String(60), nullable=False)  # Instagram, Facebook, Threads, YouTube, Google Business Profile, LinkedIn, Pinterest, X
    title = Column(String(220), nullable=False)
    caption = Column(Text, default="")
    hashtags = Column(Text, default="")
    media_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=True)
    scheduled_for = Column(DateTime, nullable=True)
    timezone = Column(String(80), default="Asia/Kolkata")
    workflow_state = Column(String(40), default="Draft")  # Idea, Draft, In Review, Changes Requested, Approved, Scheduled, Publishing, Published, Failed, Cancelled
    approval_status = Column(String(40), default="draft")  # draft, pending_approval, approved, changes_requested, rejected
    publish_status = Column(String(40), default="not_published")  # not_published, demo_scheduled, scheduled, published, failed, cancelled
    approved_by = Column(String(120), default="")
    utm_params = Column(JSON, default=dict)
    tags_meta = Column(JSON, default=dict)
    error_detail = Column(Text, default="")
    metrics = Column(JSON, default=dict)
    created_by = Column(String(180), default="")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class IntegrationConfig(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(60), unique=True, index=True, nullable=False)
    name = Column(String(120), nullable=False)
    category = Column(String(60), nullable=False)  # crm, social, orchestration, llm, social_bridge
    status = Column(String(40), default="Offline")  # Connected, Offline, Not Eligible, Manual Bridge
    free_tier_notes = Column(Text, default="")
    endpoint_url = Column(String(300), default="")
    encrypted_credentials = Column(Text, default="")
    config_json = Column(JSON, default=dict)
    last_sync_at = Column(DateTime, nullable=True)
    last_error = Column(Text, default="")


class DevelopmentLogEntry(Base):
    __tablename__ = "development_logs"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(60), nullable=False)  # feature, benchmark, license, bugfix, compliance
    title = Column(String(200), nullable=False)
    status = Column(String(40), default="completed")
    details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class LLMProviderConfig(Base):
    __tablename__ = "llm_providers"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(60), unique=True, index=True, nullable=False)
    name = Column(String(120), nullable=False)
    status = Column(String(40), default="Offline")  # Available, Offline, Quota Exhausted, Not Eligible
    requires_card = Column(Boolean, default=False, nullable=False)
    default_model = Column(String(120), default="")
    models_supported = Column(JSON, default=list)
    endpoint_url = Column(String(300), default="")
    encrypted_api_key = Column(Text, default="")
    quota_remaining_pct = Column(Float, default=100.0)
    success_count = Column(Integer, default=0)
    failure_count = Column(Integer, default=0)
    notes = Column(Text, default="")
    last_error = Column(Text, default="")


class AssistantConversation(Base):
    __tablename__ = "assistant_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    title = Column(String(200), default="New Studio Assistant Chat")
    language = Column(String(30), default="hinglish")
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)


class AssistantMessage(Base):
    __tablename__ = "assistant_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("assistant_conversations.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant
    content = Column(Text, nullable=False)
    agent_plan = Column(JSON, default=list)
    execution_steps = Column(JSON, default=list)
    qc_report = Column(JSON, default=dict)
    generated_assets = Column(JSON, default=list)
    provider_used = Column(String(80), default="")
    requires_confirmation = Column(Boolean, default=False)
    confirmed = Column(Boolean, default=False)
    pending_action = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class AssistantMemory(Base):
    __tablename__ = "assistant_memory"

    id = Column(Integer, primary_key=True, index=True)
    scope = Column(String(40), nullable=False)  # company, user, project, style, workflow, model_perf
    memory_key = Column(String(120), nullable=False, index=True)
    memory_value = Column(Text, nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    approved_count = Column(Integer, default=1)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)


class UniversalProvider(Base):
    __tablename__ = "universal_providers"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, index=True, nullable=False)
    name = Column(String(140), nullable=False)
    vendor = Column(String(80), nullable=False)
    adapter_type = Column(String(40), nullable=False)  # openai_compat, gemini, cohere, cloudflare, ollama, mcp_http, local, paid_blocked
    protocol = Column(String(60), default="REST")
    capabilities = Column(JSON, default=list)  # text, reasoning, research, image, video, audio, automation
    status = Column(String(50), default="Offline")  # Available, Offline, Quota Exhausted, Inactive (Zero-Cost Policy)
    requires_card = Column(Boolean, default=False, nullable=False)
    commercial_permitted = Column(Boolean, default=True, nullable=False)
    free_quota_summary = Column(String(220), default="")
    base_url = Column(String(320), default="")
    default_model = Column(String(160), default="")
    discovered_models = Column(JSON, default=list)
    encrypted_api_key = Column(Text, default="")
    account_id = Column(String(120), default="")  # e.g., Cloudflare account ID
    permissions = Column(JSON, default=dict)  # allow_text, allow_vision, allow_automation, allow_property_data
    priority_score = Column(Integer, default=50)
    avg_latency_ms = Column(Float, default=0.0)
    success_count = Column(Integer, default=0)
    failure_count = Column(Integer, default=0)
    notes = Column(Text, default="")
    last_error = Column(Text, default="")
    is_custom = Column(Boolean, default=False)


# --- Social Hub Multi-Brand Entities ---

class AssetLicense(Base):
    __tablename__ = "licenses"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    media_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=False, index=True)
    source_url = Column(String(500), default="")
    creator_source = Column(String(200), default="")
    commercial_use = Column(Boolean, default=False, nullable=False)
    editing_permitted = Column(Boolean, default=False, nullable=False)
    license_expiry = Column(DateTime, nullable=True)
    rights_confirmed = Column(Boolean, default=False, nullable=False)
    rights_status = Column(String(40), default="missing", nullable=False)  # verified, missing, expired
    notes = Column(Text, default="")
    confirmed_by = Column(String(180), default="")
    confirmed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class MediaVariant(Base):
    __tablename__ = "media_variants"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    parent_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=False)
    rendered_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=False)
    variant_label = Column(String(120), default="")
    aspect_ratio = Column(String(20), default="9:16")
    platform_preset = Column(String(60), default="instagram_reel")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class SocialAccount(Base):
    __tablename__ = "social_accounts"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    provider_slug = Column(String(60), nullable=False)  # facebook_pages, instagram_pro, threads, youtube, pinterest_business, x_twitter, tiktok, linkedin, google_business_profile, demo_mock
    account_name = Column(String(160), nullable=False)
    handle = Column(String(120), default="")
    external_account_id = Column(String(160), default="")
    auth_method = Column(String(60), default="mock")  # oauth2_pkce, oauth2, api_key, service_account, mock
    mode = Column(String(20), default="demo")  # demo, live
    status = Column(String(40), default="Demo Connected")  # Demo Connected, Connected, Pending OAuth, Disconnected, Error, Not Eligible
    capabilities = Column(JSON, default=dict)
    encrypted_tokens = Column(Text, default="")
    discovered_targets = Column(JSON, default=list)
    last_error = Column(Text, default="")
    last_tested_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class OAuthAppConfig(Base):
    """Server-side encrypted Developer App credentials (never exposed to browser)."""
    __tablename__ = "oauth_app_configs"

    id = Column(Integer, primary_key=True, index=True)
    provider_group = Column(String(60), unique=True, index=True, nullable=False)  # google, meta, threads, pinterest, linkedin, tiktok, x_twitter
    encrypted_client_id = Column(Text, default="")
    encrypted_client_secret = Column(Text, default="")
    redirect_uri = Column(String(320), default="")
    updated_by = Column(String(180), default="")
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)


class OAuthConnection(Base):
    """Brand-scoped encrypted OAuth tokens & refresh rotation metadata."""
    __tablename__ = "oauth_connections"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    social_account_id = Column(Integer, ForeignKey("social_accounts.id"), nullable=False, index=True)
    provider_slug = Column(String(60), nullable=False)
    external_account_id = Column(String(160), default="")
    account_name = Column(String(160), default="")
    scopes = Column(JSON, default=list)
    encrypted_access_token = Column(Text, default="")
    encrypted_refresh_token = Column(Text, default="")
    token_expires_at = Column(DateTime, nullable=True)
    status = Column(String(40), default="connected")
    last_refreshed_at = Column(DateTime, nullable=True)
    last_error = Column(Text, default="")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    product = Column(String(140), default="")
    occasion = Column(String(120), default="")
    location = Column(String(140), default="")
    utm_source = Column(String(80), default="social_hub")
    utm_medium = Column(String(80), default="organic_social")
    utm_campaign = Column(String(120), default="")
    status = Column(String(40), default="active")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class VideoProject(Base):
    __tablename__ = "video_projects"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    source_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=False)
    title = Column(String(200), nullable=False)
    current_version = Column(Integer, default=1, nullable=False)
    status = Column(String(40), default="Original", nullable=False)  # Original, Edit v1, Changes Requested, Approved v2, Published
    template_name = Column(String(120), default="")
    created_by = Column(String(180), default="")
    created_at = Column(DateTime, default=_utcnow, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)


class VideoVersion(Base):
    __tablename__ = "video_versions"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    video_project_id = Column(Integer, ForeignKey("video_projects.id"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    label = Column(String(80), default="Edit v1")  # Original, Edit v1, Changes Requested, Approved v2, Published
    edit_spec = Column(JSON, default=dict)
    rendered_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=True)
    cover_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=True)
    render_status = Column(String(40), default="ready")  # queued, rendering, completed, failed
    playable_verified = Column(Boolean, default=False)
    error_message = Column(Text, default="")
    created_by = Column(String(180), default="")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class PostTarget(Base):
    __tablename__ = "post_targets"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    platform = Column(String(60), nullable=False)
    social_account_id = Column(Integer, ForeignKey("social_accounts.id"), nullable=True)
    caption = Column(Text, default="")
    hashtags = Column(Text, default="")
    media_asset_id = Column(Integer, ForeignKey("media_assets.id"), nullable=True)
    utm_url = Column(String(500), default="")
    warnings = Column(JSON, default=list)
    status = Column(String(40), default="draft")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class PostApproval(Base):
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    action = Column(String(40), nullable=False)  # submitted, approved, changes_requested, rejected, reopened
    actor_email = Column(String(180), nullable=False)
    comment = Column(Text, default="")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class PublishJob(Base):
    __tablename__ = "publish_jobs"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    idempotency_key = Column(String(120), unique=True, index=True, nullable=False)
    mode = Column(String(20), default="demo", nullable=False)  # demo, live
    status = Column(String(40), default="demo_scheduled", nullable=False)  # demo_scheduled, queued, publishing, published, failed, cancelled
    scheduled_for = Column(DateTime, nullable=True)
    attempts = Column(Integer, default=0, nullable=False)
    external_post_id = Column(String(160), default="")
    last_error = Column(Text, default="")
    notice = Column(String(255), default="Demo only — not published")
    created_by = Column(String(180), default="")
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class InboxThread(Base):
    __tablename__ = "inbox_threads"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    platform = Column(String(60), nullable=False)
    account_handle = Column(String(120), default="")
    thread_type = Column(String(30), default="comment")  # comment, dm
    author_name = Column(String(140), nullable=False)
    preview_text = Column(Text, default="")
    status = Column(String(30), default="unread")  # unread, assigned, resolved
    assigned_to = Column(String(180), default="")
    is_demo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class InboxMessage(Base):
    __tablename__ = "inbox_messages"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    thread_id = Column(Integer, ForeignKey("inbox_threads.id"), nullable=False, index=True)
    sender = Column(String(140), nullable=False)
    direction = Column(String(20), default="inbound")  # inbound, outbound
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class AnalyticsSnapshot(Base):
    __tablename__ = "analytics_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    platform = Column(String(60), nullable=False)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=True)
    metric_quality = Column(String(40), default="Unavailable", nullable=False)  # Verified provider metric, Estimated, Unavailable
    reach = Column(Integer, default=0)
    impressions = Column(Integer, default=0)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    saves = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    follower_delta = Column(Integer, default=0)
    recorded_at = Column(DateTime, default=_utcnow, nullable=False)
