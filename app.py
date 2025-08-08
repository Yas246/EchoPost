from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
import db
from services import gemini_api, twitter_api, linkedin_api

SETTINGS = get_settings()

app = FastAPI(title=SETTINGS.project_name)

# CORS for local Astro dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",  # dev convenience; tighten in prod
        "http://localhost:4321",
        "http://127.0.0.1:4321",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
SETTINGS.static_dir.mkdir(parents=True, exist_ok=True)
SETTINGS.uploads_dir.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(SETTINGS.static_dir)), name="static")

templates = Jinja2Templates(directory=str(SETTINGS.templates_dir))


@app.on_event("startup")
def _on_startup() -> None:
    db.init_db()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/generate")
async def generate(payload: dict) -> JSONResponse:
    idea = (payload or {}).get("idea", "")
    url = ((payload or {}).get("url") or "").strip() or None
    texts = gemini_api.generate_posts(idea, url)
    return JSONResponse(texts)


def _safe_twitter_text(text: str) -> str:
    t = (text or "").strip()
    if len(t) <= 280:
        return t
    return t[:279].rstrip() + "…"


def _cleanup_files(paths: list[Path]) -> None:
    for p in paths:
        try:
            p.unlink(missing_ok=True)  # remove temp upload
        except Exception:
            continue


@app.post("/publish")
async def publish(
    request: Request,
    content: str = Form(""),
    twitter_content: Optional[str] = Form(None),
    linkedin_content: Optional[str] = Form(None),
    platforms: List[str] = Form(...),
    files: Optional[List[UploadFile]] = File(None),
) -> JSONResponse:
    saved_paths: List[Path] = []
    if files:
        for f in files:
            suffix = Path(f.filename or "").suffix
            target = SETTINGS.uploads_dir / f"media_{id(f)}{suffix}"
            with target.open("wb") as out:
                out.write(await f.read())
            saved_paths.append(target)

    results = []
    platforms_set = {p.lower() for p in platforms}

    if "twitter" in platforms_set:
        tw_text = twitter_content if twitter_content is not None else content
        tw_text = _safe_twitter_text(tw_text or "")
        res = twitter_api.post_tweet(tw_text, saved_paths)
        db.log_post("twitter", tw_text, res.get("status", "unknown"), res.get("url"))
        results.append(res)

    if "linkedin" in platforms_set:
        li_text = linkedin_content if linkedin_content is not None else content
        res = linkedin_api.post_linkedin(li_text or "", saved_paths)
        db.log_post("linkedin", li_text or "", res.get("status", "unknown"), res.get("urn") or res.get("url"))
        results.append(res)

    # Cleanup temp files if at least one platform posted successfully
    try:
        if any((r.get("status") == "posted") for r in results):
            _cleanup_files(saved_paths)
    except Exception:
        pass

    return JSONResponse({"results": results}) 