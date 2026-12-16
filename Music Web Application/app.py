"""
Pulse Vibe — Music Discovery & Listening Platform
------------------------------------------------
Application Name : Pulse Vibe
Developer        : Bheesham057
Creator          : B
Brand Text       : Dev by Bheesham057
Role             : Developer / Creator of Pulse Vibe
Copyright        : © 2026 Bheesham057
Version          : 2.1.0
Description      : Single-file FastAPI music discovery and preview listening
                   application powered by legitimate iTunes Search API metadata
                   and licensed audio previews.

Install & Run:
    python3 -m pip install fastapi uvicorn httpx
    uvicorn app:app --reload
"""

import asyncio
import io
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, StreamingResponse

APP_NAME = "Pulse Vibe"
APP_VERSION = "2.1.0"
DEVELOPER_NAME = "Bheesham057"
CREATOR_IDENTITY = "B"
BRAND_TEXT = "Dev by Bheesham057"
DEVELOPER_ROLE = "Developer / Creator of Pulse Vibe"
COPYRIGHT_TEXT = "© 2026 Bheesham057"

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "Pulse Vibe music discovery and preview listening platform — "
        f"{BRAND_TEXT} ({COPYRIGHT_TEXT})."
    ),
)

ITUNES_API = "https://itunes.apple.com/search"
ALLOWED_PREVIEW_HOSTS = {"audio-ssl.itunes.apple.com"}


def _normalize_track(item: dict) -> dict | None:
    preview_url = (item.get("previewUrl") or "").strip()
    track_id = item.get("trackId")
    if not preview_url or not track_id:
        return None

    artwork_raw = item.get("artworkUrl100") or item.get("artworkUrl60") or ""
    artwork = artwork_raw.replace("100x100bb", "600x600bb").replace("60x60bb", "600x600bb")

    full_duration_ms = item.get("trackTimeMillis") or 0
    # iTunes previews are typically up to 30 seconds; actual duration is also
    # synced from the loaded HTML5 audio element metadata on the client.
    preview_duration_sec = 30

    track_view_url = (item.get("trackViewUrl") or item.get("collectionViewUrl") or "").strip()
    if track_view_url and not track_view_url.startswith("https://"):
        track_view_url = ""

    return {
        "id": track_id,
        "title": item.get("trackName") or "Unknown Track",
        "artist": item.get("artistName") or "Unknown Artist",
        "album": item.get("collectionName") or "Single",
        "artwork": artwork,
        "url": preview_url,
        "is_preview": True,
        "preview_duration_sec": preview_duration_sec,
        "full_duration_ms": full_duration_ms,
        "duration": full_duration_ms,
        "genre": item.get("primaryGenreName") or "Music",
        "release_year": (item.get("releaseDate") or "")[:4],
        "track_view_url": track_view_url,
    }


async def get_music(term: str, limit: int = 12, country: str = "IN") -> list[dict]:
    cleaned_term = (term or "").strip()
    if not cleaned_term:
        return []

    safe_limit = max(1, min(int(limit), 50))
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                ITUNES_API,
                params={
                    "term": cleaned_term,
                    "media": "music",
                    "entity": "song",
                    "limit": safe_limit,
                    "country": country,
                },
            )
            response.raise_for_status()

        payload = response.json()
        results = payload.get("results", []) if isinstance(payload, dict) else []
        tracks: list[dict] = []
        for item in results:
            if isinstance(item, dict):
                normalized = _normalize_track(item)
                if normalized:
                    tracks.append(normalized)
        return tracks
    except (httpx.HTTPError, ValueError, TypeError):
        return []


@app.get("/", response_class=HTMLResponse)
async def home() -> HTMLResponse:
    return HTMLResponse(content=HTML)


@app.get("/api/home")
async def dashboard() -> dict[str, list[dict]]:
    queries = {
        "featured": "Arijit Singh hits",
        "trending": "Trending music hits 2026",
        "artists": "Atif Aslam Shreya Ghoshal",
        "romantic": "Hindi romantic songs",
        "lofi": "Hindi lo fi chill",
        "punjabi": "Punjabi hits",
        "bollywood": "Bollywood top songs",
        "relaxing": "Relaxing ambient calm music",
        "workout": "Workout high energy beats",
        "discover": "Acoustic melodies",
    }

    names = list(queries.keys())
    results = await asyncio.gather(*(get_music(queries[name], 10) for name in names))
    data = dict(zip(names, results))

    # Deduplicate across sections while keeping every section well-populated.
    seen_ids: set = set()
    for name in names:
        unique: list[dict] = []
        for track in data[name]:
            tid = track.get("id")
            if tid not in seen_ids:
                seen_ids.add(tid)
                unique.append(track)
        # If deduplication leaves fewer than 4 items, backfill from raw section results.
        if len(unique) < 4:
            existing_ids = {t.get("id") for t in unique}
            for track in data[name]:
                if track.get("id") not in existing_ids:
                    unique.append(track)
                    existing_ids.add(track.get("id"))
                if len(unique) >= 6:
                    break
        data[name] = unique

    return data


@app.get("/api/search")
async def search_music(
    q: str = Query(..., min_length=1, max_length=120),
    limit: int = Query(30, ge=1, le=50),
) -> dict[str, list[dict]]:
    tracks = await get_music(q, limit=limit)
    return {"tracks": tracks}


@app.get("/api/download")
async def download_preview(url: str = Query(..., min_length=10, max_length=1000)) -> StreamingResponse:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_PREVIEW_HOSTS:
        raise HTTPException(status_code=400, detail="Invalid preview URL")

    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()

        final_host = urlparse(str(response.url)).hostname
        if final_host not in ALLOWED_PREVIEW_HOSTS:
            raise HTTPException(status_code=400, detail="Untrusted audio source")

        content_type = (response.headers.get("content-type") or "").split(";")[0].strip().lower()
        if not content_type.startswith("audio/"):
            raise HTTPException(status_code=400, detail="Invalid audio response")

        ext = ".mp3" if "mpeg" in content_type else ".m4a"
        return StreamingResponse(
            io.BytesIO(response.content),
            media_type=content_type,
            headers={
                "Content-Disposition": f'attachment; filename="pulse-vibe-preview{ext}"',
                "Cache-Control": "no-store",
            },
        )
    except HTTPException:
        raise
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Preview download unavailable")


HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="midnight" data-animations="on">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="application-name" content="Pulse Vibe">
<meta name="author" content="Bheesham057">
<meta name="creator" content="B">
<meta name="copyright" content="© 2026 Bheesham057">
<meta name="version" content="2.1.0">
<meta name="description" content="Pulse Vibe — Music discovery and listening platform. Dev by Bheesham057. Developer / Creator of Pulse Vibe.">
<title>Pulse Vibe — Discover Music | Dev by Bheesham057</title>

<style>
:root {
    --bg: #07090f;
    --sidebar: #0c101b;
    --panel: #131826;
    --panel2: #1a2134;
    --panel3: #222b42;
    --text: #f8fafc;
    --muted: #94a3b8;
    --muted2: #64748b;
    --accent: #fb7185;
    --accent-2: #f43f5e;
    --purple: #a78bfa;
    --teal: #38bdf8;
    --border: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.15);
    --player-height: 104px;
    --radius-sm: 10px;
    --radius-md: 15px;
    --radius-lg: 22px;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
}

html[data-theme="obsidian"] {
    --bg: #050507;
    --sidebar: #09090d;
    --panel: #111117;
    --panel2: #181822;
    --panel3: #21212e;
    --accent: #c084fc;
    --accent-2: #a855f7;
    --purple: #fb7185;
}

html[data-theme="aurora"] {
    --bg: #060b10;
    --sidebar: #091119;
    --panel: #101b27;
    --panel2: #162536;
    --panel3: #1e3147;
    --accent: #2dd4bf;
    --accent-2: #14b8a6;
    --purple: #38bdf8;
}

*, *::before, *::after {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

html, body {
    background: var(--bg);
    color: var(--text);
    font-family: "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    min-height: 100vh;
    overflow-x: hidden;
    -webkit-font-smoothing: antialiased;
}

button, input, select {
    font: inherit;
    color: inherit;
}

button {
    cursor: pointer;
    background: transparent;
    border: 0;
}

button:focus-visible, input:focus-visible, select:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}

.layout {
    display: flex;
    min-height: 100vh;
}

/* SIDEBAR */
.sidebar {
    width: 252px;
    flex-shrink: 0;
    background: linear-gradient(180deg, var(--sidebar) 0%, rgba(10, 14, 24, 0.98) 100%);
    border-right: 1px solid var(--border);
    padding: 24px 16px calc(var(--player-height) + 24px);
    position: fixed;
    inset: 0 auto 0 0;
    z-index: 15;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    transition: transform 0.28s var(--ease), width 0.28s var(--ease);
}

.brand-wrap {
    padding: 0 10px 22px;
    border-bottom: 1px solid var(--border);
}

.logo {
    font-size: 26px;
    font-weight: 900;
    letter-spacing: -1.2px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.logo-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--purple));
    box-shadow: 0 0 14px var(--accent);
}

.logo span {
    background: linear-gradient(135deg, var(--accent), var(--purple));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.brand-sub {
    font-size: 11px;
    color: var(--muted);
    margin-top: 4px;
    letter-spacing: 0.2px;
}

.nav-label {
    color: var(--muted2);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.4px;
    padding: 0 12px;
    margin: 20px 0 8px;
}

.nav-item {
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;
    padding: 11px 13px;
    margin: 2px 0;
    border-radius: var(--radius-sm);
    color: var(--muted);
    text-align: left;
    font-size: 13.5px;
    font-weight: 500;
    position: relative;
    transition: background 0.2s var(--ease), color 0.2s var(--ease), transform 0.18s var(--ease);
}

.nav-item:hover {
    background: rgba(255, 255, 255, 0.045);
    color: var(--text);
    transform: translateX(2px);
}

.nav-item.active {
    background: linear-gradient(90deg, rgba(251, 113, 133, 0.16), rgba(167, 139, 250, 0.08));
    color: #fff;
    font-weight: 600;
}

.nav-item.active::before {
    content: "";
    position: absolute;
    left: 0;
    top: 8px;
    bottom: 8px;
    width: 3px;
    border-radius: 999px;
    background: linear-gradient(180deg, var(--accent), var(--purple));
}

.nav-icon {
    width: 20px;
    text-align: center;
    font-size: 16px;
}

.nav-badge {
    margin-left: auto;
    font-size: 11px;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    color: var(--muted);
}

.dev-card {
    margin-top: auto;
    padding: 14px;
    border-radius: var(--radius-md);
    background: linear-gradient(145deg, rgba(251, 113, 133, 0.12), rgba(167, 139, 250, 0.1));
    border: 1px solid var(--border-strong);
    display: flex;
    align-items: center;
    gap: 11px;
    text-align: left;
    transition: transform 0.22s var(--ease), border-color 0.22s var(--ease);
}

.dev-card:hover {
    transform: translateY(-2px);
    border-color: var(--accent);
}

.dev-avatar-sm {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--purple));
    color: #fff;
    font-weight: 900;
    font-size: 16px;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    box-shadow: 0 6px 18px rgba(251, 113, 133, 0.28);
}

