from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional, List, Tuple

import mimetypes
import requests
from requests_oauthlib import OAuth1

from config import get_settings

SETTINGS = get_settings()


def _build_tweet_url(tweet_id: str) -> str:
    return f"https://twitter.com/i/web/status/{tweet_id}"


def _oauth1() -> OAuth1:
    return OAuth1(
        SETTINGS.twitter_api_key,
        SETTINGS.twitter_api_secret,
        SETTINGS.twitter_access_token,
        SETTINGS.twitter_access_token_secret,
    )


def _classify_media(paths: List[Path]) -> Tuple[List[Path], Optional[Path]]:
    images: List[Path] = []
    video: Optional[Path] = None
    for p in paths:
        mime, _ = mimetypes.guess_type(str(p))
        if (mime or "").startswith("image/"):
            images.append(p)
        elif mime == "video/mp4":
            if video is None:
                video = p
        # ignore other types silently
    return images, video


def _upload_media_v1(paths: List[Path]) -> List[str]:
    if not paths:
        return []
    try:
        import tweepy  # type: ignore
    except Exception:
        return []

    images, video = _classify_media(paths)

    auth = tweepy.OAuth1UserHandler(
        SETTINGS.twitter_api_key,
        SETTINGS.twitter_api_secret,
        SETTINGS.twitter_access_token,
        SETTINGS.twitter_access_token_secret,
    )
    api = tweepy.API(auth, wait_on_rate_limit=True)

    media_ids: List[str] = []

    if video is not None:
        # Twitter: 1 vidéo max, pas d'images en même temps
        try:
            media = api.media_upload(
                filename=str(video),
                chunked=True,
                media_category="tweet_video",
            )
            media_ids.append(media.media_id_string)
        except Exception:
            pass
        return media_ids

    # Sinon, images (max 4)
    for path in images[:4]:
        try:
            media = api.media_upload(filename=str(path), media_category="tweet_image")
            media_ids.append(media.media_id_string)
        except Exception:
            continue
    return media_ids


def post_tweet(content: str, media_paths: Optional[Iterable[Path]] = None) -> dict:
    if not all(
        [
            SETTINGS.twitter_api_key,
            SETTINGS.twitter_api_secret,
            SETTINGS.twitter_access_token,
            SETTINGS.twitter_access_token_secret,
        ]
    ):
        return {"platform": "twitter", "status": "error", "error": "Missing Twitter credentials"}

    media_ids = _upload_media_v1(list(media_paths or []))

    payload = {"text": content}
    if media_ids:
        payload["media"] = {"media_ids": media_ids}

    try:
        r = requests.post(
            "https://api.twitter.com/2/tweets",
            auth=_oauth1(),
            json=payload,
            timeout=20,
        )
        if r.status_code in (200, 201):
            data = r.json().get("data", {})
            tweet_id = str(data.get("id")) if data else None
            return {
                "platform": "twitter",
                "status": "posted",
                "id": tweet_id,
                "url": _build_tweet_url(tweet_id) if tweet_id else None,
            }
        else:
            return {
                "platform": "twitter",
                "status": "error",
                "code": r.status_code,
                "error": r.text,
            }
    except Exception as exc:
        return {"platform": "twitter", "status": "error", "error": str(exc)} 