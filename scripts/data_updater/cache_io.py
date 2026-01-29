# -*- coding: utf-8 -*-
"""Cache read/write for GBFAL metadata. Used when GBFAL is down."""

import json
import os
import time

from . import config


def _cache_path(kind: str) -> str:
    os.makedirs(config.CACHE_DIR, exist_ok=True)
    return os.path.join(config.CACHE_DIR, "gbfal_{}.json".format(kind))


def load_cache(kind: str):
    """Load cache for weapons or charas. Returns (data_dict, fetched_at) or (None, None)."""
    path = _cache_path(kind)
    if not os.path.isfile(path):
        return None, None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        fetched_at = data.get("_fetched_at")
        payload = {k: v for k, v in data.items() if not k.startswith("_")}
        return payload, fetched_at
    except (json.JSONDecodeError, IOError):
        return None, None


def save_cache(kind: str, data: dict) -> None:
    """Save cache with current timestamp."""
    path = _cache_path(kind)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = dict(data)
    out["_fetched_at"] = time.time()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)


def cache_is_fresh(fetched_at) -> bool:
    """True if fetched_at is within CACHE_TTL_SECONDS."""
    if fetched_at is None:
        return False
    return (time.time() - float(fetched_at)) < config.CACHE_TTL_SECONDS