.dev-card-meta {
    min-width: 0;
    flex: 1;
}

.dev-card-meta strong {
    display: block;
    font-size: 12.5px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.dev-card-meta span {
    display: block;
    font-size: 11px;
    color: var(--muted);
    margin-top: 2px;
}

/* MAIN AREA */
.main {
    margin-left: 252px;
    width: calc(100% - 252px);
    min-width: 0;
    padding: 26px 34px calc(var(--player-height) + 48px);
}

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 28px;
}

.greeting h2 {
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.4px;
}

.greeting p {
    font-size: 12.5px;
    color: var(--muted);
    margin-top: 4px;
}

.topbar-right {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
    justify-content: flex-end;
    min-width: 0;
}

.search {
    display: flex;
    align-items: center;
    width: min(410px, 100%);
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 0 12px;
    transition: border-color 0.2s var(--ease), box-shadow 0.2s var(--ease), background 0.2s var(--ease);
}

.search:focus-within {
    border-color: var(--accent);
    background: var(--panel2);
    box-shadow: 0 0 0 3px rgba(251, 113, 133, 0.14);
}

.search input {
    flex: 1;
    min-width: 0;
    background: transparent;
    border: 0;
    padding: 11px 10px;
    font-size: 13.5px;
}

.search input::placeholder {
    color: var(--muted2);
}

.search-clear {
    color: var(--muted);
    font-size: 14px;
    padding: 4px 6px;
    border-radius: 6px;
}

.search-clear:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.08);
}

.search-submit {
    color: var(--accent);
    font-weight: 700;
    padding: 4px 6px;
}

.profile-btn {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--purple));
    color: #fff;
    font-weight: 900;
    font-size: 15px;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
    transition: transform 0.2s var(--ease);
}

.profile-btn:hover {
    transform: scale(1.06);
}

/* PAGE TRANSITIONS */
.page-section {
    animation: pageFadeIn 0.32s var(--ease) both;
}

@keyframes pageFadeIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* HERO */
.hero {
    min-height: 255px;
    border-radius: var(--radius-lg);
    padding: 34px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    overflow: hidden;
    position: relative;
    background:
        radial-gradient(circle at 82% 35%, rgba(251, 113, 133, 0.36), transparent 44%),
        radial-gradient(circle at 65% 85%, rgba(167, 139, 250, 0.25), transparent 48%),
        linear-gradient(125deg, #1b1830 0%, #2b1a33 55%, #16182c 100%);
    border: 1px solid var(--border-strong);
    margin-bottom: 34px;
}

.hero::after {
    content: "♫";
    position: absolute;
    right: 60px;
    top: -68px;
    font-size: 290px;
    opacity: 0.07;
    transform: rotate(-14deg);
    pointer-events: none;
}

.hero-content {
    position: relative;
    z-index: 1;
    max-width: 500px;
}

.hero-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.14);
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.9px;
    margin-bottom: 14px;
}

.hero h1 {
    font-size: clamp(28px, 3.8vw, 42px);
    font-weight: 900;
    line-height: 1.1;
    letter-spacing: -1.2px;
}

.hero p {
    color: #e2e8f0;
    font-size: 13.5px;
    margin-top: 11px;
    line-height: 1.65;
}

.hero-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 22px;
}

.btn-primary {
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    border-radius: 12px;
    padding: 11px 20px;
    font-weight: 700;
    font-size: 13px;
    box-shadow: 0 8px 22px rgba(244, 63, 94, 0.28);
    transition: transform 0.2s var(--ease), filter 0.2s var(--ease);
}

.btn-primary:hover {
    transform: translateY(-2px);
    filter: brightness(1.06);
}

.btn-secondary {
    background: rgba(255, 255, 255, 0.1);
    color: #fff;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 600;
    font-size: 13px;
    transition: background 0.2s var(--ease), transform 0.2s var(--ease);
}

.btn-secondary:hover {
    background: rgba(255, 255, 255, 0.16);
    transform: translateY(-2px);
}

.hero-visual {
    position: relative;
    z-index: 1;
    width: 132px;
    height: 132px;
    border-radius: 28px;
    background: linear-gradient(135deg, rgba(251, 113, 133, 0.28), rgba(167, 139, 250, 0.28));
    border: 1px solid rgba(255, 255, 255, 0.2);
    display: grid;
    place-items: center;
    font-size: 58px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
    flex-shrink: 0;
}

/* SECTIONS & CATEGORIES */
.section {
    margin-bottom: 34px;
}

.section-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 16px;
}

.section-head h2 {
    font-size: 18.5px;
    font-weight: 800;
    letter-spacing: -0.3px;
}

.muted {
    color: var(--muted);
    font-size: 12px;
}

.link-btn {
    color: var(--accent);
    font-size: 12.5px;
    font-weight: 600;
    padding: 4px 8px;
    border-radius: 8px;
}

.link-btn:hover {
    background: rgba(251, 113, 133, 0.12);
}

.categories {
    display: flex;
    gap: 9px;
    flex-wrap: wrap;
}

.category {
    border: 1px solid var(--border);
    background: var(--panel);
    color: #cbd5e1;
    border-radius: 999px;
    padding: 9px 16px;
    font-size: 12.5px;
    font-weight: 500;
    transition: background 0.2s var(--ease), color 0.2s var(--ease), border-color 0.2s var(--ease), transform 0.18s var(--ease);
}

.category:hover {
    border-color: var(--accent);
    color: #fff;
    transform: translateY(-2px);
}

.category.active {
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    border-color: transparent;
    font-weight: 600;
    box-shadow: 0 6px 16px rgba(244, 63, 94, 0.25);
}

/* TRACK CARDS */
.music-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(172px, 1fr));
    gap: 16px;
}

.music-card {
    padding: 12px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    min-width: 0;
    display: flex;
    flex-direction: column;
    animation: cardEnter 0.35s var(--ease) both;
    transition: transform 0.24s var(--ease), background 0.24s var(--ease), border-color 0.24s var(--ease), box-shadow 0.24s var(--ease);
}

.music-card.playing-card {
    border-color: var(--accent);
    background: linear-gradient(180deg, rgba(251, 113, 133, 0.1), var(--panel2));
}

@keyframes cardEnter {
    from {
        opacity: 0;
        transform: translateY(10px) scale(0.985);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.music-card:hover {
    transform: translateY(-4px);
    background: var(--panel2);
    border-color: rgba(251, 113, 133, 0.45);
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.35);
}

.artwork {
    aspect-ratio: 1;
    position: relative;
    overflow: hidden;
    border-radius: 12px;
    background: var(--panel2);
    margin-bottom: 11px;
}

.artwork img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.4s var(--ease);
}

.music-card:hover .artwork img {
    transform: scale(1.06);
}

.preview-pill {
    position: absolute;
    top: 8px;
    left: 8px;
    background: rgba(9, 11, 18, 0.82);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #e2e8f0;
    font-size: 10px;
    font-weight: 700;
    padding: 3px 7px;
    border-radius: 999px;
    letter-spacing: 0.3px;
}

.art-play {
    position: absolute;
    bottom: 9px;
    right: 9px;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    opacity: 0;
    transform: translateY(8px) scale(0.94);
    transition: opacity 0.2s var(--ease), transform 0.22s var(--ease);
    font-size: 14px;
    display: grid;
    place-items: center;
    box-shadow: 0 8px 18px rgba(0, 0, 0, 0.45);
}

.music-card:hover .art-play,
.music-card.playing-card .art-play,
.music-card:focus-within .art-play {
    opacity: 1;
    transform: translateY(0) scale(1);
}

.art-play:hover {
    transform: scale(1.08);
}

.music-card h3 {
    font-size: 13px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.music-card p {
    color: var(--muted);
    font-size: 11.5px;
    margin-top: 4px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.card-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-top: 6px;
    font-size: 10.5px;
    color: var(--muted2);
}

.card-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.icon-action {
    color: var(--muted);
    font-size: 15px;
    padding: 4px 6px;
    border-radius: 8px;
    transition: color 0.18s var(--ease), background 0.18s var(--ease), transform 0.15s var(--ease);
}

.icon-action:hover {
    color: var(--accent);
    background: rgba(255, 255, 255, 0.05);
    transform: scale(1.08);
}

.icon-action.liked {
    color: var(--accent);
}

/* POPULAR ARTISTS ROW */
.artist-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(145px, 1fr));
    gap: 14px;
}

.artist-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 14px 12px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    transition: transform 0.22s var(--ease), background 0.22s var(--ease), border-color 0.22s var(--ease);
}

.artist-card:hover {
    transform: translateY(-4px);
    background: var(--panel2);
    border-color: rgba(167, 139, 250, 0.45);
}

.artist-card img {
    width: 78px;
    height: 78px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid rgba(255, 255, 255, 0.14);
}

.artist-card strong {
    font-size: 12.5px;
    max-width: 100%;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.artist-card span {
    font-size: 11px;
    color: var(--muted);
}

/* SKELETON & EMPTY */
.skeleton-card {
    padding: 12px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
}

.skel-box {
    border-radius: 10px;
    background: linear-gradient(90deg, var(--panel) 25%, var(--panel2) 50%, var(--panel) 75%);
    background-size: 200% 100%;
    animation: shimmer 1.4s infinite;
}

.skel-art {
    aspect-ratio: 1;
    margin-bottom: 10px;
}

.skel-line {
    height: 12px;
    margin-top: 8px;
    width: 80%;
}

.skel-line.short {
    width: 50%;
}

@keyframes shimmer {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}

.empty {
    padding: 36px 18px;
    text-align: center;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    color: var(--muted);
    grid-column: 1 / -1;
    line-height: 1.75;
    font-size: 13px;
}

/* LISTS (RECENT, PLAYLISTS, QUEUE, SETTINGS) */
.list-stack {
    display: grid;
    gap: 10px;
}

.list-row {
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 11px 14px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 13px;
    transition: background 0.2s var(--ease), border-color 0.2s var(--ease);
}

.list-row:hover {
    background: var(--panel2);
    border-color: var(--border-strong);
}

.list-row img {
    width: 46px;
    height: 46px;
    border-radius: 9px;
    object-fit: cover;
    flex-shrink: 0;
}

.row-info {
    flex: 1;
    min-width: 0;
}

.row-info strong, .row-info small {
    display: block;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}

.row-info strong {
    font-size: 13px;
}

.row-info small {
    font-size: 11.5px;
    color: var(--muted);
    margin-top: 3px;
}

.row-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
}

.pill-btn {
    background: var(--panel3);
    border: 1px solid var(--border);
    padding: 6px 11px;
    border-radius: 9px;
    font-size: 11.5px;
    font-weight: 600;
    transition: background 0.18s var(--ease), border-color 0.18s var(--ease);
}

.pill-btn:hover {
    border-color: var(--accent);
    color: #fff;
}

.pill-btn.danger:hover {
    border-color: #ef4444;
    color: #fca5a5;
}

/* SETTINGS */
.settings-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 16px;
}

.settings-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 20px;
}

.settings-card h3 {
    font-size: 15px;
    margin-bottom: 6px;
}

