"""Official Social Provider Adapter System, Registry & Live OAuth2/PKCE Flows for Social Hub."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import urllib.parse
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.security import decrypt_secret, encrypt_secret


@dataclass
class ProviderSpec:
    slug: str
    provider_group: str  # demo, meta, threads, google, pinterest, linkedin, tiktok, x_twitter
    provider_name: str
    auth_method: str  # oauth2_pkce, oauth2, api_key, service_account, mock
    authorization_url: str
    token_url: str
    default_redirect_uri: str
    scopes: list[str]
    env_var_names: list[str]
    capabilities: dict[str, Any]
    token_refresh_logic: str
    webhook_support: dict[str, Any]
    rate_limit_notes: str
    publish_methods: list[str]
    analytics_methods: list[str]
    inbox_methods: list[str]
    requires_app_review: bool = False
    requires_paid_tier: bool = False
    uses_pkce: bool = False
    phase: str = "Phase 2"
    last_error: str = ""
    limitations: str = ""
    character_limit: int = 2200
    supported_aspects: list[str] = field(default_factory=lambda: ["9:16", "1:1", "4:5", "16:9"])


PROVIDER_REGISTRY: dict[str, ProviderSpec] = {
    "demo_mock": ProviderSpec(
        slug="demo_mock",
        provider_group="demo",
        provider_name="Demo Mock Connector (Local Only)",
        auth_method="mock",
        authorization_url="",
        token_url="",
        default_redirect_uri="",
        scopes=["demo:local"],
        env_var_names=[],
        capabilities={
            "publish_video": True,
            "publish_image": True,
            "schedule": True,
            "analytics": False,
            "inbox": False,
            "live_publish": False,
        },
        token_refresh_logic="No token required — local-only Demo Mode simulation.",
        webhook_support={"supported": False, "events": []},
        rate_limit_notes="Unlimited local demo actions. Never publishes externally.",
        publish_methods=["demo_schedule_only"],
        analytics_methods=[],
        inbox_methods=[],
        phase="Phase 1 (Local Demo)",
        limitations="Demo only — files and actions stay local; nothing is published to real social networks.",
        character_limit=2200,
    ),
    "facebook_pages": ProviderSpec(
        slug="facebook_pages",
        provider_group="meta",
        provider_name="Facebook Pages (Meta Graph API)",
        auth_method="oauth2",
        authorization_url="https://www.facebook.com/v21.0/dialog/oauth",
        token_url="https://graph.facebook.com/v21.0/oauth/access_token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/facebook_pages",
        scopes=["pages_show_list", "pages_read_engagement", "pages_manage_posts", "pages_manage_engagement", "read_insights"],
        env_var_names=["META_APP_ID", "META_APP_SECRET"],
        capabilities={
            "publish_video": True,
            "publish_image": True,
            "reels": True,
            "schedule": True,
            "analytics": True,
            "inbox": True,
            "live_publish": True,
        },
        token_refresh_logic="Exchange short-lived user token for 60-day long-lived token, then derive Page Access Token server-side.",
        webhook_support={"supported": True, "events": ["feed", "messages", "messaging_postbacks"]},
        rate_limit_notes="200 calls/user/hour (standard Meta Business Use Case Graph API limit).",
        publish_methods=["POST /{page-id}/videos", "POST /{page-id}/video_reels", "POST /{page-id}/photos"],
        analytics_methods=["GET /{page-id}/insights", "GET /{post-id}/insights"],
        inbox_methods=["GET /{page-id}/conversations", "POST /{page-id}/messages"],
        requires_app_review=True,
        phase="Phase 2 (Meta OAuth)",
        limitations="Requires Meta Developer App (free). Developer/Tester role works for testing; public users require Meta App Review.",
        character_limit=63206,
        supported_aspects=["9:16", "1:1", "4:5", "16:9"],
    ),
    "instagram_pro": ProviderSpec(
        slug="instagram_pro",
        provider_group="meta",
        provider_name="Instagram Professional (Graph API)",
        auth_method="oauth2",
        authorization_url="https://www.facebook.com/v21.0/dialog/oauth",
        token_url="https://graph.facebook.com/v21.0/oauth/access_token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/instagram_pro",
        scopes=["instagram_basic", "instagram_content_publish", "instagram_manage_comments", "instagram_manage_insights", "pages_show_list"],
        env_var_names=["META_APP_ID", "META_APP_SECRET"],
        capabilities={
            "publish_video": True,
            "reels": True,
            "publish_image": True,
            "schedule": True,
            "analytics": True,
            "inbox": True,
            "live_publish": True,
        },
        token_refresh_logic="Server-side long-lived Meta token refresh every 50 days via fb_exchange_token.",
        webhook_support={"supported": True, "events": ["comments", "mentions", "messages"]},
        rate_limit_notes="50 API-published posts per IG Professional account in 24h rolling window.",
        publish_methods=["POST /{ig-user-id}/media (REELS)", "POST /{ig-user-id}/media_publish"],
        analytics_methods=["GET /{ig-media-id}/insights", "GET /{ig-user-id}/insights"],
        inbox_methods=["GET /{ig-media-id}/comments", "GET /{ig-user-id}/conversations"],
        requires_app_review=True,
        phase="Phase 2 (Meta OAuth)",
        limitations="Requires IG Business/Creator linked to a Facebook Page + Meta App (Tester role for dev, App Review for public).",
        character_limit=2200,
        supported_aspects=["9:16", "4:5", "1:1"],
    ),
    "threads": ProviderSpec(
        slug="threads",
        provider_group="threads",
        provider_name="Threads (Meta Threads API)",
        auth_method="oauth2",
        authorization_url="https://threads.net/oauth/authorize",
        token_url="https://graph.threads.net/oauth/access_token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/threads",
        scopes=["threads_basic", "threads_content_publish", "threads_manage_replies", "threads_manage_insights"],
        env_var_names=["THREADS_APP_ID", "THREADS_APP_SECRET"],
        capabilities={
            "publish_video": True,
            "publish_image": True,
            "schedule": True,
            "analytics": True,
            "inbox": True,
            "live_publish": True,
        },
        token_refresh_logic="Exchange short-lived token for 60-day long-lived Threads token and refresh via GET /refresh_access_token.",
        webhook_support={"supported": True, "events": ["replies", "mentions"]},
        rate_limit_notes="250 published posts & 1,000 replies per 24h.",
        publish_methods=["POST /{threads-user-id}/threads", "POST /{threads-user-id}/threads_publish"],
        analytics_methods=["GET /{threads-media-id}/insights", "GET /{threads-user-id}/threads_insights"],
        inbox_methods=["GET /{threads-media-id}/replies", "POST /{threads-user-id}/threads (reply_to_id)"],
        requires_app_review=True,
        phase="Phase 2 (Threads OAuth)",
        limitations="Requires Threads Use Case enabled in Meta App + Tester role / App Review.",
        character_limit=500,
        supported_aspects=["9:16", "4:5", "1:1", "16:9"],
    ),
    "youtube": ProviderSpec(
        slug="youtube",
        provider_group="google",
        provider_name="YouTube Channels (Data API v3)",
        auth_method="oauth2_pkce",
        authorization_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/youtube",
        scopes=[
            "https://www.googleapis.com/auth/youtube.upload",
            "https://www.googleapis.com/auth/youtube.readonly",
            "https://www.googleapis.com/auth/youtube.force-ssl",
            "https://www.googleapis.com/auth/yt-analytics.readonly",
        ],
        env_var_names=["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET"],
        capabilities={
            "publish_video": True,
            "shorts": True,
            "publish_image": False,
            "schedule": True,
            "analytics": True,
            "inbox": True,
            "live_publish": True,
        },
        token_refresh_logic="Offline refresh_token rotation via Google OAuth2 token endpoint (access_type=offline, prompt=consent).",
        webhook_support={"supported": True, "events": ["PubSubHubbub / WebSub feed updates"]},
        rate_limit_notes="10,000 quota units/day default; videos.insert costs 1,600 units (~6 uploads/day without quota increase).",
        publish_methods=["POST /upload/youtube/v3/videos (resumable)", "POST /youtube/v3/thumbnails/set"],
        analytics_methods=["GET /v2/reports (YouTube Analytics API)"],
        inbox_methods=["GET /youtube/v3/commentThreads", "POST /youtube/v3/comments"],
        requires_app_review=True,
        uses_pkce=True,
        phase="Phase 2 (Google OAuth)",
        limitations="Free Google Cloud OAuth. Unverified apps restrict uploaded YouTube videos to Private until Google API Audit.",
        character_limit=5000,
        supported_aspects=["9:16", "16:9"],
    ),
    "google_business_profile": ProviderSpec(
        slug="google_business_profile",
        provider_group="google",
        provider_name="Google Business Profile API",
        auth_method="oauth2_pkce",
        authorization_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/google_business_profile",
        scopes=["https://www.googleapis.com/auth/business.manage"],
        env_var_names=["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET"],
        capabilities={"publish_video": False, "publish_image": True, "schedule": False, "analytics": True, "inbox": True, "live_publish": True},
        token_refresh_logic="Google OAuth2 refresh_token rotation.",
        webhook_support={"supported": True, "events": ["NEW_REVIEW", "UPDATED_REVIEW"]},
        rate_limit_notes="Requires Google Business Profile API quota approval per GCP project.",
        publish_methods=["POST /v4/accounts/{accountId}/locations/{locationId}/localPosts"],
        analytics_methods=["GET /v1/locations/{locationId}:fetchMultiDailyMetricsTimeSeries"],
        inbox_methods=["GET /v4/accounts/{accountId}/locations/{locationId}/reviews"],
        requires_app_review=True,
        uses_pkce=True,
        phase="Phase 2/3 (GBP API Approval)",
        limitations="Uses Google OAuth, plus requires explicit Google Business Profile API access approval on your GCP project.",
        character_limit=1500,
        supported_aspects=["4:3", "1:1", "16:9"],
    ),
    "pinterest_business": ProviderSpec(
        slug="pinterest_business",
        provider_group="pinterest",
        provider_name="Pinterest Business (API v5)",
        auth_method="oauth2_pkce",
        authorization_url="https://www.pinterest.com/oauth/",
        token_url="https://api.pinterest.com/v5/oauth/token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/pinterest_business",
        scopes=["boards:read", "boards:write", "pins:read", "pins:write", "user_accounts:read"],
        env_var_names=["PINTEREST_APP_ID", "PINTEREST_APP_SECRET"],
        capabilities={
            "publish_video": True,
            "publish_image": True,
            "schedule": True,
            "analytics": True,
            "inbox": False,
            "live_publish": True,
        },
        token_refresh_logic="Refresh token rotation via POST /v5/oauth/token with refresh_token grant.",
        webhook_support={"supported": False, "events": []},
        rate_limit_notes="Trial access allows sandbox testing; Standard Access required for production Pin publishing.",
        publish_methods=["POST /v5/media (video upload)", "POST /v5/pins"],
        analytics_methods=["GET /v5/user_account/analytics", "GET /v5/pins/{pin_id}/analytics"],
        inbox_methods=[],
        requires_app_review=True,
        uses_pkce=False,
        phase="Phase 2 (Pinterest OAuth)",
        limitations="Requires Pinterest Business account and Standard Access approval. Never repost third-party Pinterest media without license.",
        character_limit=500,
        supported_aspects=["9:16", "2:3", "1:1"],
    ),
    "linkedin": ProviderSpec(
        slug="linkedin",
        provider_group="linkedin",
        provider_name="LinkedIn (Share & Organization API)",
        auth_method="oauth2",
        authorization_url="https://www.linkedin.com/oauth/v2/authorization",
        token_url="https://www.linkedin.com/oauth/v2/accessToken",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/linkedin",
        scopes=["openid", "profile", "w_member_social"],
        env_var_names=["LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET"],
        capabilities={"publish_video": True, "publish_image": True, "schedule": False, "analytics": True, "inbox": True, "live_publish": True},
        token_refresh_logic="60-day access token (plus refresh token for approved Community Management API apps).",
        webhook_support={"supported": True, "events": ["ORGANIZATION_SOCIAL_ACTION_NOTIFICATIONS"]},
        rate_limit_notes="Daily per-member/org post throttles apply.",
        publish_methods=["POST /rest/videos?action=initializeUpload", "POST /rest/posts"],
        analytics_methods=["GET /rest/organizationalEntityShareStatistics"],
        inbox_methods=["GET /rest/socialActions/{urn}/comments"],
        requires_app_review=True,
        phase="Phase 2/3 (LinkedIn OAuth)",
        limitations="Share on LinkedIn is free self-serve for member profiles; Organization Page posting & analytics require Community Management API approval.",
        character_limit=3000,
        supported_aspects=["16:9", "1:1", "4:5", "9:16"],
    ),
    "tiktok": ProviderSpec(
        slug="tiktok",
        provider_group="tiktok",
        provider_name="TikTok (Content Posting API)",
        auth_method="oauth2_pkce",
        authorization_url="https://www.tiktok.com/v2/auth/authorize/",
        token_url="https://open.tiktokapis.com/v2/oauth/token/",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/tiktok",
        scopes=["user.info.basic", "video.upload", "video.publish"],
        env_var_names=["TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET"],
        capabilities={"publish_video": True, "schedule": False, "analytics": True, "inbox": False, "live_publish": False},
        token_refresh_logic="OAuth 2.0 PKCE refresh_token rotation (24h access token, 365d refresh token).",
        webhook_support={"supported": True, "events": ["post.publish.complete"]},
        rate_limit_notes="6 requests/min for init video post; requires TikTok audit for public posting.",
        publish_methods=["POST /v2/post/publish/video/init/"],
        analytics_methods=["POST /v2/video/query/"],
        inbox_methods=[],
        requires_app_review=True,
        uses_pkce=True,
        phase="Phase 3 (Later-Ready)",
        limitations="Later-ready adapter. Unaudited TikTok apps only upload private drafts to creator inbox.",
        character_limit=2200,
        supported_aspects=["9:16"],
    ),
    "x_twitter": ProviderSpec(
        slug="x_twitter",
        provider_group="x_twitter",
        provider_name="X / Twitter (Official API v2)",
        auth_method="oauth2_pkce",
        authorization_url="https://twitter.com/i/oauth2/authorize",
        token_url="https://api.twitter.com/2/oauth2/token",
        default_redirect_uri="http://localhost:3000/api/hub/oauth/callback/x_twitter",
        scopes=["tweet.read", "tweet.write", "users.read", "offline.access"],
        env_var_names=["X_CLIENT_ID", "X_CLIENT_SECRET"],
        capabilities={
            "publish_video": True,
            "publish_image": True,
            "schedule": False,
            "analytics": False,
            "inbox": False,
            "live_publish": False,
        },
        token_refresh_logic="OAuth 2.0 PKCE refresh_token rotation (2h access token lifetime).",
        webhook_support={"supported": False, "events": []},
        rate_limit_notes="Free tier is severely capped / pay-per-use credits required for reliable publishing & analytics.",
        publish_methods=["POST /2/tweets", "chunked media upload"],
        analytics_methods=["GET /2/tweets (non_public_metrics requires paid tier)"],
        inbox_methods=[],
        requires_paid_tier=True,
        uses_pkce=True,
        phase="Phase 3 (Paid API Tier Required)",
        limitations="Requires official paid X API access / credits for reliable writes & analytics. Disabled under ₹0 policy unless explicitly funded outside app.",
        character_limit=280,
        supported_aspects=["16:9", "1:1", "9:16"],
    ),
}

PROVIDER_GROUP_LABELS = {
    "google": "Google (Sign-In, YouTube & Google Business Profile)",
    "meta": "Meta (Facebook Pages & Instagram Professional)",
    "threads": "Threads (Meta Threads App)",
    "pinterest": "Pinterest Business (API v5)",
    "linkedin": "LinkedIn Developer App",
    "tiktok": "TikTok (Later-Ready)",
    "x_twitter": "X / Twitter (Paid Tier Required)",
}

# Ephemeral server-side OAuth PKCE & CSRF state store (never exposed to browser)
_OAUTH_STATES: dict[str, dict[str, Any]] = {}


def resolve_app_credentials(db: Session | None, slug: str) -> dict[str, Any]:
    """Resolve client_id, client_secret, redirect_uri from env vars or server-side encrypted OAuthAppConfig."""
    spec = PROVIDER_REGISTRY.get(slug)
    if not spec:
        raise ValueError(f"Unknown provider '{slug}'")
    if spec.slug == "demo_mock":
        return {"configured": True, "client_id": "", "client_secret": "", "redirect_uri": "", "source": "demo"}

    env_id = os.environ.get(spec.env_var_names[0], "").strip() if len(spec.env_var_names) >= 1 else ""
    env_sec = os.environ.get(spec.env_var_names[1], "").strip() if len(spec.env_var_names) >= 2 else ""

    redir_env_map = {
        "facebook_pages": "META_REDIRECT_URI",
        "instagram_pro": "META_IG_REDIRECT_URI",
        "threads": "THREADS_REDIRECT_URI",
        "youtube": "YOUTUBE_REDIRECT_URI",
        "google_business_profile": "GBP_REDIRECT_URI",
        "pinterest_business": "PINTEREST_REDIRECT_URI",
        "linkedin": "LINKEDIN_REDIRECT_URI",
        "x_twitter": "X_REDIRECT_URI",
        "tiktok": "TIKTOK_REDIRECT_URI",
    }
    redir = os.environ.get(redir_env_map.get(slug, ""), "").strip() or spec.default_redirect_uri

    if env_id and env_sec:
        return {"configured": True, "client_id": env_id, "client_secret": env_sec, "redirect_uri": redir, "source": "env"}

    if db is not None:
        from app.models import OAuthAppConfig

        cfg = db.query(OAuthAppConfig).filter(OAuthAppConfig.provider_group == spec.provider_group).first()
        if cfg and cfg.encrypted_client_id and cfg.encrypted_client_secret:
            return {
                "configured": True,
                "client_id": decrypt_secret(cfg.encrypted_client_id),
                "client_secret": decrypt_secret(cfg.encrypted_client_secret),
                "redirect_uri": redir,
                "source": "encrypted_vault",
            }

    return {"configured": False, "client_id": "", "client_secret": "", "redirect_uri": redir, "source": "unconfigured"}


def save_app_credentials(db: Session, provider_group: str, client_id: str, client_secret: str, actor_email: str) -> None:
    from app.models import OAuthAppConfig

    if provider_group not in PROVIDER_GROUP_LABELS:
        raise ValueError(f"Unknown provider_group '{provider_group}'")
    if not client_id.strip() or not client_secret.strip():
        raise ValueError("Both Client ID / App ID and Client Secret / App Secret are required.")

    row = db.query(OAuthAppConfig).filter(OAuthAppConfig.provider_group == provider_group).first()
    if not row:
        row = OAuthAppConfig(provider_group=provider_group)
        db.add(row)
    row.encrypted_client_id = encrypt_secret(client_id.strip())
    row.encrypted_client_secret = encrypt_secret(client_secret.strip())
    row.updated_by = actor_email
    db.commit()


def build_oauth_authorization_url(db: Session, brand_id: int, slug: str, user_email: str) -> dict[str, Any]:
    spec = PROVIDER_REGISTRY.get(slug)
    if not spec:
        raise ValueError(f"Unknown social provider '{slug}'")
    if spec.requires_paid_tier:
        raise PermissionError(f"{spec.provider_name} requires paid API tier/credits and is blocked under ₹0 No-Payment policy.")

    creds = resolve_app_credentials(db, slug)
    if not creds["configured"]:
        raise ValueError(
            f"Missing Developer App credentials for {spec.provider_name}. Set {', '.join(spec.env_var_names)} in backend/.env or configure via Social Accounts."
        )

    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")

    _OAUTH_STATES[state] = {
        "brand_id": brand_id,
        "slug": slug,
        "verifier": verifier,
        "redirect_uri": creds["redirect_uri"],
        "user_email": user_email,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    params: dict[str, str] = {
        "client_id": creds["client_id"],
        "redirect_uri": creds["redirect_uri"],
        "response_type": "code",
        "scope": " ".join(spec.scopes) if spec.provider_group in ("google", "linkedin", "x_twitter") else ",".join(spec.scopes),
        "state": state,
    }
    if spec.provider_group == "tiktok":
        params["client_key"] = params.pop("client_id")
    if spec.provider_group == "google":
        params["access_type"] = "offline"
        params["prompt"] = "consent select_account"
    if spec.uses_pkce:
        params["code_challenge"] = challenge
        params["code_challenge_method"] = "S256"

    url = f"{spec.authorization_url}?{urllib.parse.urlencode(params)}"
    return {"authorization_url": url, "state": state, "redirect_uri": creds["redirect_uri"]}


async def exchange_oauth_code(db: Session, slug: str, code: str, state: str) -> dict[str, Any]:
    st = _OAUTH_STATES.pop(state, None)
    if not st or st.get("slug") != slug or not code:
        raise ValueError("Invalid or expired OAuth state/code.")

    spec = PROVIDER_REGISTRY[slug]
    creds = resolve_app_credentials(db, slug)
    if not creds["configured"]:
        raise ValueError("App credentials not configured.")

    data: dict[str, str] = {
        "client_id": creds["client_id"],
        "client_secret": creds["client_secret"],
        "code": code,
        "redirect_uri": st["redirect_uri"],
        "grant_type": "authorization_code",
    }
    if spec.uses_pkce:
        data["code_verifier"] = st["verifier"]

    headers = {"Accept": "application/json"}
    auth_tuple = None
    if slug == "pinterest_business":
        auth_tuple = (creds["client_id"], creds["client_secret"])
        data.pop("client_id", None)
        data.pop("client_secret", None)

    async with httpx.AsyncClient(timeout=20.0) as client:
        if spec.provider_group == "meta":
            resp = await client.get(spec.token_url, params=data, headers=headers)
        else:
            resp = await client.post(spec.token_url, data=data, headers=headers, auth=auth_tuple)

        if resp.status_code >= 400:
            raise RuntimeError(f"Token exchange failed ({resp.status_code}): {resp.text[:300]}")
        tok = resp.json()

        access_token = tok.get("access_token", "")
        refresh_token = tok.get("refresh_token", "")
        expires_in = int(tok.get("expires_in", 3600) or 3600)

        if spec.provider_group == "meta" and access_token:
            ll = await client.get(
                "https://graph.facebook.com/v21.0/oauth/access_token",
                params={
                    "grant_type": "fb_exchange_token",
                    "client_id": creds["client_id"],
                    "client_secret": creds["client_secret"],
                    "fb_exchange_token": access_token,
                },
            )
            if ll.status_code == 200:
                ll_data = ll.json()
                access_token = ll_data.get("access_token", access_token)
                expires_in = int(ll_data.get("expires_in", 5184000) or 5184000)
        elif spec.provider_group == "threads" and access_token:
            ll = await client.get(
                "https://graph.threads.net/access_token",
                params={
                    "grant_type": "th_exchange_token",
                    "client_secret": creds["client_secret"],
                    "access_token": access_token,
                },
            )
            if ll.status_code == 200:
                ll_data = ll.json()
                access_token = ll_data.get("access_token", access_token)
                expires_in = int(ll_data.get("expires_in", 5184000) or 5184000)

        targets, diag = await _discover_targets_with_diag(client, slug, access_token)

    return {
        "brand_id": st["brand_id"],
        "user_email": st["user_email"],
        "slug": slug,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(seconds=expires_in),
        "targets": targets,
        "diagnostic": diag,
    }


async def _discover_targets(client: httpx.AsyncClient, slug: str, access_token: str) -> list[dict[str, Any]]:
    targets, _ = await _discover_targets_with_diag(client, slug, access_token)
    return targets


async def _discover_targets_with_diag(client: httpx.AsyncClient, slug: str, access_token: str) -> tuple[list[dict[str, Any]], str]:
    """Discover brand-assignable Pages, Instagram Business accounts, YouTube channels, etc., with diagnostic message."""
    targets: list[dict[str, Any]] = []
    if not access_token:
        return targets, "Missing access token."

    try:
        if slug in ("facebook_pages", "instagram_pro"):
            r = await client.get(
                "https://graph.facebook.com/v21.0/me/accounts",
                params={
                    "fields": "id,name,access_token,instagram_business_account{id,username,name}",
                    "access_token": access_token,
                },
            )
            if r.status_code != 200:
                return targets, f"Meta Graph API HTTP {r.status_code}: {r.text[:220]}"
            for page in r.json().get("data", []):
                if slug == "facebook_pages":
                    targets.append({
                        "external_id": page["id"],
                        "name": page.get("name", f"Page {page['id']}"),
                        "handle": page.get("name", ""),
                        "page_access_token": page.get("access_token", ""),
                    })
                ig = page.get("instagram_business_account")
                if slug == "instagram_pro" and ig:
                    targets.append({
                        "external_id": ig["id"],
                        "name": ig.get("name") or ig.get("username") or f"IG {ig['id']}",
                        "handle": f"@{ig.get('username', '')}" if ig.get("username") else "",
                        "page_id": page["id"],
                        "page_access_token": page.get("access_token", ""),
                    })
            if not targets:
                return targets, "Connected to Meta, but no Facebook Page / linked Instagram Professional account was returned."
            return targets, f"Verified {len(targets)} Meta target(s)."
        elif slug == "threads":
            r = await client.get(
                "https://graph.threads.net/v1.0/me",
                params={"fields": "id,username,name", "access_token": access_token},
            )
            if r.status_code != 200:
                return targets, f"Threads API HTTP {r.status_code}: {r.text[:220]}"
            d = r.json()
            targets.append({
                "external_id": str(d.get("id", "")),
                "name": d.get("name") or d.get("username") or "Threads Account",
                "handle": f"@{d.get('username', '')}" if d.get("username") else "",
            })
            return targets, "Verified Threads account."
        elif slug == "youtube":
            r = await client.get(
                "https://www.googleapis.com/youtube/v3/channels",
                params={"part": "snippet,statistics", "mine": "true"},
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if r.status_code != 200:
                return targets, f"YouTube Data API HTTP {r.status_code}: {r.text[:220]}"
            for ch in r.json().get("items", []):
                sn = ch.get("snippet", {})
                targets.append({
                    "external_id": ch["id"],
                    "name": sn.get("title", "YouTube Channel"),
                    "handle": sn.get("customUrl", ""),
                })
            if not targets:
                return targets, "YouTube OAuth valid, but no YouTube channel found on this Google account."
            return targets, f"Verified {len(targets)} YouTube channel(s)."
        elif slug == "google_business_profile":
            r = await client.get(
                "https://mybusinessaccountmanagement.googleapis.com/v1/accounts",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if r.status_code != 200:
                return targets, f"Google Business Profile API HTTP {r.status_code} (GBP API requires Google approval / enabling on GCP): {r.text[:200]}"
            for acc in r.json().get("accounts", []):
                targets.append({
                    "external_id": acc.get("name", ""),
                    "name": acc.get("accountName", "Google Business Account"),
                    "handle": acc.get("type", ""),
                })
            if not targets:
                return targets, "Google OAuth valid, but no GBP locations/accounts returned."
            return targets, f"Verified {len(targets)} GBP account(s)."
        elif slug == "pinterest_business":
            r = await client.get(
                "https://api.pinterest.com/v5/user_account",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if r.status_code != 200:
                return targets, f"Pinterest API HTTP {r.status_code}: {r.text[:220]}"
            d = r.json()
            targets.append({
                "external_id": d.get("username", "pinterest"),
                "name": d.get("business_name") or d.get("username") or "Pinterest Business",
                "handle": f"@{d.get('username', '')}" if d.get("username") else "",
            })
            return targets, "Verified Pinterest Business account."
        elif slug == "linkedin":
            r = await client.get(
                "https://api.linkedin.com/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if r.status_code != 200:
                return targets, f"LinkedIn API HTTP {r.status_code}: {r.text[:220]}"
            d = r.json()
            targets.append({
                "external_id": d.get("sub", ""),
                "name": d.get("name", "LinkedIn Profile"),
                "handle": d.get("email", ""),
            })
            return targets, "Verified LinkedIn profile."
    except Exception as exc:
        return targets, f"Network/API exception: {type(exc).__name__}: {exc}"
    return targets, "No discovery handler."


class SocialProviderAdapter:
    """Uniform provider-adapter contract required across all Social Hub connectors."""

    def __init__(self, spec: ProviderSpec):
        self.spec = spec

    def is_configured(self, db: Session | None = None) -> bool:
        return resolve_app_credentials(db, self.spec.slug)["configured"]

    def missing_env_vars(self, db: Session | None = None) -> list[str]:
        if resolve_app_credentials(db, self.spec.slug)["configured"]:
            return []
        return list(self.spec.env_var_names)

    def connect(self, brand_id: int, mode: str = "demo", db: Session | None = None, user_email: str = "") -> dict[str, Any]:
        if self.spec.slug == "demo_mock" or mode == "demo":
            return {
                "ok": True,
                "mode": "demo",
                "status": "Demo Connected",
                "message": f"Connected {self.spec.provider_name} in local Demo Mode for brand #{brand_id}. Nothing publishes externally.",
            }
        if self.spec.requires_paid_tier:
            return {
                "ok": False,
                "mode": "live",
                "status": "Not Eligible",
                "message": self.spec.limitations,
            }
        creds = resolve_app_credentials(db, self.spec.slug)
        if not creds["configured"]:
            return {
                "ok": False,
                "mode": "live",
                "status": "Configuration Required",
                "missing_env_vars": self.spec.env_var_names,
                "redirect_uri": creds["redirect_uri"],
                "message": f"Developer App credentials missing for {self.spec.provider_name}. Add {', '.join(self.spec.env_var_names)} first.",
            }
        oauth_info = build_oauth_authorization_url(db, brand_id, self.spec.slug, user_email)
        return {
            "ok": True,
            "mode": "live",
            "status": "OAuth Ready",
            "authorization_url": oauth_info["authorization_url"],
            "redirect_uri": oauth_info["redirect_uri"],
            "scopes": self.spec.scopes,
            "message": "Open authorization_url to complete official OAuth login & permission consent.",
        }

    async def refreshToken(self, db: Session, conn_id: int) -> dict[str, Any]:
        if self.spec.slug == "demo_mock":
            return {"ok": True, "mode": "demo", "message": "Demo Mock Connector does not use live OAuth tokens."}
        from app.models import OAuthConnection

        conn = db.query(OAuthConnection).filter(OAuthConnection.id == conn_id).first()
        if not conn:
            return {"ok": False, "message": "OAuth connection not found."}
        creds = resolve_app_credentials(db, self.spec.slug)
        if not creds["configured"]:
            return {"ok": False, "message": "App credentials missing."}

        async with httpx.AsyncClient(timeout=15.0) as client:
            if self.spec.provider_group == "threads" and conn.encrypted_access_token:
                tok = decrypt_secret(conn.encrypted_access_token)
                r = await client.get(
                    "https://graph.threads.net/refresh_access_token",
                    params={"grant_type": "th_refresh_token", "access_token": tok},
                )
            elif self.spec.provider_group == "meta" and conn.encrypted_access_token:
                tok = decrypt_secret(conn.encrypted_access_token)
                r = await client.get(
                    "https://graph.facebook.com/v21.0/oauth/access_token",
                    params={
                        "grant_type": "fb_exchange_token",
                        "client_id": creds["client_id"],
                        "client_secret": creds["client_secret"],
                        "fb_exchange_token": tok,
                    },
                )
            elif conn.encrypted_refresh_token:
                rtok = decrypt_secret(conn.encrypted_refresh_token)
                auth_tuple = (creds["client_id"], creds["client_secret"]) if self.spec.slug == "pinterest_business" else None
                data = {"grant_type": "refresh_token", "refresh_token": rtok}
                if not auth_tuple:
                    data["client_id"] = creds["client_id"]
                    data["client_secret"] = creds["client_secret"]
                r = await client.post(self.spec.token_url, data=data, auth=auth_tuple)
            else:
                return {"ok": False, "message": "No refresh token available; please Reconnect OAuth."}

        if r.status_code >= 400:
            conn.last_error = f"Refresh failed ({r.status_code})"
            db.commit()
            return {"ok": False, "message": conn.last_error}

        payload = r.json()
        if payload.get("access_token"):
            conn.encrypted_access_token = encrypt_secret(payload["access_token"])
        if payload.get("refresh_token"):
            conn.encrypted_refresh_token = encrypt_secret(payload["refresh_token"])
        expires_in = int(payload.get("expires_in", 3600) or 3600)
        conn.token_expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
        conn.last_refreshed_at = datetime.now(timezone.utc)
        conn.last_error = ""

        # Sync refreshed tokens back onto the scoped SocialAccount record
        from app.models import SocialAccount

        acct = db.query(SocialAccount).filter(SocialAccount.id == conn.social_account_id).first()
        if acct:
            bundle = {}
            if acct.encrypted_tokens:
                try:
                    bundle = json.loads(decrypt_secret(acct.encrypted_tokens))
                except Exception:
                    bundle = {}
            if payload.get("access_token"):
                bundle["access_token"] = payload["access_token"]
            if payload.get("refresh_token"):
                bundle["refresh_token"] = payload["refresh_token"]
            acct.encrypted_tokens = encrypt_secret(json.dumps(bundle))
            acct.last_error = ""
            if acct.status in ("Error", "Offline"):
                acct.status = "Connected"

        db.commit()
        return {"ok": True, "expires_at": conn.token_expires_at.isoformat()}

    def disconnect(self, account_id: int) -> dict[str, Any]:
        return {"ok": True, "account_id": account_id, "status": "Disconnected"}

    async def testConnection(self, account_mode: str = "demo", encrypted_tokens: str = "") -> dict[str, Any]:
        if account_mode == "demo" or self.spec.slug == "demo_mock":
            return {
                "ok": True,
                "mode": "demo",
                "status": "Demo Connected",
                "detail": "Demo Mode local connector verified. Does not publish to any external network.",
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }
        if not encrypted_tokens:
            return {
                "ok": False,
                "mode": "live",
                "status": "Offline",
                "detail": "No OAuth token saved yet. Click Connect Live OAuth first.",
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }
        try:
            tok_data = json.loads(decrypt_secret(encrypted_tokens))
            access_token = tok_data.get("access_token", "")
            async with httpx.AsyncClient(timeout=12.0) as client:
                targets, diag = await _discover_targets_with_diag(client, self.spec.slug, access_token)
            if targets:
                return {
                    "ok": True,
                    "mode": "live",
                    "status": "Connected",
                    "detail": diag,
                    "checked_at": datetime.now(timezone.utc).isoformat(),
                }
            return {
                "ok": False,
                "mode": "live",
                "status": "Error",
                "detail": diag,
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }
        except Exception as exc:
            return {
                "ok": False,
                "mode": "live",
                "status": "Error",
                "detail": f"Live test failed: {type(exc).__name__}",
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }

    def validateMedia(self, media_type: str, aspect_ratio: str = "9:16", caption: str = "") -> dict[str, Any]:
        warnings: list[str] = []
        if len(caption) > self.spec.character_limit:
            warnings.append(f"Caption exceeds {self.spec.provider_name} limit ({len(caption)}/{self.spec.character_limit} chars).")
        if media_type == "image" and not self.spec.capabilities.get("publish_image", True):
            warnings.append(f"{self.spec.provider_name} only accepts video posts; static images are unsupported.")
        if media_type == "video" and not self.spec.capabilities.get("publish_video", True):
            warnings.append(f"{self.spec.provider_name} text/image adapter does not support video uploads yet.")
        if aspect_ratio and self.spec.supported_aspects and aspect_ratio not in self.spec.supported_aspects:
            warnings.append(f"Aspect {aspect_ratio} is non-optimal for {self.spec.provider_name}; recommended: {', '.join(self.spec.supported_aspects)}.")
        return {"valid": len(warnings) == 0, "warnings": warnings, "character_limit": self.spec.character_limit}

    def createDraft(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {"ok": True, "mode": "demo", "draft": payload}

    async def publish(
        self,
        post_id: int,
        mode: str = "demo",
        title: str = "",
        caption: str = "",
        media_path: str = "",
        encrypted_tokens: str = "",
        external_account_id: str = "",
    ) -> dict[str, Any]:
        if mode == "demo" or self.spec.slug == "demo_mock":
            return {
                "ok": True,
                "mode": "demo",
                "status": "demo_scheduled",
                "published": False,
                "notice": "Demo only — not published",
            }
        if self.spec.requires_paid_tier:
            return {"ok": False, "mode": "live", "status": "failed", "published": False, "error": self.spec.limitations}
        if not encrypted_tokens:
            return {
                "ok": False,
                "mode": "live",
                "status": "failed",
                "published": False,
                "error": f"No Live OAuth connection for {self.spec.provider_name}. Connect the account first.",
            }

        tok_data = json.loads(decrypt_secret(encrypted_tokens))
        access_token = tok_data.get("page_access_token") or tok_data.get("access_token", "")

        if self.spec.slug == "youtube":
            if not media_path or not Path(media_path).exists():
                return {"ok": False, "mode": "live", "status": "failed", "published": False, "error": "YouTube requires a rendered MP4 file."}
            meta = {
                "snippet": {"title": (title or "Social Hub Video")[:100], "description": caption[:5000]},
                "status": {"privacyStatus": "private"},
            }
            async with httpx.AsyncClient(timeout=120.0) as client:
                init = await client.post(
                    "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json; charset=UTF-8",
                    },
                    json=meta,
                )
                if init.status_code >= 400:
                    return {"ok": False, "mode": "live", "status": "failed", "published": False, "error": f"YouTube init failed ({init.status_code}): {init.text[:250]}"}
                upload_url = init.headers.get("Location", "")
                up = await client.put(
                    upload_url,
                    headers={"Content-Type": "video/mp4"},
                    content=Path(media_path).read_bytes(),
                )
                if up.status_code >= 400:
                    return {"ok": False, "mode": "live", "status": "failed", "published": False, "error": f"YouTube upload failed ({up.status_code}): {up.text[:250]}"}
                vid = up.json().get("id", "")
                return {
                    "ok": True,
                    "mode": "live",
                    "status": "published",
                    "published": True,
                    "external_post_id": vid,
                    "notice": f"Uploaded to YouTube (id={vid}, privacy=private until OAuth audit).",
                }

        if self.spec.slug == "facebook_pages" and external_account_id:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"https://graph.facebook.com/v21.0/{external_account_id}/feed",
                    data={"message": caption, "access_token": access_token},
                )
                if resp.status_code >= 400:
                    return {"ok": False, "mode": "live", "status": "failed", "published": False, "error": f"Facebook publish failed ({resp.status_code}): {resp.text[:250]}"}
                pid = resp.json().get("id", "")
                return {"ok": True, "mode": "live", "status": "published", "published": True, "external_post_id": pid, "notice": f"Published to Facebook Page ({pid})."}

        return {
            "ok": False,
            "mode": "live",
            "status": "failed",
            "published": False,
            "error": f"Live media upload for {self.spec.provider_name} requires a publicly reachable HTTPS media URL or App Review-approved endpoint.",
        }

    def schedule(self, post_id: int, scheduled_for: str | None, mode: str = "demo") -> dict[str, Any]:
        if mode == "demo" or self.spec.slug == "demo_mock":
            return {
                "ok": True,
                "mode": "demo",
                "status": "demo_scheduled",
                "published": False,
                "notice": "Demo only — not published",
            }
        return {"ok": False, "mode": "live", "status": "failed", "published": False, "error": "Use live publish endpoint for immediate verified posting."}

    def getPublishStatus(self, job_status: str) -> dict[str, Any]:
        return {"status": job_status, "live_confirmed": job_status == "published"}

    def fetchAnalytics(self) -> dict[str, Any]:
        return {
            "quality": "Unavailable",
            "reason": f"Official {self.spec.provider_name} analytics require a verified Live OAuth connection.",
        }

    def fetchInbox(self) -> dict[str, Any]:
        return {
            "supported": bool(self.spec.capabilities.get("inbox")),
            "reason": f"Live inbox sync requires verified {self.spec.provider_name} OAuth permissions.",
        }

    def handleWebhook(self, payload: dict[str, Any], signature_header: str = "", app_secret: str = "") -> dict[str, Any]:
        if not self.spec.webhook_support.get("supported"):
            return {"supported": False, "accepted": False}
        if signature_header and app_secret:
            expected = "sha256=" + hmac.new(app_secret.encode("utf-8"), json.dumps(payload, separators=(",", ":")).encode("utf-8"), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, signature_header):
                return {"supported": True, "accepted": False, "reason": "Invalid HMAC signature"}
        return {"supported": True, "accepted": True, "events_received": len(payload.get("entry", []))}


async def ensure_fresh_account_token(db: Session, acct: Any) -> None:
    """Automatically refresh expired/near-expiry OAuth tokens before live API calls."""
    if acct.mode != "live" or acct.provider_slug == "demo_mock":
        return
    from app.models import OAuthConnection

    conn = (
        db.query(OAuthConnection)
        .filter(
            OAuthConnection.social_account_id == acct.id,
            OAuthConnection.brand_id == acct.brand_id,
            OAuthConnection.status == "connected",
        )
        .order_by(OAuthConnection.id.desc())
        .first()
    )
    if not conn or not conn.token_expires_at:
        return
    exp = conn.token_expires_at if conn.token_expires_at.tzinfo else conn.token_expires_at.replace(tzinfo=timezone.utc)
    if exp <= datetime.now(timezone.utc) + timedelta(minutes=5):
        adapter = get_adapter(acct.provider_slug)
        await adapter.refreshToken(db, conn.id)
        db.refresh(acct)


def get_adapter(slug: str) -> SocialProviderAdapter:
    spec = PROVIDER_REGISTRY.get(slug)
    if not spec:
        raise ValueError(f"Unknown social provider '{slug}'")
    return SocialProviderAdapter(spec)


def serialize_provider_registry(db: Session | None = None) -> list[dict[str, Any]]:
    items = []
    for slug, spec in PROVIDER_REGISTRY.items():
        creds = resolve_app_credentials(db, slug)
        items.append({
            "slug": spec.slug,
            "provider_group": spec.provider_group,
            "provider_name": spec.provider_name,
            "auth_method": spec.auth_method,
            "authorization_url": spec.authorization_url,
            "token_url": spec.token_url,
            "default_redirect_uri": creds["redirect_uri"],
            "scopes": spec.scopes,
            "env_var_names": spec.env_var_names,
            "configured": creds["configured"],
            "config_source": creds["source"],
            "missing_env_vars": [] if creds["configured"] else list(spec.env_var_names),
            "capabilities": spec.capabilities,
            "token_refresh_logic": spec.token_refresh_logic,
            "webhook_support": spec.webhook_support,
            "rate_limit_notes": spec.rate_limit_notes,
            "publish_methods": spec.publish_methods,
            "analytics_methods": spec.analytics_methods,
            "inbox_methods": spec.inbox_methods,
            "requires_app_review": spec.requires_app_review,
            "requires_paid_tier": spec.requires_paid_tier,
            "phase": spec.phase,
            "last_error": spec.last_error,
            "limitations": spec.limitations,
            "character_limit": spec.character_limit,
            "supported_aspects": spec.supported_aspects,
        })
    return items
