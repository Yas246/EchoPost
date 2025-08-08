from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env if present
load_dotenv()


@dataclass(frozen=True)
class Settings:
    project_name: str = os.getenv("PROJECT_NAME", "EchoPost")

    # Gemini
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY")

    # Twitter/X
    twitter_api_key: str | None = os.getenv("TWITTER_API_KEY")
    twitter_api_secret: str | None = os.getenv("TWITTER_API_SECRET")
    twitter_access_token: str | None = os.getenv("TWITTER_ACCESS_TOKEN")
    twitter_access_token_secret: str | None = os.getenv("TWITTER_ACCESS_TOKEN_SECRET")
    twitter_bearer_token: str | None = os.getenv("TWITTER_BEARER_TOKEN")

    # LinkedIn
    linkedin_client_id: str | None = os.getenv("LINKEDIN_CLIENT_ID")
    linkedin_client_secret: str | None = os.getenv("LINKEDIN_CLIENT_SECRET")
    linkedin_access_token: str | None = os.getenv("LINKEDIN_ACCESS_TOKEN")
    linkedin_organization_urn: str | None = os.getenv("LINKEDIN_ORG_URN")

    # Behavior
    dry_run: bool = os.getenv("DRY_RUN", "true").lower() in {"1", "true", "yes"}

    # Paths
    base_dir: Path = Path(__file__).resolve().parent
    static_dir: Path = base_dir / "static"
    templates_dir: Path = base_dir / "templates"
    uploads_dir: Path = static_dir / "uploads"
    database_path: Path = base_dir / "posts.db"


def get_settings() -> Settings:
    return Settings() 