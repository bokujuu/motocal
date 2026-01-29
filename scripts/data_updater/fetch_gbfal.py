# -*- coding: utf-8 -*-
"""
Fetch weapon/character image URL from GBFAL. Cache result; on failure use cache (escape).
"""

from __future__ import annotations

import re
import urllib.error
import urllib.request

from . import config
from .cache_io import cache_is_fresh, load_cache, save_cache


def _fetch_url(url: str) -> bytes:
    req = urllib.request.Request(url, headers=config.REQUEST_HEADERS)
    with urllib.request.urlopen(req, timeout=config.REQUEST_TIMEOUT) as resp:
        return resp.read()


def _extract_image_urls_from_html(html: bytes, asset_id: str) -> list:
    """Find img src or a href that look like image URLs containing asset_id. Return absolute URLs only."""
    text = html.decode("utf-8", errors="replace")
    id_clean = re.escape(asset_id.replace(".png", ""))
    pattern = re.compile(
        r'(?:src|href)=["\']([^"\']*\.png[^"\']*)["\']',
        re.IGNORECASE
    )
    base = config.GBFAL_BASE_URL.rstrip("/")
    urls = []
    for m in pattern.finditer(text):
        u = m.group(1).strip()
        if not u or "icon.png" in u or "logo" in u.lower():
            continue
        if u.startswith("//"):
            u = "https:" + u
        elif u.startswith("/"):
            u = base + u
        elif not u.startswith("http"):
            u = base + "/" + u
        if not u.startswith("http"):
            continue
        if id_clean in u or (asset_id and asset_id.replace(".png", "") in u):
            urls.append(u)
    return urls


def get_weapon_image_url(weapon_id: str, use_cache_on_failure: bool = True):
    """
    Resolve weapon image URL from GBFAL. weapon_id is filename without path (e.g. 1040311800.png).
    On GBFAL failure: if use_cache_on_failure, return cached URL if fresh; else None (caller uses wiki).
    """
    aid = weapon_id.replace(".png", "") if weapon_id.endswith(".png") else weapon_id
    kind = "weapons"
    try:
        url = config.GBFAL_WEAPON_PAGE.format(weapon_id=aid)
        html = _fetch_url(url)
        urls = _extract_image_urls_from_html(html, aid)
        if urls:
            chosen = urls[0]
            if chosen.startswith("http"):
                cache, _ = load_cache(kind)
                if cache is None:
                    cache = {}
                cache[aid] = chosen
                save_cache(kind, cache)
                return chosen
        # No URL found on page; try heuristic (GBFAL may host under /assets/ or similar)
        heuristic = "{}/assets/weapon/b/{}.png".format(
            config.GBFAL_BASE_URL.rstrip("/"), weapon_id if weapon_id.endswith(".png") else weapon_id + ".png"
        )
        try:
            _fetch_url(heuristic)
            cache, _ = load_cache(kind)
            if cache is None:
                cache = {}
            cache[aid] = heuristic
            save_cache(kind, cache)
            return heuristic
        except (urllib.error.HTTPError, urllib.error.URLError, OSError):
            pass
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        pass

    if use_cache_on_failure:
        cache, fetched_at = load_cache(kind)
        if cache_is_fresh(fetched_at) and cache and aid in cache:
            cached_url = cache[aid]
            if cached_url and isinstance(cached_url, str) and cached_url.startswith("http"):
                return cached_url
    return None


def get_chara_image_url(chara_id: str, use_cache_on_failure: bool = True):
    """
    Resolve character image URL from GBFAL. chara_id is filename (e.g. 3040030000_03.png).
    Same escape logic as get_weapon_image_url.
    """
    aid = chara_id.replace(".png", "") if chara_id.endswith(".png") else chara_id
    kind = "charas"
    try:
        url = config.GBFAL_CHARA_PAGE.format(chara_id=aid)
        html = _fetch_url(url)
        urls = _extract_image_urls_from_html(html, aid)
        if urls:
            chosen = urls[0]
            if chosen.startswith("http"):
                cache, _ = load_cache(kind)
                if cache is None:
                    cache = {}
                cache[aid] = chosen
                save_cache(kind, cache)
                return chosen
        heuristic = "{}/assets/npc/b/{}".format(
            config.GBFAL_BASE_URL.rstrip("/"),
            chara_id if chara_id.endswith(".png") else chara_id + ".png"
        )
        try:
            _fetch_url(heuristic)
            cache, _ = load_cache(kind)
            if cache is None:
                cache = {}
            cache[aid] = heuristic
            save_cache(kind, cache)
            return heuristic
        except (urllib.error.HTTPError, urllib.error.URLError, OSError):
            pass
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        pass

    if use_cache_on_failure:
        cache, fetched_at = load_cache(kind)
        if cache_is_fresh(fetched_at) and cache and aid in cache:
            cached_url = cache[aid]
            if cached_url and cached_url.startswith("http"):
                return cached_url
    return None


def prefetch_gbfal_ids_weapons(ids: list) -> dict:
    """Prefetch GBFAL URLs for weapon IDs; return id -> url (or None). Updates cache."""
    result = {}
    for wid in ids:
        result[wid] = get_weapon_image_url(wid, use_cache_on_failure=True)
    return result


def prefetch_gbfal_ids_charas(ids: list) -> dict:
    """Prefetch GBFAL URLs for character image IDs; return id -> url (or None)."""
    result = {}
    for cid in ids:
        result[cid] = get_chara_image_url(cid, use_cache_on_failure=True)
    return result