.settings-card > p {
    font-size: 12px;
    color: var(--muted);
    margin-bottom: 16px;
    line-height: 1.55;
}

.setting-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 11px 0;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.setting-row:first-of-type {
    border-top: 0;
    padding-top: 0;
}

.setting-row label {
    font-size: 13px;
    font-weight: 500;
}

.setting-row small {
    display: block;
    font-size: 11px;
    color: var(--muted);
    margin-top: 2px;
}

.toggle {
    width: 44px;
    height: 24px;
    border-radius: 999px;
    background: var(--panel3);
    border: 1px solid var(--border-strong);
    position: relative;
    flex-shrink: 0;
    transition: background 0.2s var(--ease);
}

.toggle.on {
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    border-color: transparent;
}

.toggle::after {
    content: "";
    position: absolute;
    top: 2px;
    left: 2px;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: #fff;
    transition: transform 0.2s var(--ease);
}

.toggle.on::after {
    transform: translateX(20px);
}

select.select-input {
    background: var(--panel2);
    border: 1px solid var(--border-strong);
    border-radius: 9px;
    padding: 7px 11px;
    font-size: 12.5px;
}

/* BOTTOM PLAYER */
.player {
    position: fixed;
    z-index: 20;
    bottom: 0;
    left: 252px;
    right: 0;
    min-height: var(--player-height);
    background: rgba(11, 15, 25, 0.94);
    backdrop-filter: blur(22px);
    border-top: 1px solid var(--border-strong);
    padding: 11px 22px;
}

.player-inner {
    display: grid;
    grid-template-columns: 1.1fr 1.5fr 1fr;
    align-items: center;
    gap: 18px;
}

.now {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
}

.now-art-wrap {
    width: 54px;
    height: 54px;
    border-radius: 11px;
    overflow: hidden;
    background: var(--panel2);
    border: 1px solid var(--border);
    flex-shrink: 0;
}

.now-art-wrap img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.spin-active {
    animation: albumSpin 14s linear infinite;
}

@keyframes albumSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

.now-info {
    min-width: 0;
    flex: 1;
}

.now-title-row {
    display: flex;
    align-items: center;
    gap: 7px;
    min-width: 0;
}

.now-info strong {
    font-size: 13px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.preview-tag {
    font-size: 9.5px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 2px 6px;
    border-radius: 6px;
    background: rgba(251, 113, 133, 0.18);
    color: var(--accent);
    border: 1px solid rgba(251, 113, 133, 0.35);
    flex-shrink: 0;
}

.now-info small {
    display: block;
    font-size: 11px;
    color: var(--muted);
    margin-top: 3px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.player-center {
    min-width: 0;
}

.player-buttons {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 16px;
}

.ctrl-btn {
    color: var(--muted);
    font-size: 16px;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    transition: color 0.18s var(--ease), background 0.18s var(--ease), transform 0.15s var(--ease);
}

.ctrl-btn:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.06);
}

.ctrl-btn.selected {
    color: var(--accent);
    background: rgba(251, 113, 133, 0.14);
}

.play-main {
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    width: 42px;
    height: 42px;
    border-radius: 50%;
    font-size: 15px;
    display: grid;
    place-items: center;
    box-shadow: 0 6px 18px rgba(244, 63, 94, 0.35);
    transition: transform 0.18s var(--ease);
}

.play-main:hover {
    transform: scale(1.06);
}

.progress {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-top: 8px;
}

.progress span {
    font-size: 10.5px;
    color: var(--muted);
    min-width: 34px;
    text-align: center;
    font-variant-numeric: tabular-nums;
}

input[type="range"] {
    accent-color: var(--accent);
    cursor: pointer;
    min-width: 0;
}

#seek {
    flex: 1;
    height: 5px;
}

.player-right {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 10px;
}

.volume {
    display: flex;
    align-items: center;
    gap: 7px;
}

.volume input {
    width: 82px;
}

.ext-link {
    font-size: 11px;
    color: var(--muted);
    padding: 5px 8px;
    border-radius: 8px;
    border: 1px solid var(--border);
    text-decoration: none;
    white-space: nowrap;
}

.ext-link:hover {
    color: #fff;
    border-color: var(--accent);
}

/* FULLSCREEN PLAYER */
.fullscreen-player {
    position: fixed;
    inset: 0;
    z-index: 40;
    background:
        radial-gradient(circle at 50% 25%, rgba(251, 113, 133, 0.22), transparent 50%),
        linear-gradient(180deg, #101524 0%, #07090f 100%);
    backdrop-filter: blur(28px);
    padding: 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    animation: pageFadeIn 0.25s var(--ease);
}

.fs-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    max-width: 780px;
    width: 100%;
    margin: 0 auto;
}

.fs-body {
    max-width: 520px;
    width: 100%;
    margin: auto;
    text-align: center;
}

.fs-art {
    width: min(280px, 66vw);
    aspect-ratio: 1;
    border-radius: 24px;
    overflow: hidden;
    margin: 0 auto 24px;
    border: 1px solid var(--border-strong);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
}

.fs-art img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.fs-body h2 {
    font-size: 24px;
    font-weight: 800;
}

.fs-body p {
    color: var(--muted);
    margin-top: 6px;
    font-size: 14px;
}

/* MODALS */
.modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 50;
    background: rgba(3, 5, 10, 0.72);
    backdrop-filter: blur(8px);
    display: grid;
    place-items: center;
    padding: 18px;
    animation: fadeOnly 0.2s var(--ease);
}

@keyframes fadeOnly {
    from { opacity: 0; }
    to { opacity: 1; }
}

.modal-card {
    width: min(460px, 100%);
    background: var(--panel);
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-lg);
    padding: 26px;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.6);
    animation: modalPop 0.25s var(--ease);
}

@keyframes modalPop {
    from {
        opacity: 0;
        transform: translateY(12px) scale(0.97);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.modal-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 18px;
}

.modal-close {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.06);
    color: var(--muted);
    font-size: 16px;
    display: grid;
    place-items: center;
}

.modal-close:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.12);
}

.dev-hero-box {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px;
    border-radius: var(--radius-md);
    background: linear-gradient(135deg, rgba(251, 113, 133, 0.14), rgba(167, 139, 250, 0.14));
    border: 1px solid var(--border);
    margin-bottom: 16px;
}

.dev-avatar-lg {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--purple));
    color: #fff;
    font-size: 28px;
    font-weight: 900;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    box-shadow: 0 10px 25px rgba(251, 113, 133, 0.35);
}

.dev-bio {
    font-size: 13px;
    color: #cbd5e1;
    line-height: 1.65;
    margin-bottom: 16px;
}

.dev-meta-list {
    display: grid;
    gap: 8px;
    font-size: 12px;
    color: var(--muted);
    background: var(--panel2);
    border-radius: 12px;
    padding: 12px 14px;
    border: 1px solid var(--border);
}

.dev-meta-list div {
    display: flex;
    justify-content: space-between;
    gap: 10px;
}

.dev-meta-list strong {
    color: var(--text);
}

/* TOAST */
.toast {
    position: fixed;
    z-index: 60;
    top: 20px;
    left: 50%;
    transform: translate(-50%, -14px);
    background: var(--panel3);
    color: #fff;
    padding: 12px 18px;
    border: 1px solid var(--border-strong);
    border-radius: 12px;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.22s var(--ease), transform 0.22s var(--ease);
    font-size: 12.5px;
    font-weight: 500;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45);
    max-width: min(92vw, 540px);
    text-align: center;
}

.toast.show {
    opacity: 1;
    transform: translate(-50%, 0);
}

.spinner {
    display: inline-block;
    width: 15px;
    height: 15px;
    border: 2px solid rgba(255, 255, 255, 0.22);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
    vertical-align: middle;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

.hidden {
    display: none !important;
}

html[data-animations="off"] *,
html[data-animations="off"] *::before,
html[data-animations="off"] *::after {
    animation-duration: 0.001ms !important;
    transition-duration: 0.001ms !important;
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.001ms !important;
        transition-duration: 0.001ms !important;
    }
}

/* TABLET & MOBILE */
@media (max-width: 1080px) {
    .sidebar {
        width: 215px;
    }
    .main {
        margin-left: 215px;
        width: calc(100% - 215px);
        padding: 22px 20px calc(var(--player-height) + 40px);
    }
    .player {
        left: 215px;
    }
    .player-inner {
        grid-template-columns: 1fr 1.3fr auto;
    }
    .volume input {
        width: 64px;
    }
}

@media (max-width: 760px) {
    .sidebar {
        width: 100%;
        height: 62px;
        top: auto;
        bottom: 0;
        inset: auto 0 0;
        padding: 4px 6px;
        border-top: 1px solid var(--border-strong);
        border-right: 0;
        flex-direction: row;
        align-items: center;
        justify-content: space-around;
        overflow: visible;
        background: rgba(11, 15, 25, 0.98);
    }
    .brand-wrap, .nav-label, .dev-card, .nav-badge {
        display: none;
    }
    .nav-item {
        width: auto;
        padding: 7px 8px;
        margin: 0;
        flex-direction: column;
        gap: 2px;
        font-size: 10px;
        justify-content: center;
    }
    .nav-item.active::before {
        display: none;
    }
    .nav-icon {
        font-size: 17px;
    }
    .main {
        margin: 0;
        width: 100%;
        padding: 18px 14px 190px;
    }
    .topbar {
        flex-wrap: wrap;
        gap: 10px;
    }
    .greeting {
        width: calc(100% - 54px);
    }
    .topbar-right {
        width: 100%;
        order: 3;
    }
    .search {
        width: 100%;
        max-width: none;
    }
    .hero {
        padding: 22px;
        min-height: 205px;
    }
    .hero-visual {
        width: 76px;
        height: 76px;
        font-size: 34px;
        border-radius: 18px;
    }
    .music-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 11px;
    }
    .art-play {
        opacity: 1;
        transform: none;
        width: 34px;
        height: 34px;
    }
    .player {
        left: 0;
        bottom: 62px;
        padding: 9px 12px;
    }
    .player-inner {
        grid-template-columns: 1fr auto;
        gap: 8px;
    }
    .player-center {
        grid-column: 1 / -1;
        grid-row: 2;
    }
    .volume {
        display: none;
    }
    .now-art-wrap {
        width: 44px;
        height: 44px;
    }
}
</style>
</head>

