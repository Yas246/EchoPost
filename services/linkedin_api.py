from __future__ import annotations

from typing import Iterable, Optional, List, Tuple
from pathlib import Path
import mimetypes

import httpx

from config import get_settings

SETTINGS = get_settings()


LINKEDIN_API_BASE = "https://api.linkedin.com/v2"


def _auth_headers() -> dict:
    return {
        "Authorization": f"Bearer {SETTINGS.linkedin_access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }


def _get_person_urn() -> Optional[str]:
    try:
        with httpx.Client(timeout=15) as client:
            # Preferred: r_liteprofile
            r = client.get(f"{LINKEDIN_API_BASE}/me", headers=_auth_headers())
            if r.status_code == 200:
                data = r.json()
                person_id = data.get("id")
                if person_id:
                    return f"urn:li:person:{person_id}"
            # Fallback: OpenID Connect userinfo (requires 'openid' scope)
            if r.status_code in (401, 403):
                u = client.get(f"{LINKEDIN_API_BASE}/userinfo", headers=_auth_headers())
                if u.status_code == 200:
                    sub = (u.json() or {}).get("sub")
                    if sub:
                        return f"urn:li:person:{sub}"
    except Exception:
        pass
    return None


def _classify_media(paths: Iterable[Path]) -> Tuple[List[Path], List[Path]]:
    images: List[Path] = []
    videos: List[Path] = []
    for p in paths or []:
        mime, _ = mimetypes.guess_type(str(p))
        if not mime:
            continue
        if mime.startswith("image/"):
            images.append(p)
        elif mime == "video/mp4":
            videos.append(p)
    return images, videos


def _register_upload(owner_urn: str, recipe: str) -> Optional[dict]:
    payload = {
        "registerUploadRequest": {
            "recipes": [f"urn:li:digitalmediaRecipe:{recipe}"],
            "owner": owner_urn,
            "serviceRelationships": [
                {"relationshipType": "OWNER", "identifier": "urn:li:userGeneratedContent"}
            ],
        }
    }
    try:
        with httpx.Client(timeout=30) as client:
            r = client.post(f"{LINKEDIN_API_BASE}/assets?action=registerUpload", headers=_auth_headers(), json=payload)
            if r.status_code in (200, 201):
                return (r.json() or {}).get("value")
    except Exception:
        return None
    return None


def _upload_binary(upload_url: str, path: Path) -> bool:
    try:
        with path.open("rb") as f:
            data = f.read()
        headers = {"Authorization": f"Bearer {SETTINGS.linkedin_access_token}", "Content-Type": "application/octet-stream"}
        # LinkedIn accepts POST to mediaUpload endpoint
        r = httpx.post(upload_url, headers=headers, content=data, timeout=120)
        return r.status_code in (200, 201, 202)
    except Exception:
        return False


def _post_ugc(author_urn: str, content: str, category: str, media_assets: Optional[List[dict]] = None) -> dict:
    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": content},
                "shareMediaCategory": category,
            }
        },
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
    }
    if media_assets:
        payload["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = media_assets
    try:
        with httpx.Client(timeout=30) as client:
            r = client.post(f"{LINKEDIN_API_BASE}/ugcPosts", headers=_auth_headers(), json=payload)
            if r.status_code in (201, 202):
                urn = r.headers.get("x-restli-id") or r.json().get("id")
                return {"platform": "linkedin", "status": "posted", "urn": urn}
            else:
                return {"platform": "linkedin", "status": "error", "error": f"{r.status_code}: {r.text}"}
    except Exception as exc:
        return {"platform": "linkedin", "status": "error", "error": str(exc)}


def post_linkedin(content: str, media_paths: Optional[Iterable[Path]] = None) -> dict:
    if not SETTINGS.linkedin_access_token:
        return {"platform": "linkedin", "status": "error", "error": "LinkedIn access token missing"}

    author_urn = SETTINGS.linkedin_organization_urn or _get_person_urn()
    if not author_urn:
        return {"platform": "linkedin", "status": "error", "error": "Unable to resolve author URN (provide LINKEDIN_ORG_URN or a token with r_liteprofile/openid)"}

    images, videos = _classify_media(list(media_paths or []))

    # If no media: simple text share
    if not images and not videos:
        return _post_ugc(author_urn, content, "NONE")

    # If a video is present, create a VIDEO share (1 video max)
    if videos:
        first_video = videos[0]
        reg = _register_upload(author_urn, "feedshare-video")
        if not reg:
            return {"platform": "linkedin", "status": "error", "error": "Unable to register video upload"}
        upload_url = reg.get("uploadMechanism", {}).get("com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest", {}).get("uploadUrl")
        asset = reg.get("asset")
        if not upload_url or not asset:
            return {"platform": "linkedin", "status": "error", "error": "Invalid video upload registration"}
        ok = _upload_binary(upload_url, first_video)
        if not ok:
            return {"platform": "linkedin", "status": "error", "error": "Video upload failed"}
        media_assets = [
            {
                "status": "READY",
                "media": asset,
                # optional title/description could be added here
            }
        ]
        return _post_ugc(author_urn, content, "VIDEO", media_assets)

    # Otherwise, images (max 9)
    asset_urns: List[str] = []
    for p in images[:9]:
        reg = _register_upload(author_urn, "feedshare-image")
        if not reg:
            continue
        upload_url = reg.get("uploadMechanism", {}).get("com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest", {}).get("uploadUrl")
        asset = reg.get("asset")
        if not upload_url or not asset:
            continue
        if _upload_binary(upload_url, p):
            asset_urns.append(asset)
    if not asset_urns:
        # fallback to text if image uploads failed
        return _post_ugc(author_urn, content, "NONE")

    media_assets = [{"status": "READY", "media": urn} for urn in asset_urns]
    return _post_ugc(author_urn, content, "IMAGE", media_assets) 