# -*- coding: utf-8 -*-
"""
Download images: GBFAL first, then wiki fallback. Save to imgs/ and charaimgs/.
"""

from __future__ import annotations

import os
import shutil
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import config
from .fetch_gbfal import get_chara_image_url, get_weapon_image_url
from .fetch_wiki import wiki_attach_url_for_filename


def _download_url_to_path(url: str, path: str) -> bool:
    try:
        req = urllib.request.Request(url, headers=config.REQUEST_HEADERS)
        with urllib.request.urlopen(req, timeout=config.REQUEST_TIMEOUT) as resp:
            with open(path, "wb") as f:
                shutil.copyfileobj(resp, f)
        return True
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return False


def download_weapon_image(weapon_id: str, force: bool = False) -> dict:
    """
    Download weapon image: try GBFAL, then wiki. weapon_id is filename (e.g. 1040311800.png).
    Returns {"source": "gbfal"|"wiki"|"none", "path": local path, "ok": bool}.
    """
    path = os.path.join(config.IMGS_DIR, weapon_id)
    if not force and os.path.isfile(path):
        return {"source": "existing", "path": path, "ok": True}
    os.makedirs(config.IMGS_DIR, exist_ok=True)
    url = get_weapon_image_url(weapon_id, use_cache_on_failure=True)
    if url and _download_url_to_path(url, path):
        return {"source": "gbfal", "path": path, "ok": True}
    wiki_url = wiki_attach_url_for_filename(weapon_id)
    if _download_url_to_path(wiki_url, path):
        return {"source": "wiki", "path": path, "ok": True}
    return {"source": "none", "path": path, "ok": False}


def download_chara_image(chara_id: str, force: bool = False) -> dict:
    """Download chara image: GBFAL then wiki. Returns same shape as download_weapon_image."""
    path = os.path.join(config.CHARAIMGS_DIR, chara_id)
    if not force and os.path.isfile(path):
        return {"source": "existing", "path": path, "ok": True}
    os.makedirs(config.CHARAIMGS_DIR, exist_ok=True)
    url = get_chara_image_url(chara_id, use_cache_on_failure=True)
    if url and url.startswith("http") and _download_url_to_path(url, path):
        return {"source": "gbfal", "path": path, "ok": True}
    wiki_url = wiki_attach_url_for_filename(chara_id)
    if _download_url_to_path(wiki_url, path):
        return {"source": "wiki", "path": path, "ok": True}
    return {"source": "none", "path": path, "ok": False}


def collect_weapon_ids(arm_data: dict) -> list:
    """Collect unique image filenames from armData (./imgs/<id>.png -> id)."""
    seen = set()
    ids = []
    for entry in (arm_data or {}).values():
        url = entry.get("imageURL", "")
        if not url or not url.startswith("./imgs/"):
            continue
        fid = url.replace("./imgs/", "").strip()
        if fid and fid not in seen:
            seen.add(fid)
            ids.append(fid)
    return ids


def collect_chara_ids(chara_data: dict) -> list:
    """Collect unique image filenames from charaData."""
    seen = set()
    ids = []
    for entry in (chara_data or {}).values():
        url = entry.get("imageURL", "")
        if not url or not url.startswith("./charaimgs/"):
            continue
        fid = url.replace("./charaimgs/", "").strip()
        if fid and fid not in seen:
            seen.add(fid)
            ids.append(fid)
    return ids


def run_downloads(
    arm_data: dict,
    chara_data: dict,
    force: bool = False,
    limit_arm=None,
    limit_chara=None,
    max_workers: int = 8,
) -> dict:
    """
    Download weapon and chara images (GBFAL first, then wiki). Optional limit for testing.
    Returns stats for report.
    """
    weapon_ids = collect_weapon_ids(arm_data)
    chara_ids = collect_chara_ids(chara_data)
    if limit_arm is not None and limit_arm > 0:
        weapon_ids = weapon_ids[: limit_arm]
    if limit_chara is not None and limit_chara > 0:
        chara_ids = chara_ids[: limit_chara]
    arm_stats = {"gbfal": 0, "wiki": 0, "existing": 0, "failed": 0}
    chara_stats = {"gbfal": 0, "wiki": 0, "existing": 0, "failed": 0}

    def do_arm(wid):
        return download_weapon_image(wid, force=force)

    def do_chara(cid):
        return download_chara_image(cid, force=force)

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        for future in as_completed([ex.submit(do_arm, wid) for wid in weapon_ids]):
            r = future.result()
            if r["ok"]:
                arm_stats[r["source"]] = arm_stats.get(r["source"], 0) + 1
            else:
                arm_stats["failed"] = arm_stats.get("failed", 0) + 1
        for future in as_completed([ex.submit(do_chara, cid) for cid in chara_ids]):
            r = future.result()
            if r["ok"]:
                chara_stats[r["source"]] = chara_stats.get(r["source"], 0) + 1
            else:
                chara_stats["failed"] = chara_stats.get("failed", 0) + 1

    return {"arm": arm_stats, "chara": chara_stats}
