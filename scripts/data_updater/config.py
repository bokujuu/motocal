# -*- coding: utf-8 -*-
"""Paths, URLs, and TTL for the data updater."""

import os

# Script root: scripts/data_updater/
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Repo root: one level up from scripts/
_REPO_ROOT = os.path.normpath(os.path.join(_SCRIPT_DIR, "..", ".."))

# Output paths (relative to repo root)
ARM_JSON_PATH = os.path.join(_REPO_ROOT, "armData.json")
CHARA_JSON_PATH = os.path.join(_REPO_ROOT, "charaData.json")
IMGS_DIR = os.path.join(_REPO_ROOT, "imgs")
CHARAIMGS_DIR = os.path.join(_REPO_ROOT, "charaimgs")

# txt_source paths (for fallback / manual flow)
TXT_SOURCE_DIR = os.path.join(_REPO_ROOT, "txt_source")
ARM_TRANSLATION_PATH = os.path.join(TXT_SOURCE_DIR, "arm-translation.json")
CHARA_TRANSLATION_PATH = os.path.join(TXT_SOURCE_DIR, "chara-translation.json")

# Cache and reports (escape when GBFAL is down)
TEMP_DIR = os.path.join(_REPO_ROOT, "temp")
CACHE_DIR = os.path.join(TEMP_DIR, "cache")
REPORTS_DIR = os.path.join(TEMP_DIR, "reports")

# GBFAL (primary source for images / IDs)
GBFAL_BASE_URL = "https://mizagbf.github.io/GBFAL"
GBFAL_WEAPON_PAGE = GBFAL_BASE_URL + "/?id={weapon_id}"
GBFAL_CHARA_PAGE = GBFAL_BASE_URL + "/?id={chara_id}"

# Wiki fallback (gbf-wiki.com attach)
WIKI_ATTACH_BASE = "http://gbf-wiki.com/attach2/696D67_{hex}.png"

# Cache TTL (seconds). Use cache if younger than this when GBFAL fails.
CACHE_TTL_SECONDS = 86400 * 7  # 7 days

# HTTP
REQUEST_TIMEOUT = 15
REQUEST_HEADERS = {"User-Agent": "MotocalDataUpdater/1.0 (compatible; wiki sync)"}
