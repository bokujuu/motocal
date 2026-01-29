# -*- coding: utf-8 -*-
"""
Update JSON: read existing armData.json / charaData.json, merge updates (e.g. imageURL only),
preserve keys (ja names). Output diff for report (adds, changes, unchanged).
"""

from __future__ import annotations

import json
import os

from . import config
from .normalize import ensure_arm_image_url, ensure_chara_image_url


def load_json(path: str) -> dict:
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def update_arm_json(arm_data: dict, image_id_to_url: dict) -> tuple:
    """
    Update armData in-place: for each entry, if image_id has a new URL we don't change
    imageURL (we keep ./imgs/<id>.png and download to that path). So this function
    only ensures imageURL format and returns diff stats.
    image_id_to_url: optional map filename -> remote URL (for report only; download uses it).
    Returns (updated_arm_data, diff_stats) where diff_stats = { "unchanged": n, "url_updated": n }.
    """
    stats = {"unchanged": 0, "url_updated": 0}
    for key, entry in arm_data.items():
        entry = ensure_arm_image_url(entry)
        arm_data[key] = entry
        fid = entry.get("imageURL", "").replace("./imgs/", "")
        if fid and image_id_to_url.get(fid):
            stats["url_updated"] += 1
        else:
            stats["unchanged"] += 1
    return arm_data, stats


def update_chara_json(chara_data: dict, image_id_to_url: dict) -> tuple:
    """Same as update_arm_json but for charaData and ./charaimgs/."""
    stats = {"unchanged": 0, "url_updated": 0}
    for key, entry in chara_data.items():
        entry = ensure_chara_image_url(entry)
        chara_data[key] = entry
        fid = entry.get("imageURL", "").replace("./charaimgs/", "")
        if fid and image_id_to_url.get(fid):
            stats["url_updated"] += 1
        else:
            stats["unchanged"] += 1
    return chara_data, stats


def run_update(arm_image_urls: dict, chara_image_urls: dict) -> dict:
    """
    Load existing JSON, optionally merge (we only ensure imageURL format here;
    actual image download is in download_images). Return stats for report.
    """
    arm_data = load_json(config.ARM_JSON_PATH)
    chara_data = load_json(config.CHARA_JSON_PATH)
    arm_data, arm_stats = update_arm_json(arm_data, arm_image_urls)
    chara_data, chara_stats = update_chara_json(chara_data, chara_image_urls)
    save_json(config.ARM_JSON_PATH, arm_data)
    save_json(config.CHARA_JSON_PATH, chara_data)
    return {
        "arm": arm_stats,
        "chara": chara_stats,
        "arm_count": len(arm_data),
        "chara_count": len(chara_data),
    }
