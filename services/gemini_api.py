from __future__ import annotations

from typing import Optional, Dict, Any, List

import re
from config import get_settings

SETTINGS = get_settings()

try:
    import google.generativeai as genai  # type: ignore
except Exception:
    genai = None  # type: ignore


def _truncate(text: str, max_chars: int) -> str:
    t = (text or "").strip()
    if len(t) <= max_chars:
        return t
    return t[: max(0, max_chars - 1)].rstrip() + "…"


def _normalize_hashtags(items: Any) -> str:
    if not items:
        return ""
    if isinstance(items, str):
        items = [items]
    if isinstance(items, dict):
        items = list(items.values())
    if not isinstance(items, list):
        return ""
    tags: List[str] = []
    for raw in items:
        s = str(raw).strip()
        if not s:
            continue
        tag = s if s.startswith("#") else f"#{s}"
        tags.append(tag.replace(" ", ""))
    return " ".join(tags)


def _flatten_value(value: Any) -> str:
    # Accept string, dict {text, hashtags}, or list of strings
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        base = str(value.get("text", "")).strip()
        tags = _normalize_hashtags(value.get("hashtags"))
        return (base + (" " + tags if tags else "")).strip()
    if isinstance(value, list):
        # Join lines/segments
        try:
            parts = [str(x).strip() for x in value if str(x).strip()]
            return "\n".join(parts)
        except Exception:
            return str(value)
    return str(value).strip()


def _strip_urls(text: str) -> str:
    return re.sub(r"https?://\S+", "", text or "").strip()


def _fallback_generate(idea: str, url: Optional[str] = None) -> Dict[str, str]:
    idea_clean = idea.strip() or "Partage d'une astuce utile."
    base_tw = (
        f"Astuce: {idea_clean} — 3 points clés. Dites-moi ce que vous en pensez! #buildinpublic #startup"
    )
    if url:
        # Reserve space for URL + space
        budget = max(0, 280 - len(url) - 1)
        tw = _truncate(base_tw, budget)
        tw = f"{tw} {url}".strip()
    else:
        tw = _truncate(base_tw, 280)

    li = (
        f"Idée: {idea_clean}\n\n"
        f"- Contexte rapide\n- 2 à 3 points de valeur\n- CTA clair\n\n"
        f"#productivité #tech #buildinpublic"
    )
    if url and url not in li:
        li = f"{li}\n\n{url}"
    return {"twitter": tw, "linkedin": li}


def generate_posts(idea: str, url: Optional[str] = None) -> Dict[str, str]:
    if not SETTINGS.gemini_api_key or genai is None:
        return _fallback_generate(idea, url)

    genai.configure(api_key=SETTINGS.gemini_api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = (
        "Tu es un expert en rédaction social media. Génère DEUX versions distinctes en français, FORMAT JSON strict.\n"
        "Contraintes:\n"
        "- twitter: concis, max 280 caractères. Si une URL est fournie, termine le tweet par l'URL et assure-toi que le texte (sans l'URL) respecte la limite restante. 2-4 hashtags.\n"
        "- linkedin: 150-600 mots, ton pro accessible, accroche, 2-4 points structurés, CTA, 3-6 hashtags. Inclure l'URL naturellement (plutôt en fin) si fournie.\n"
        "Réponds UNIQUEMENT en JSON avec les clés: twitter, linkedin.\n"
        "Chaque valeur doit être SOIT une chaîne directement prête à publier, SOIT un objet {text: string, hashtags: string[]}.\n\n"
        f"Contexte/Idée: {idea}\n"
        f"URL: {url or 'aucune'}"
    )
    try:
        response = model.generate_content(prompt)
        text: Optional[str] = getattr(response, "text", None)
        if not text:
            return _fallback_generate(idea, url)
        import json

        json_str = text.strip()
        if json_str.startswith("```"):
            json_str = re.sub(r"^```(?:json)?|```$", "", json_str, flags=re.IGNORECASE | re.MULTILINE).strip()
        data = json.loads(json_str)

        tw_val = data.get("twitter", "")
        li_val = data.get("linkedin", "")

        # Twitter: if URL provided, strip any URLs and re-append ours, honoring 280 limit
        if url:
            base = _strip_urls(_flatten_value(tw_val))
            budget = max(0, 280 - len(url) - 1)
            tw = _truncate(base, budget)
            tw = (tw + " " + url).strip()
        else:
            tw = _truncate(_flatten_value(tw_val), 280)

        li = _flatten_value(li_val)
        if not li:
            li = _fallback_generate(idea, url)["linkedin"]
        elif url and url not in li:
            li = f"{li}\n\n{url}"
        return {"twitter": tw, "linkedin": li}
    except Exception:
        return _fallback_generate(idea, url) 