<body>
<div class="layout">
    <aside class="sidebar" aria-label="Primary Navigation">
        <div class="brand-wrap">
            <div class="logo"><span class="logo-dot"></span>Pulse<span>Vibe.</span></div>
            <div class="brand-sub">Dev by Bheesham057</div>
        </div>

        <div class="nav-label">MENU</div>
        <button class="nav-item active" data-page="home">
            <span class="nav-icon">⌂</span> Home
        </button>
        <button class="nav-item" data-page="discover">
            <span class="nav-icon">◈</span> Discover
        </button>
        <button class="nav-item" data-page="search">
            <span class="nav-icon">⌕</span> Search
        </button>
        <button class="nav-item" data-page="queue">
            <span class="nav-icon">☰</span> Queue
            <span class="nav-badge" id="queueCountBadge">0</span>
        </button>

        <div class="nav-label">YOUR LIBRARY</div>
        <button class="nav-item" data-page="favorites">
            <span class="nav-icon">♡</span> Favorites
            <span class="nav-badge" id="favCountBadge">0</span>
        </button>
        <button class="nav-item" data-page="recent">
            <span class="nav-icon">◷</span> Recently Played
        </button>
        <button class="nav-item" data-page="playlists">
            <span class="nav-icon">▤</span> Playlists
            <span class="nav-badge" id="plCountBadge">0</span>
        </button>

        <div class="nav-label">APP</div>
        <button class="nav-item" data-page="settings">
            <span class="nav-icon">⚙</span> Settings &amp; About
        </button>

        <button class="dev-card" id="openDevSidebarBtn" type="button" title="Open Developer Profile">
            <div class="dev-avatar-sm">B</div>
            <div class="dev-card-meta">
                <strong>Dev by Bheesham057</strong>
                <span>Developer Profile · B</span>
            </div>
        </button>
    </aside>

    <main class="main">
        <header class="topbar">
            <div class="greeting">
                <h2 id="greeting">Good afternoon 👋</h2>
                <p>Licensed 30s audio previews · No unexpected track skipping.</p>
            </div>

            <div class="topbar-right">
                <form class="search" id="searchForm">
                    <span style="color:var(--muted)">⌕</span>
                    <input id="query" type="search" placeholder="Search songs, artists, albums..." autocomplete="off">
                    <button type="button" class="search-clear" id="clearSearchBtn" title="Clear search">✕</button>
                    <button type="submit" class="search-submit" title="Search">↵</button>
                </form>

                <button class="profile-btn" id="openDevTopBtn" type="button" title="Dev by Bheesham057 — Developer Profile">B</button>
            </div>
        </header>

        <!-- HOME -->
        <section id="homePage" class="page-section">
            <section class="hero">
                <div class="hero-content">
                    <span class="hero-tag">✦ PULSE VIBE · DEV BY BHEESHAM057</span>
                    <h1>Music for every mood.</h1>
                    <p>Discover trending tracks, popular artists, romantic melodies, lo-fi beats, Punjabi &amp; Bollywood hits, relaxing sounds, and workout anthems.</p>
                    <div class="hero-actions">
                        <button type="button" class="btn-primary" id="heroExploreBtn">Explore Trending →</button>
                        <button type="button" class="btn-secondary" id="heroPlayFeaturedBtn">▶ Play Featured</button>
                    </div>
                </div>
                <div class="hero-visual" aria-hidden="true">♫</div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Mood &amp; Vibe Selector</h2>
                    <span class="muted">Click a vibe to browse</span>
                </div>
                <div class="categories" id="moodCategories">
                    <button type="button" class="category active" data-term="Trending music hits 2026">🔥 Trending</button>
                    <button type="button" class="category" data-term="Hindi romantic songs">💗 Romantic</button>
                    <button type="button" class="category" data-term="Hindi lo fi chill">🌙 Lo-fi</button>
                    <button type="button" class="category" data-term="Punjabi hits">⚡ Punjabi</button>
                    <button type="button" class="category" data-term="Bollywood top songs">🎬 Bollywood</button>
                    <button type="button" class="category" data-term="Relaxing ambient calm music">🌿 Relaxing</button>
                    <button type="button" class="category" data-term="Workout high energy beats">🏋 Workout</button>
                </div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Featured For You</h2>
                    <button type="button" class="link-btn" data-open-term="Arijit Singh hits">See all →</button>
                </div>
                <div class="music-grid" id="featured"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Trending Now 🔥</h2>
                    <button type="button" class="link-btn" data-open-term="Trending music hits 2026">See all →</button>
                </div>
                <div class="music-grid" id="trending"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Popular Artists</h2>
                    <span class="muted">Tap an artist to explore</span>
                </div>
                <div class="artist-grid" id="popularArtists"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Romantic Vibes 💗</h2>
                    <button type="button" class="link-btn" data-open-term="Hindi romantic songs">See all →</button>
                </div>
                <div class="music-grid" id="romantic"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Late Night Lo-fi 🌙</h2>
                    <button type="button" class="link-btn" data-open-term="Hindi lo fi chill">See all →</button>
                </div>
                <div class="music-grid" id="lofi"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Punjabi Beats ⚡</h2>
                    <button type="button" class="link-btn" data-open-term="Punjabi hits">See all →</button>
                </div>
                <div class="music-grid" id="punjabi"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Bollywood Spotlight 🎬</h2>
                    <button type="button" class="link-btn" data-open-term="Bollywood top songs">See all →</button>
                </div>
                <div class="music-grid" id="bollywood"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Relaxing &amp; Calm 🌿</h2>
                    <button type="button" class="link-btn" data-open-term="Relaxing ambient calm music">See all →</button>
                </div>
                <div class="music-grid" id="relaxing"></div>
            </section>

            <section class="section">
                <div class="section-head">
                    <h2>Workout Energy 🏋</h2>
                    <button type="button" class="link-btn" data-open-term="Workout high energy beats">See all →</button>
                </div>
                <div class="music-grid" id="workout"></div>
            </section>
        </section>

        <!-- DISCOVER -->
        <section id="discoverPage" class="page-section hidden">
            <div class="section-head">
                <h2>Discover Music</h2>
                <span class="muted">Curated categories &amp; moods</span>
            </div>
            <div class="categories" id="discoverCategories"></div>
            <div class="section" style="margin-top:26px">
                <div class="section-head">
                    <h2 id="discoverTitle">Trending</h2>
                    <span class="muted" id="discoverCount"></span>
                </div>
                <div class="music-grid" id="discoverResults"></div>
            </div>
        </section>

        <!-- SEARCH -->
        <section id="searchPage" class="page-section hidden">
            <div class="section-head">
                <h2>Search Results</h2>
                <span class="muted">Matches songs, artists &amp; albums</span>
            </div>
            <p class="muted" id="searchDescription" style="margin-bottom:18px"></p>
            <div class="music-grid" id="searchResults"></div>
        </section>

        <!-- QUEUE -->
        <section id="queuePage" class="page-section hidden">
            <div class="section-head">
                <h2>Playback Queue</h2>
                <div style="display:flex;gap:8px">
                    <button type="button" class="pill-btn danger" id="clearQueueBtn">Clear Queue</button>
                </div>
            </div>
            <div class="list-stack" id="queueResults"></div>
        </section>

        <!-- FAVORITES -->
        <section id="favoritesPage" class="page-section hidden">
            <div class="section-head">
                <h2>♡ Your Favorites</h2>
                <span class="muted" id="favoritesSubtitle"></span>
            </div>
            <div class="music-grid" id="favoriteResults"></div>
        </section>

        <!-- RECENT -->
        <section id="recentPage" class="page-section hidden">
            <div class="section-head">
                <h2>◷ Recently Played</h2>
                <button type="button" class="pill-btn danger" id="clearRecentBtn">Clear History</button>
            </div>
            <div class="list-stack" id="recentResults"></div>
        </section>

        <!-- PLAYLISTS -->
        <section id="playlistsPage" class="page-section hidden">
            <div class="section-head">
                <h2>Your Playlists</h2>
                <button type="button" class="btn-primary" id="createPlaylistBtn">+ Create Playlist</button>
            </div>
            <div class="list-stack" id="playlistResults"></div>
        </section>

        <!-- SETTINGS & ABOUT -->
        <section id="settingsPage" class="page-section hidden">
            <div class="section-head">
                <h2>Settings &amp; About</h2>
                <span class="muted">Saved automatically in your browser</span>
            </div>

            <div class="settings-grid">
                <div class="settings-card">
                    <h3>Playback &amp; Audio</h3>
                    <p>Control preview completion behavior and default volume.</p>

                    <div class="setting-row">
                        <div>
                            <label for="autoplayToggle">Autoplay next track on end</label>
                            <small>Off by default so previews stop cleanly when finished.</small>
                        </div>
                        <button type="button" class="toggle" id="autoplayToggle" role="switch" aria-checked="false"></button>
                    </div>

                    <div class="setting-row">
                        <div>
                            <label for="defaultVolumeRange">Default Volume</label>
                            <small id="defaultVolumeLabel">80%</small>
                        </div>
                        <input type="range" id="defaultVolumeRange" min="0" max="1" step="0.05" value="0.8" style="width:110px">
                    </div>
                </div>

                <div class="settings-card">
                    <h3>Appearance &amp; Motion</h3>
                    <p>Customize dark palette and interface animations.</p>

                    <div class="setting-row">
                        <div>
                            <label for="themeSelect">Color Theme</label>
                            <small>Choose dark surface &amp; accent styling.</small>
                        </div>
                        <select id="themeSelect" class="select-input">
                            <option value="midnight">Midnight Rose</option>
                            <option value="obsidian">Obsidian Violet</option>
                            <option value="aurora">Aurora Teal</option>
                        </select>
                    </div>

                    <div class="setting-row">
                        <div>
                            <label for="animationsToggle">Smooth Animations</label>
                            <small>Card motion, transitions &amp; spinning artwork.</small>
                        </div>
                        <button type="button" class="toggle on" id="animationsToggle" role="switch" aria-checked="true"></button>
                    </div>
                </div>

                <div class="settings-card">
                    <h3>About Pulse Vibe</h3>
                    <p>Pulse Vibe v2.1.0 plays 30-second licensed audio previews provided by the iTunes Search API. Full-length streaming is not provided in-app; when available, external store links open on Apple/iTunes.</p>

                    <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:8px">
                        <button type="button" class="btn-primary" id="openDevSettingsBtn">Developer Profile (B)</button>
                        <button type="button" class="pill-btn danger" id="resetSettingsBtn">Reset Preferences</button>
                    </div>
                </div>
            </div>
        </section>
    </main>
</div>

<!-- BOTTOM PLAYER -->
<footer class="player" aria-label="Audio Player">
    <div class="player-inner">
        <div class="now">
            <div class="now-art-wrap">
                <img id="nowArt" alt="Now playing artwork">
            </div>
            <div class="now-info">
                <div class="now-title-row">
                    <strong id="nowTitle">Welcome to Pulse Vibe</strong>
                    <span class="preview-tag hidden" id="nowPreviewBadge">30s Preview</span>
                </div>
                <small id="nowArtist">Select a track to start listening</small>
            </div>
            <button type="button" class="icon-action" id="nowFavorite" title="Toggle Favorite">♡</button>
        </div>

        <div class="player-center">
            <div class="player-buttons">
                <button type="button" class="ctrl-btn" id="shuffle" title="Shuffle">⤨</button>
                <button type="button" class="ctrl-btn" id="previous" title="Previous Track">⏮</button>
                <button type="button" class="play-main" id="play" title="Play / Pause"><span id="playIcon">▶</span></button>
                <button type="button" class="ctrl-btn" id="next" title="Next Track">⏭</button>
                <button type="button" class="ctrl-btn" id="repeat" title="Repeat Current Track">↻</button>
            </div>

            <div class="progress">
                <span id="currentTime">0:00</span>
                <input type="range" id="seek" min="0" max="100" step="0.1" value="0" aria-label="Seek audio position">
                <span id="duration">0:00</span>
            </div>
        </div>

        <div class="player-right">
            <a id="fullTrackLink" class="ext-link hidden" href="#" target="_blank" rel="noopener noreferrer" title="Open on iTunes / Apple Music">iTunes ↗</a>
            <div class="volume">
                <button type="button" class="ctrl-btn" id="mute" title="Mute / Unmute">🔊</button>
                <input type="range" id="volume" min="0" max="1" step="0.01" value="0.8" aria-label="Volume">
            </div>
            <button type="button" class="ctrl-btn" id="openFullscreenBtn" title="Full-Screen Player">⛶</button>
        </div>
    </div>
</footer>

<!-- FULL-SCREEN PLAYER -->
<div class="fullscreen-player hidden" id="fullscreenPlayer" role="dialog" aria-modal="true" aria-label="Full-Screen Player">
    <div class="fs-top">
        <span class="muted">Now Playing · Pulse Vibe</span>
        <button type="button" class="pill-btn" id="closeFullscreenBtn">✕ Minimize</button>
    </div>

    <div class="fs-body">
        <div class="fs-art">
            <img id="fsArt" alt="Full screen artwork">
        </div>
        <h2 id="fsTitle">No track selected</h2>
        <p id="fsArtist">Choose a track from Home, Discover, or Search</p>
        <p class="muted" id="fsNotice" style="margin-top:8px;font-size:12px"></p>

        <div class="progress" style="margin-top:24px">
            <span id="fsCurrentTime">0:00</span>
            <input type="range" id="fsSeek" min="0" max="100" step="0.1" value="0" aria-label="Full screen seek">
            <span id="fsDuration">0:00</span>
        </div>

        <div class="player-buttons" style="margin-top:20px;gap:22px">
            <button type="button" class="ctrl-btn" id="fsShuffle" title="Shuffle">⤨</button>
            <button type="button" class="ctrl-btn" id="fsPrevious" title="Previous">⏮</button>
            <button type="button" class="play-main" id="fsPlay" title="Play / Pause"><span id="fsPlayIcon">▶</span></button>
            <button type="button" class="ctrl-btn" id="fsNext" title="Next">⏭</button>
            <button type="button" class="ctrl-btn" id="fsRepeat" title="Repeat">↻</button>
        </div>
    </div>

    <div style="text-align:center" class="muted">Dev by Bheesham057 · © 2026 Bheesham057</div>
</div>

<!-- DEVELOPER PROFILE MODAL -->
<div class="modal-backdrop hidden" id="devModal" role="dialog" aria-modal="true" aria-labelledby="devModalTitle">
    <div class="modal-card">
        <div class="modal-head">
            <h3 id="devModalTitle">Developer Profile</h3>
            <button type="button" class="modal-close" id="closeDevModalBtn" aria-label="Close modal">✕</button>
        </div>

        <div class="dev-hero-box">
            <div class="dev-avatar-lg">B</div>
            <div>
                <div style="font-size:18px;font-weight:800">B</div>
                <div style="font-size:13px;color:var(--accent);font-weight:600;margin-top:2px">Dev by Bheesham057</div>
                <div style="font-size:12px;color:var(--muted);margin-top:3px">Developer / Creator of Pulse Vibe</div>
            </div>
        </div>

        <p class="dev-bio">
            Built with care to deliver a fast, clean music discovery experience with dependable audio playback controls, mood-based exploration, persistent playlists, and smooth dark-mode UI animations.
        </p>

        <div class="dev-meta-list">
            <div><span>Application</span><strong>Pulse Vibe</strong></div>
            <div><span>Developer</span><strong>Bheesham057</strong></div>
            <div><span>Profile Identity</span><strong>B</strong></div>
            <div><span>Role</span><strong>Developer / Creator of Pulse Vibe</strong></div>
            <div><span>Version</span><strong>2.1.0</strong></div>
            <div><span>Copyright</span><strong>© 2026 Bheesham057</strong></div>
        </div>
    </div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
<audio id="audio" preload="metadata"></audio>

<script>
(() => {
    "use strict";

    const $ = id => document.getElementById(id);
    const audio = $("audio");

    const STORAGE_KEYS = {
        favorites: "pulse_vibe_favorites_v2",
        recent: "pulse_vibe_recent_v2",
        playlists: "pulse_vibe_playlists_v2",
        settings: "pulse_vibe_settings_v2",
    };

    const DEFAULT_SETTINGS = {
        autoplay: false,
        defaultVolume: 0.8,
        theme: "midnight",
        animations: true,
    };

    function readJson(key, fallback) {
        try {
            const raw = localStorage.getItem(key);
            return raw ? JSON.parse(raw) : fallback;
        } catch {
            return fallback;
        }
    }

    let favorites = readJson(STORAGE_KEYS.favorites, []);
    let recent = readJson(STORAGE_KEYS.recent, []);
    let playlists = readJson(STORAGE_KEYS.playlists, []);
    let settings = { ...DEFAULT_SETTINGS, ...readJson(STORAGE_KEYS.settings, {}) };

    let homeData = {};
    let currentTrack = null;
    let queueList = [];
    let shuffleEnabled = false;
    let repeatEnabled = false;
    let isSeeking = false;
    let playRequestToken = 0;
    let toastTimer = null;

    function saveAll() {
        try {
            localStorage.setItem(STORAGE_KEYS.favorites, JSON.stringify(favorites));
            localStorage.setItem(STORAGE_KEYS.recent, JSON.stringify(recent));
            localStorage.setItem(STORAGE_KEYS.playlists, JSON.stringify(playlists));
            localStorage.setItem(STORAGE_KEYS.settings, JSON.stringify(settings));
        } catch {
            // Ignore storage quota errors gracefully
        }
        updateBadges();
    }

    function updateBadges() {
        $("queueCountBadge").textContent = String(queueList.length);
        $("favCountBadge").textContent = String(favorites.length);
        $("plCountBadge").textContent = String(playlists.length);
        $("favoritesSubtitle").textContent = `${favorites.length} saved track${favorites.length === 1 ? "" : "s"}`;
    }

    function showToast(msg) {
        const el = $("toast");
        el.textContent = msg;
        el.classList.add("show");
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => el.classList.remove("show"), 2800);
    }

    function formatTime(sec) {
        if (!Number.isFinite(sec) || sec < 0) return "0:00";
        const mins = Math.floor(sec / 60);
        const rem = Math.floor(sec % 60);
        return `${mins}:${String(rem).padStart(2, "0")}`;
    }

    function formatFullLength(ms) {
        if (!ms || ms <= 0) return "";
        const totalSec = Math.round(ms / 1000);
        return `${Math.floor(totalSec / 60)}:${String(totalSec % 60).padStart(2, "0")}`;
    }

    function uniqueTracks(list) {
        const seen = new Set();
        return (Array.isArray(list) ? list : []).filter(t => {
            if (!t || !t.id || !t.url || seen.has(t.id)) return false;
            seen.add(t.id);
            return true;
        });
    }

    function allKnownTracks() {
        return uniqueTracks([
            ...Object.values(homeData).flat(),
            ...queueList,
            ...favorites,
            ...recent,
            ...playlists.flatMap(p => p.tracks || []),
        ]);
    }

    function isFavorite(track) {
        return Boolean(track && favorites.some(item => item.id === track.id));
    }

    function renderSkeletons(containerId, count = 6) {
        const container = $(containerId);
        if (!container) return;
        container.innerHTML = "";
        for (let i = 0; i < count; i++) {
            const card = document.createElement("div");
            card.className = "skeleton-card";
            card.innerHTML = `
                <div class="skel-box skel-art"></div>
                <div class="skel-box skel-line"></div>
                <div class="skel-box skel-line short"></div>
            `;
            container.appendChild(card);
        }
    }

    function createTrackCard(track, listContext, options = {}) {
        const card = document.createElement("article");
        const isCurrent = currentTrack?.id === track.id;
        card.className = `music-card${isCurrent ? " playing-card" : ""}`;
        card.dataset.trackId = String(track.id);

        const art = document.createElement("div");
        art.className = "artwork";

        const img = document.createElement("img");
        img.src = track.artwork || "";
        img.alt = track.title || "Track cover";
        img.loading = "lazy";
        img.onerror = () => { img.style.opacity = "0.25"; };

        const badge = document.createElement("span");
        badge.className = "preview-pill";
        badge.textContent = "30s Preview";

        const playBtn = document.createElement("button");
        playBtn.type = "button";
        playBtn.className = "art-play";
        playBtn.title = isCurrent && !audio.paused ? "Pause preview" : "Play 30s preview";
        playBtn.textContent = isCurrent && !audio.paused ? "⏸" : "▶";
        playBtn.addEventListener("click", e => {
            e.stopPropagation();
            playTrack(track, listContext);
        });

        art.append(img, badge, playBtn);

        const title = document.createElement("h3");
        title.textContent = track.title;
        title.title = track.title;

        const artist = document.createElement("p");
        artist.textContent = track.artist;
        artist.title = `${track.artist}${track.album ? " · " + track.album : ""}`;

        const meta = document.createElement("div");
        meta.className = "card-meta";
        const fullLen = formatFullLength(track.full_duration_ms);
        meta.innerHTML = `
            <span>Preview: 0:30</span>
            <span>${fullLen ? `Full: ${fullLen}` : (track.genre || "Music")}</span>
        `;

        const actions = document.createElement("div");
        actions.className = "card-actions";

        const favBtn = document.createElement("button");
        favBtn.type = "button";
        favBtn.className = `icon-action${isFavorite(track) ? " liked" : ""}`;
        favBtn.title = isFavorite(track) ? "Remove from Favorites" : "Add to Favorites";
        favBtn.textContent = isFavorite(track) ? "♥" : "♡";
        favBtn.addEventListener("click", e => {
            e.stopPropagation();
            toggleFavorite(track);
        });

        const plBtn = document.createElement("button");
        plBtn.type = "button";
        plBtn.className = "icon-action";
        plBtn.title = options.playlistId ? "Remove from this playlist" : "Add to Playlist";
        plBtn.textContent = options.playlistId ? "✕" : "+";
        plBtn.addEventListener("click", e => {
            e.stopPropagation();
            if (options.playlistId) {
                removeTrackFromPlaylist(options.playlistId, track.id);
            } else {
                addTrackToPlaylist(track);
            }
        });

        const dlBtn = document.createElement("button");
        dlBtn.type = "button";
        dlBtn.className = "icon-action";
        dlBtn.title = "Download 30s preview";
        dlBtn.textContent = "↓";
        dlBtn.addEventListener("click", e => {
            e.stopPropagation();
            downloadPreview(track);
        });

        actions.append(favBtn, plBtn, dlBtn);
        card.append(art, title, artist, meta, actions);
        return card;
    }

    function renderCards(containerId, tracks, options = {}) {
        const container = $(containerId);
        if (!container) return;
        const list = uniqueTracks(tracks);
        container.innerHTML = "";

        if (!list.length) {
            container.innerHTML = `<div class="empty">${options.emptyText || "No tracks found here yet."}</div>`;
            return;
        }

        list.forEach(track => {
            container.appendChild(createTrackCard(track, list, options));
        });
    }

    function renderPopularArtists() {
        const container = $("popularArtists");
        if (!container) return;
        const source = uniqueTracks([
            ...(homeData.artists || []),
            ...(homeData.featured || []),
            ...(homeData.trending || []),
        ]);

        const byArtist = [];
        const seenArtists = new Set();
        for (const t of source) {
            const key = (t.artist || "").toLowerCase();
            if (!key || seenArtists.has(key)) continue;
            seenArtists.add(key);
            byArtist.push(t);
            if (byArtist.length >= 8) break;
        }

        container.innerHTML = "";
        if (!byArtist.length) {
            container.innerHTML = `<div class="empty">Artists will appear once music loads.</div>`;
            return;
        }

        byArtist.forEach(item => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "artist-card";
            btn.innerHTML = `
                <img src="${item.artwork || ""}" alt="${item.artist}" loading="lazy">
                <strong>${item.artist}</strong>
                <span>Artist · Tap to browse</span>
            `;
            btn.addEventListener("click", () => openDiscoverTerm(item.artist));
            container.appendChild(btn);
        });
    }

    function syncCardStates() {
        document.querySelectorAll(".music-card[data-track-id]").forEach(card => {
            const tid = String(card.dataset.trackId);
            const track = allKnownTracks().find(t => String(t.id) === tid);
            const isCurr = currentTrack && String(currentTrack.id) === tid;
            card.classList.toggle("playing-card", Boolean(isCurr));

            const playBtn = card.querySelector(".art-play");
            if (playBtn) {
                playBtn.textContent = isCurr && !audio.paused ? "⏸" : "▶";
                playBtn.title = isCurr && !audio.paused ? "Pause preview" : "Play 30s preview";
            }

            const favBtn = card.querySelector(".icon-action");
            if (favBtn && track) {
                const fav = isFavorite(track);
                favBtn.textContent = fav ? "♥" : "♡";
                favBtn.classList.toggle("liked", fav);
            }
        });

        if (currentTrack) {
            $("nowFavorite").textContent = isFavorite(currentTrack) ? "♥" : "♡";
            $("nowFavorite").classList.toggle("liked", isFavorite(currentTrack));
        }
    }

    function toggleFavorite(track) {
        if (!track?.id) return;
        if (isFavorite(track)) {
            favorites = favorites.filter(item => item.id !== track.id);
            showToast("Removed from Favorites");
        } else {
            favorites = [track, ...favorites.filter(item => item.id !== track.id)];
            showToast("Added to Favorites ♥");
        }
        saveAll();
        syncCardStates();
        if (!$("favoritesPage").classList.contains("hidden")) {
            renderCards("favoriteResults", favorites, { emptyText: "No favorite tracks yet. Click ♡ on any track." });
        }
    }

    /* AUDIO ENGINE (NO UNEXPECTED PREVIEW AUTO-SKIP) */
    function updatePlayerUI() {
        if (!currentTrack) return;
        $("nowTitle").textContent = currentTrack.title;
        $("nowArtist").textContent = `${currentTrack.artist} · ${currentTrack.album || "Preview"}`;
        $("nowArt").src = currentTrack.artwork || "";
        $("nowPreviewBadge").classList.remove("hidden");
        $("nowFavorite").textContent = isFavorite(currentTrack) ? "♥" : "♡";

        $("fsTitle").textContent = currentTrack.title;
        $("fsArtist").textContent = `${currentTrack.artist}${currentTrack.album ? " — " + currentTrack.album : ""}`;
        $("fsArt").src = currentTrack.artwork || "";
        const fullLen = formatFullLength(currentTrack.full_duration_ms);
        $("fsNotice").textContent = fullLen
            ? `30-second licensed preview (Full song length: ${fullLen}). Autoplay is ${settings.autoplay ? "ON" : "OFF"}.`
            : `30-second licensed preview. Autoplay is ${settings.autoplay ? "ON" : "OFF"}.`;

        if (currentTrack.track_view_url) {
            $("fullTrackLink").href = currentTrack.track_view_url;
            $("fullTrackLink").classList.remove("hidden");
        } else {
            $("fullTrackLink").classList.add("hidden");
        }

        const isPlaying = !audio.paused;
        $("playIcon").textContent = isPlaying ? "⏸" : "▶";
        $("fsPlayIcon").textContent = isPlaying ? "⏸" : "▶";
        $("play").title = isPlaying ? "Pause" : "Play";

        const shouldSpin = isPlaying && settings.animations;
        $("nowArt").classList.toggle("spin-active", shouldSpin);
        $("fsArt").classList.toggle("spin-active", shouldSpin);

        syncCardStates();
    }

    async function playTrack(track, contextList = null) {
        if (!track?.url) {
            showToast("Audio preview unavailable for this track");
            return;
        }

        if (currentTrack?.id === track.id && audio.src === track.url) {
            if (!audio.paused) {
                audio.pause();
                return;
            }
            if (audio.ended || audio.currentTime >= (audio.duration || 0) - 0.15) {
                audio.currentTime = 0;
            }
        } else {
            if (Array.isArray(contextList) && contextList.length) {
                queueList = uniqueTracks(contextList);
                if (!queueList.some(t => t.id === track.id)) {
                    queueList.unshift(track);
                }
            } else if (!queueList.some(t => t.id === track.id)) {
                queueList = [track, ...queueList];
            }

            currentTrack = track;
            playRequestToken += 1;
            audio.pause();
            audio.currentTime = 0;
            audio.src = track.url;
            audio.load();
            $("currentTime").textContent = "0:00";
            $("duration").textContent = "0:30";
            $("seek").value = "0";
            $("fsCurrentTime").textContent = "0:00";
            $("fsDuration").textContent = "0:30";
            $("fsSeek").value = "0";

            recent = [track, ...recent.filter(item => item.id !== track.id)].slice(0, 25);
            saveAll();
            renderRecent();
            renderQueue();
        }

        updatePlayerUI();
        const token = ++playRequestToken;

        try {
            const playPromise = audio.play();
            if (playPromise !== undefined) {
                await playPromise;
            }
            if (token !== playRequestToken) return;
            updatePlayerUI();
        } catch {
            if (token !== playRequestToken) return;
            updatePlayerUI();
            showToast("Unable to play preview right now. Try another track.");
        }
    }

    function togglePlayPause() {
        if (!currentTrack) {
            const candidate = uniqueTracks([
                ...(homeData.featured || []),
                ...(homeData.trending || []),
            ])[0];
            if (candidate) {
                playTrack(candidate, homeData.featured || homeData.trending);
            } else {
                showToast("Pick a song first to start playback");
            }
            return;
        }

        if (audio.paused) {
            playTrack(currentTrack, queueList);
        } else {
            audio.pause();
        }
    }

    function getNextTrackIndex() {
        if (!queueList.length) return -1;
        const idx = queueList.findIndex(t => t.id === currentTrack?.id);
        if (shuffleEnabled && queueList.length > 1) {
            let nextIdx = idx;
            for (let tries = 0; tries < 8 && nextIdx === idx; tries++) {
                nextIdx = Math.floor(Math.random() * queueList.length);
            }
            return nextIdx;
        }
        if (idx < 0) return 0;
        return (idx + 1) % queueList.length;
    }

    function nextTrack(fromAutoplay = false) {
        if (!queueList.length) {
            showToast("Queue is empty");
            return;
        }
        const nextIdx = getNextTrackIndex();
        if (nextIdx >= 0 && queueList[nextIdx]) {
            playTrack(queueList[nextIdx], queueList);
            if (fromAutoplay) {
                showToast(`Autoplaying: ${queueList[nextIdx].title}`);
            }
        }
    }

    function previousTrack() {
        if (!queueList.length) return;
        if (audio.currentTime > 3) {
            audio.currentTime = 0;
            return;
        }
        const idx = queueList.findIndex(t => t.id === currentTrack?.id);
        const prevIdx = idx <= 0 ? queueList.length - 1 : idx - 1;
        if (queueList[prevIdx]) {
            playTrack(queueList[prevIdx], queueList);
        }
    }

    function seekToPercent(pct) {
        const val = Math.max(0, Math.min(100, Number(pct)));
        const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 30;
        audio.currentTime = (val / 100) * dur;
        $("currentTime").textContent = formatTime(audio.currentTime);
        $("fsCurrentTime").textContent = formatTime(audio.currentTime);
    }

    async function downloadPreview(track) {
        if (!track?.url) return;
        showToast("Preparing preview download...");
        try {
            const res = await fetch(`/api/download?url=${encodeURIComponent(track.url)}`);
            if (!res.ok) throw new Error("Download failed");
            const blob = await res.blob();
            const objUrl = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = objUrl;
            a.download = `${(track.title || "pulse-preview").slice(0, 40)}.m4a`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            setTimeout(() => URL.revokeObjectURL(objUrl), 1500);
            showToast("Preview download started");
        } catch {
            showToast("Preview download unavailable");
        }
    }

    /* QUEUE, RECENT & PLAYLISTS */
    function renderQueue() {
        const container = $("queueResults");
        if (!container) return;
        container.innerHTML = "";

        if (!queueList.length) {
            container.innerHTML = `<div class="empty">Your playback queue is empty. Play any track to populate the queue.</div>`;
            return;
        }

        queueList.forEach((track, i) => {
            const isCurr = currentTrack?.id === track.id;
            const row = document.createElement("div");
            row.className = "list-row";
            row.innerHTML = `
                <img src="${track.artwork || ""}" alt="${track.title}" loading="lazy">
                <div class="row-info">
                    <strong>${i + 1}. ${track.title} ${isCurr ? "· Active" : ""}</strong>
                    <small>${track.artist} · 30s Preview</small>
                </div>
            `;
            const actions = document.createElement("div");
            actions.className = "row-actions";

            const playBtn = document.createElement("button");
            playBtn.type = "button";
            playBtn.className = "pill-btn";
            playBtn.textContent = "▶ Play";
            playBtn.addEventListener("click", () => playTrack(track, queueList));

            const rmBtn = document.createElement("button");
            rmBtn.type = "button";
            rmBtn.className = "pill-btn danger";
            rmBtn.textContent = "Remove";
            rmBtn.addEventListener("click", () => {
                queueList = queueList.filter((_, idx) => idx !== i);
                saveAll();
                renderQueue();
            });

            actions.append(playBtn, rmBtn);
            row.appendChild(actions);
            container.appendChild(row);
        });
    }

    function renderRecent() {
        const container = $("recentResults");
        if (!container) return;
        container.innerHTML = "";

        if (!recent.length) {
            container.innerHTML = `<div class="empty">No recently played previews yet.</div>`;
            return;
        }

        recent.forEach(track => {
            const row = document.createElement("div");
            row.className = "list-row";
            row.innerHTML = `
                <img src="${track.artwork || ""}" alt="${track.title}" loading="lazy">
                <div class="row-info">
                    <strong>${track.title}</strong>
                    <small>${track.artist} · 30s Preview</small>
                </div>
            `;
            const actions = document.createElement("div");
            actions.className = "row-actions";

            const playBtn = document.createElement("button");
            playBtn.type = "button";
            playBtn.className = "pill-btn";
            playBtn.textContent = "▶ Play";
            playBtn.addEventListener("click", () => playTrack(track, recent));

            const plBtn = document.createElement("button");
            plBtn.type = "button";
            plBtn.className = "pill-btn";
            plBtn.textContent = "+ Playlist";
            plBtn.addEventListener("click", () => addTrackToPlaylist(track));

            actions.append(playBtn, plBtn);
            row.appendChild(actions);
            container.appendChild(row);
        });
    }

    function createPlaylist() {
        const raw = prompt("Enter a name for your new playlist:");
        if (!raw || !raw.trim()) return;
        const name = raw.trim().slice(0, 60);
        playlists.unshift({
            id: `pl_${Date.now()}`,
            name,
            tracks: [],
        });
        saveAll();
        renderPlaylists();
        showToast(`Created playlist "${name}"`);
    }

    function renamePlaylist(playlistId) {
        const pl = playlists.find(p => p.id === playlistId);
        if (!pl) return;
        const raw = prompt("Rename playlist:", pl.name);
        if (!raw || !raw.trim()) return;
        pl.name = raw.trim().slice(0, 60);
        saveAll();
        openPlaylistDetail(playlistId);
        showToast("Playlist renamed");
    }

    function deletePlaylist(playlistId) {
        const pl = playlists.find(p => p.id === playlistId);
        if (!pl) return;
        if (!confirm(`Delete playlist "${pl.name}"? This action cannot be undone.`)) return;
        playlists = playlists.filter(p => p.id !== playlistId);
        saveAll();
        renderPlaylists();
        showToast(`Deleted "${pl.name}"`);
    }

    function addTrackToPlaylist(track) {
        if (!playlists.length) {
            showToast("Create a playlist first in the Playlists tab");
            showPage("playlists");
            return;
        }
        const menu = playlists.map((p, idx) => `${idx + 1}. ${p.name} (${p.tracks.length})`).join("\n");
        const picked = Number(prompt(`Choose a playlist number:\n${menu}`));
        if (!picked || picked < 1 || picked > playlists.length) return;
        const target = playlists[picked - 1];
        if (target.tracks.some(t => t.id === track.id)) {
            showToast(`"${track.title}" is already in "${target.name}"`);
            return;
        }
        target.tracks.push(track);
        saveAll();
        showToast(`Added "${track.title}" to "${target.name}"`);
    }

    function removeTrackFromPlaylist(playlistId, trackId) {
        const pl = playlists.find(p => p.id === playlistId);
        if (!pl) return;
        pl.tracks = pl.tracks.filter(t => t.id !== trackId);
        saveAll();
        openPlaylistDetail(playlistId);
        showToast("Removed track from playlist");
    }

    function openPlaylistDetail(playlistId) {
        const pl = playlists.find(p => p.id === playlistId);
        const container = $("playlistResults");
        if (!pl || !container) return;

        container.innerHTML = "";
        const header = document.createElement("div");
        header.className = "list-row";
        header.style.background = "var(--panel2)";
        header.innerHTML = `
            <div class="row-info">
                <strong>${pl.name}</strong>
                <small>${pl.tracks.length} track${pl.tracks.length === 1 ? "" : "s"}</small>
            </div>
        `;

        const btns = document.createElement("div");
        btns.className = "row-actions";

        const playAllBtn = document.createElement("button");
        playAllBtn.type = "button";
        playAllBtn.className = "pill-btn";
        playAllBtn.textContent = "▶ Play All";
        playAllBtn.addEventListener("click", () => {
            if (pl.tracks.length) playTrack(pl.tracks[0], pl.tracks);
            else showToast("This playlist has no tracks yet");
        });

        const renameBtn = document.createElement("button");
        renameBtn.type = "button";
        renameBtn.className = "pill-btn";
        renameBtn.textContent = "Rename";
        renameBtn.addEventListener("click", () => renamePlaylist(pl.id));

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "pill-btn danger";
        delBtn.textContent = "Delete";
        delBtn.addEventListener("click", () => deletePlaylist(pl.id));

        const backBtn = document.createElement("button");
        backBtn.type = "button";
        backBtn.className = "pill-btn";
        backBtn.textContent = "← All Playlists";
        backBtn.addEventListener("click", renderPlaylists);

        btns.append(playAllBtn, renameBtn, delBtn, backBtn);
        header.appendChild(btns);
        container.appendChild(header);

        if (!pl.tracks.length) {
            const empty = document.createElement("div");
            empty.className = "empty";
            empty.textContent = "No tracks in this playlist yet. Use the + button on any song card to add tracks.";
            container.appendChild(empty);
            return;
        }

        pl.tracks.forEach(track => {
            const row = document.createElement("div");
            row.className = "list-row";
            row.innerHTML = `
                <img src="${track.artwork || ""}" alt="${track.title}" loading="lazy">
                <div class="row-info">
                    <strong>${track.title}</strong>
                    <small>${track.artist} · 30s Preview</small>
                </div>
            `;
            const rowAct = document.createElement("div");
            rowAct.className = "row-actions";

            const pBtn = document.createElement("button");
            pBtn.type = "button";
            pBtn.className = "pill-btn";
            pBtn.textContent = "▶ Play";
            pBtn.addEventListener("click", () => playTrack(track, pl.tracks));

            const rBtn = document.createElement("button");
            rBtn.type = "button";
            rBtn.className = "pill-btn danger";
            rBtn.textContent = "Remove";
            rBtn.addEventListener("click", () => removeTrackFromPlaylist(pl.id, track.id));

            rowAct.append(pBtn, rBtn);
            row.appendChild(rowAct);
            container.appendChild(row);
        });
    }

    function renderPlaylists() {
        const container = $("playlistResults");
        if (!container) return;
        container.innerHTML = "";

        if (!playlists.length) {
            container.innerHTML = `<div class="empty">No playlists yet. Click "+ Create Playlist" to build your own collection.</div>`;
            return;
        }

        playlists.forEach(pl => {
            const row = document.createElement("div");
            row.className = "list-row";
            row.innerHTML = `
                <div style="width:46px;height:46px;border-radius:10px;background:linear-gradient(135deg,rgba(251,113,133,0.2),rgba(167,139,250,0.2));display:grid;place-items:center;font-size:20px;flex-shrink:0">♫</div>
                <div class="row-info">
                    <strong>${pl.name}</strong>
                    <small>${pl.tracks.length} track${pl.tracks.length === 1 ? "" : "s"}</small>
                </div>
            `;
            const actions = document.createElement("div");
            actions.className = "row-actions";

            const openBtn = document.createElement("button");
            openBtn.type = "button";
            openBtn.className = "pill-btn";
            openBtn.textContent = "Open";
            openBtn.addEventListener("click", () => openPlaylistDetail(pl.id));

            const renameBtn = document.createElement("button");
            renameBtn.type = "button";
            renameBtn.className = "pill-btn";
            renameBtn.textContent = "Rename";
            renameBtn.addEventListener("click", () => renamePlaylist(pl.id));

            const delBtn = document.createElement("button");
            delBtn.type = "button";
            delBtn.className = "pill-btn danger";
            delBtn.textContent = "Delete";
            delBtn.addEventListener("click", () => deletePlaylist(pl.id));

            actions.append(openBtn, renameBtn, delBtn);
            row.appendChild(actions);
            container.appendChild(row);
        });
    }

    /* NAVIGATION & DISCOVERY */
    const PAGES = ["home", "discover", "search", "queue", "favorites", "recent", "playlists", "settings"];

    function showPage(pageName) {
        const target = PAGES.includes(pageName) ? pageName : "home";
        PAGES.forEach(p => {
            const sec = $(`${p}Page`);
            if (sec) sec.classList.toggle("hidden", p !== target);
        });

        document.querySelectorAll(".nav-item").forEach(btn => {
            btn.classList.toggle("active", btn.dataset.page === target);
        });

        if (target === "favorites") {
            renderCards("favoriteResults", favorites, { emptyText: "No favorite tracks yet. Click ♡ on any track." });
        } else if (target === "recent") {
            renderRecent();
        } else if (target === "playlists") {
            renderPlaylists();
        } else if (target === "queue") {
            renderQueue();
        } else if (target === "settings") {
            syncSettingsUI();
        }

        window.scrollTo({ top: 0, behavior: settings.animations ? "smooth" : "auto" });
    }

    const DISCOVER_TOPICS = [
        "Trending music hits 2026",
        "Hindi romantic songs",
        "Hindi lo fi chill",
        "Punjabi hits",
        "Bollywood top songs",
        "Relaxing ambient calm music",
        "Workout high energy beats",
        "Arijit Singh hits",
        "Atif Aslam hits",
        "Shreya Ghoshal melodies",
        "Acoustic indie chill",
        "Classic Hindi retro",
    ];

    async function openDiscoverTerm(term) {
        showPage("discover");
        $("discoverTitle").textContent = term;
        $("discoverCount").textContent = "Loading...";
        renderSkeletons("discoverResults", 8);

        document.querySelectorAll("#discoverCategories .category").forEach(btn => {
            btn.classList.toggle("active", btn.dataset.term === term);
        });

        try {
            const res = await fetch(`/api/search?q=${encodeURIComponent(term)}&limit=24`);
            if (!res.ok) throw new Error("Failed");
            const data = await res.json();
            const tracks = uniqueTracks(data.tracks || []);
            $("discoverCount").textContent = `${tracks.length} preview tracks`;
            renderCards("discoverResults", tracks, { emptyText: `No tracks found for "${term}".` });
        } catch {
            $("discoverCount").textContent = "";
            renderCards("discoverResults", [], { emptyText: "Could not load this category right now." });
        }
    }

    async function performSearch(queryText) {
        const q = (queryText || "").trim();
        if (!q) {
            showToast("Type a song, artist, or album to search");
            return;
        }
        showPage("search");
        $("searchDescription").textContent = `Searching for "${q}"...`;
        renderSkeletons("searchResults", 8);

        try {
            const res = await fetch(`/api/search?q=${encodeURIComponent(q)}&limit=30`);
            if (!res.ok) throw new Error("Search failed");
            const data = await res.json();
            const tracks = uniqueTracks(data.tracks || []);
            $("searchDescription").textContent = `${tracks.length} preview result${tracks.length === 1 ? "" : "s"} for "${q}"`;
            renderCards("searchResults", tracks, { emptyText: `No matches found for "${q}". Try another artist or song.` });
        } catch {
            $("searchDescription").textContent = "";
            renderCards("searchResults", [], { emptyText: "Search failed. Please try again." });
        }
    }

    async function loadDashboard() {
        const homeSections = ["featured", "trending", "romantic", "lofi", "punjabi", "bollywood", "relaxing", "workout"];
        homeSections.forEach(id => renderSkeletons(id, 6));

        try {
            const res = await fetch("/api/home");
            if (!res.ok) throw new Error("Dashboard failed");
            homeData = await res.json();

            homeSections.forEach(key => {
                renderCards(key, homeData[key] || [], { emptyText: "No tracks available in this section right now." });
            });
            renderPopularArtists();
            syncCardStates();
        } catch {
            homeSections.forEach(id => {
                renderCards(id, [], { emptyText: "Unable to load music right now. Please refresh the page." });
            });
            showToast("Could not connect to music discovery service");
        }
    }

    /* SETTINGS & DEVELOPER MODAL */
    function applySettings() {
        document.documentElement.setAttribute("data-theme", settings.theme || "midnight");
        document.documentElement.setAttribute("data-animations", settings.animations ? "on" : "off");
        const vol = Math.max(0, Math.min(1, Number(settings.defaultVolume ?? 0.8)));
        audio.volume = vol;
        $("volume").value = String(vol);
        $("defaultVolumeRange").value = String(vol);
        $("defaultVolumeLabel").textContent = `${Math.round(vol * 100)}%`;
        updatePlayerUI();
    }

    function syncSettingsUI() {
        $("autoplayToggle").classList.toggle("on", Boolean(settings.autoplay));
        $("autoplayToggle").setAttribute("aria-checked", String(Boolean(settings.autoplay)));
        $("animationsToggle").classList.toggle("on", Boolean(settings.animations));
        $("animationsToggle").setAttribute("aria-checked", String(Boolean(settings.animations)));
        $("themeSelect").value = settings.theme || "midnight";
        $("defaultVolumeRange").value = String(settings.defaultVolume ?? 0.8);
        $("defaultVolumeLabel").textContent = `${Math.round((settings.defaultVolume ?? 0.8) * 100)}%`;
    }

    function openDevModal() {
        $("devModal").classList.remove("hidden");
    }

    function closeDevModal() {
        $("devModal").classList.add("hidden");
    }

    function openFullscreenPlayer() {
        if (!currentTrack) {
            showToast("Play a track first to open full-screen view");
            return;
        }
        updatePlayerUI();
        $("fullscreenPlayer").classList.remove("hidden");
    }

    function closeFullscreenPlayer() {
        $("fullscreenPlayer").classList.add("hidden");
    }

    function bindEvents() {
        document.querySelectorAll(".nav-item[data-page]").forEach(btn => {
            btn.addEventListener("click", () => showPage(btn.dataset.page));
        });

        document.querySelectorAll("[data-open-term]").forEach(btn => {
            btn.addEventListener("click", () => openDiscoverTerm(btn.dataset.openTerm));
        });

        $("heroExploreBtn").addEventListener("click", () => openDiscoverTerm("Trending music hits 2026"));
        $("heroPlayFeaturedBtn").addEventListener("click", () => {
            const first = uniqueTracks(homeData.featured || homeData.trending || [])[0];
            if (first) playTrack(first, homeData.featured || homeData.trending);
            else showToast("Featured tracks are still loading");
        });

        document.querySelectorAll("#moodCategories .category").forEach(btn => {
            btn.addEventListener("click", () => {
                document.querySelectorAll("#moodCategories .category").forEach(c => c.classList.remove("active"));
                btn.classList.add("active");
                openDiscoverTerm(btn.dataset.term);
            });
        });

        const discCats = $("discoverCategories");
        DISCOVER_TOPICS.forEach((topic, idx) => {
            const b = document.createElement("button");
            b.type = "button";
            b.className = `category${idx === 0 ? " active" : ""}`;
            b.dataset.term = topic;
            b.textContent = topic;
            b.addEventListener("click", () => openDiscoverTerm(topic));
            discCats.appendChild(b);
        });

        $("searchForm").addEventListener("submit", e => {
            e.preventDefault();
            performSearch($("query").value);
        });

        $("clearSearchBtn").addEventListener("click", () => {
            $("query").value = "";
            $("query").focus();
        });

        // Player controls
        $("play").addEventListener("click", togglePlayPause);
        $("fsPlay").addEventListener("click", togglePlayPause);
        $("next").addEventListener("click", () => nextTrack(false));
        $("fsNext").addEventListener("click", () => nextTrack(false));
        $("previous").addEventListener("click", previousTrack);
        $("fsPrevious").addEventListener("click", previousTrack);

        const toggleShuffle = () => {
            shuffleEnabled = !shuffleEnabled;
            $("shuffle").classList.toggle("selected", shuffleEnabled);
            $("fsShuffle").classList.toggle("selected", shuffleEnabled);
            showToast(shuffleEnabled ? "Shuffle enabled" : "Shuffle disabled");
        };
        $("shuffle").addEventListener("click", toggleShuffle);
        $("fsShuffle").addEventListener("click", toggleShuffle);

        const toggleRepeat = () => {
            repeatEnabled = !repeatEnabled;
            audio.loop = repeatEnabled;
            $("repeat").classList.toggle("selected", repeatEnabled);
            $("fsRepeat").classList.toggle("selected", repeatEnabled);
            showToast(repeatEnabled ? "Repeat current preview enabled" : "Repeat disabled");
        };
        $("repeat").addEventListener("click", toggleRepeat);
        $("fsRepeat").addEventListener("click", toggleRepeat);

        $("nowFavorite").addEventListener("click", () => {
            if (currentTrack) toggleFavorite(currentTrack);
        });

        $("mute").addEventListener("click", () => {
            audio.muted = !audio.muted;
            $("mute").textContent = audio.muted ? "🔇" : "🔊";
        });

        $("volume").addEventListener("input", e => {
            const v = Number(e.target.value);
            audio.volume = v;
            audio.muted = v === 0;
            $("mute").textContent = audio.muted ? "🔇" : "🔊";
        });

        const onSeekStart = () => { isSeeking = true; };
        const onSeekMove = e => {
            const pct = Number(e.target.value);
            $("seek").value = String(pct);
            $("fsSeek").value = String(pct);
            const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 30;
            const previewSec = (pct / 100) * dur;
            $("currentTime").textContent = formatTime(previewSec);
            $("fsCurrentTime").textContent = formatTime(previewSec);
        };
        const onSeekCommit = e => {
            seekToPercent(e.target.value);
            isSeeking = false;
        };

        ["seek", "fsSeek"].forEach(id => {
            const el = $(id);
            el.addEventListener("pointerdown", onSeekStart);
            el.addEventListener("input", onSeekMove);
            el.addEventListener("change", onSeekCommit);
        });

        $("openFullscreenBtn").addEventListener("click", openFullscreenPlayer);
        $("closeFullscreenBtn").addEventListener("click", closeFullscreenPlayer);

        // Audio events
        audio.addEventListener("loadedmetadata", () => {
            const durText = formatTime(audio.duration);
            $("duration").textContent = durText;
            $("fsDuration").textContent = durText;
        });

        audio.addEventListener("timeupdate", () => {
            if (isSeeking) return;
            const curText = formatTime(audio.currentTime);
            const durText = Number.isFinite(audio.duration) && audio.duration > 0 ? formatTime(audio.duration) : "0:30";
            $("currentTime").textContent = curText;
            $("duration").textContent = durText;
            $("fsCurrentTime").textContent = curText;
            $("fsDuration").textContent = durText;

            const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 30;
            const pct = Math.min(100, Math.max(0, (audio.currentTime / dur) * 100));
            $("seek").value = String(pct);
            $("fsSeek").value = String(pct);
        });

        audio.addEventListener("play", updatePlayerUI);
        audio.addEventListener("pause", updatePlayerUI);

        audio.addEventListener("ended", () => {
            if (repeatEnabled) {
                audio.currentTime = 0;
                audio.play().catch(() => {});
                return;
            }
            if (settings.autoplay) {
                nextTrack(true);
            } else {
                audio.pause();
                updatePlayerUI();
                showToast("30s preview ended — Autoplay is off so tracks don't skip unexpectedly.");
            }
        });

        audio.addEventListener("error", () => {
            updatePlayerUI();
            if (currentTrack) {
                showToast("Audio stream error or preview unavailable");
            }
        });

        // Queue, Recent, Playlist buttons
        $("clearQueueBtn").addEventListener("click", () => {
            if (!queueList.length) return;
            if (!confirm("Clear the playback queue?")) return;
            queueList = [];
            saveAll();
            renderQueue();
            showToast("Queue cleared");
        });

        $("clearRecentBtn").addEventListener("click", () => {
            if (!recent.length) return;
            if (!confirm("Clear your recently played history?")) return;
            recent = [];
            saveAll();
            renderRecent();
            showToast("Recently played history cleared");
        });

        $("createPlaylistBtn").addEventListener("click", createPlaylist);

        // Settings controls
        $("autoplayToggle").addEventListener("click", () => {
            settings.autoplay = !settings.autoplay;
            saveAll();
            syncSettingsUI();
            updatePlayerUI();
            showToast(settings.autoplay ? "Autoplay enabled" : "Autoplay disabled");
        });

        $("animationsToggle").addEventListener("click", () => {
            settings.animations = !settings.animations;
            saveAll();
            applySettings();
            syncSettingsUI();
            showToast(settings.animations ? "Animations enabled" : "Animations reduced/off");
        });

        $("themeSelect").addEventListener("change", e => {
            settings.theme = e.target.value;
            saveAll();
            applySettings();
            showToast(`Theme switched to ${e.target.options[e.target.selectedIndex].text}`);
        });

        $("defaultVolumeRange").addEventListener("input", e => {
            settings.defaultVolume = Number(e.target.value);
            saveAll();
            applySettings();
        });

        $("resetSettingsBtn").addEventListener("click", () => {
            if (!confirm("Reset Pulse Vibe settings to defaults?")) return;
            settings = { ...DEFAULT_SETTINGS };
            saveAll();
            applySettings();
            syncSettingsUI();
            showToast("Settings reset to defaults");
        });

        // Developer modal
        $("openDevSidebarBtn").addEventListener("click", openDevModal);
        $("openDevTopBtn").addEventListener("click", openDevModal);
        $("openDevSettingsBtn").addEventListener("click", openDevModal);
        $("closeDevModalBtn").addEventListener("click", closeDevModal);
        $("devModal").addEventListener("click", e => {
            if (e.target === $("devModal")) closeDevModal();
        });

        // Keyboard shortcuts
        document.addEventListener("keydown", e => {
            if (e.key === "Escape") {
                if (!$("devModal").classList.contains("hidden")) closeDevModal();
                else if (!$("fullscreenPlayer").classList.contains("hidden")) closeFullscreenPlayer();
                return;
            }
            const tag = (e.target && e.target.tagName) || "";
            if (["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;

            if (e.code === "Space") {
                e.preventDefault();
                togglePlayPause();
            } else if (e.key === "m" || e.key === "M") {
                audio.muted = !audio.muted;
                $("mute").textContent = audio.muted ? "🔇" : "🔊";
            } else if (e.key === "ArrowRight") {
                if (Number.isFinite(audio.duration)) audio.currentTime = Math.min(audio.duration, audio.currentTime + 5);
            } else if (e.key === "ArrowLeft") {
                audio.currentTime = Math.max(0, audio.currentTime - 5);
            }
        });
    }

    function initGreeting() {
        const hr = new Date().getHours();
        const label = hr < 12 ? "Good morning" : hr < 17 ? "Good afternoon" : "Good evening";
        $("greeting").textContent = `${label} 👋`;
    }

    initGreeting();
    applySettings();
    syncSettingsUI();
    updateBadges();
    bindEvents();
    renderRecent();
    renderPlaylists();
    renderQueue();
    loadDashboard();
})();
</script>
</body>
</html>
"""
