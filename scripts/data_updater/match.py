# -*- coding: utf-8 -*-
"""
Matching: by numeric ID first, then by en name, then by normalized ja name.
Unmatched items recorded with reason for report.
"""

import re


def weapon_image_id_from_image_url(image_url: str) -> str:
    """Extract filename from imageURL (e.g. ./imgs/1040311800.png -> 1040311800.png)."""
    if not image_url:
        return ""
    return image_url.replace("./imgs/", "").strip()


def chara_image_id_from_image_url(image_url: str) -> str:
    """Extract filename from imageURL (e.g. ./charaimgs/3040030000_03.png -> 3040030000_03.png)."""
    if not image_url:
        return ""
    return image_url.replace("./charaimgs/", "").strip()


def normalize_ja_for_match(ja: str) -> str:
    """Normalize Japanese name for fuzzy match (strip brackets, spaces)."""
    if not ja:
        return ""
    s = ja.strip()
    s = re.sub(r"\s+", "", s)
    return s


def match_weapon_to_gbfal_id(arm_entry: dict, gbfal_ids_by_ja: dict, gbfal_ids_by_en: dict) -> tuple:
    """
    Match one arm entry to a GBFAL weapon ID.
    Returns (matched_id, reason). matched_id is None if no match; reason is for report.
    """
    image_url = arm_entry.get("imageURL", "")
    current_id = weapon_image_id_from_image_url(image_url)
    ja = arm_entry.get("ja", "")
    en = arm_entry.get("en", "")

    if current_id and current_id in gbfal_ids_by_ja.get(ja, []):
        return current_id, "id"
    if ja and ja in gbfal_ids_by_ja:
        ids = gbfal_ids_by_ja[ja]
        if ids:
            return ids[0], "ja"
    ja_norm = normalize_ja_for_match(ja)
    if ja_norm:
        for k, ids in gbfal_ids_by_ja.items():
            if normalize_ja_for_match(k) == ja_norm and ids:
                return ids[0], "ja_normalized"
    if en and en in gbfal_ids_by_en:
        ids = gbfal_ids_by_en[en]
        if ids:
            return ids[0], "en"
    return None, "unmatched"


def match_chara_to_gbfal_id(chara_entry: dict, gbfal_ids_by_ja: dict, gbfal_ids_by_en: dict) -> tuple:
    """Match one chara entry to GBFAL chara/skin ID. Returns (matched_id, reason)."""
    image_url = chara_entry.get("imageURL", "")
    current_id = chara_image_id_from_image_url(image_url)
    ja = chara_entry.get("ja", "") or chara_entry.get("name", "")
    en = chara_entry.get("en", "")

    if current_id and current_id in gbfal_ids_by_ja.get(ja, []):
        return current_id, "id"
    if ja and ja in gbfal_ids_by_ja:
        ids = gbfal_ids_by_ja[ja]
        if ids:
            return ids[0], "ja"
    ja_norm = normalize_ja_for_match(ja)
    if ja_norm:
        for k, ids in gbfal_ids_by_ja.items():
            if normalize_ja_for_match(k) == ja_norm and ids:
                return ids[0], "ja_normalized"
    if en and en in gbfal_ids_by_en:
        ids = gbfal_ids_by_en[en]
        if ids:
            return ids[0], "en"
    return None, "unmatched"


def build_gbfal_lookup_from_existing(arm_data: dict, chara_data: dict) -> tuple:
    """
    Build ja/en -> [ids] from existing JSON (for matching; we don't have GBFAL index).
    Returns (weapon_ja_to_ids, weapon_en_to_ids, chara_ja_to_ids, chara_en_to_ids).
    """
    weapon_ja = {}
    weapon_en = {}
    chara_ja = {}
    chara_en = {}

    for key, entry in (arm_data or {}).items():
        ja = entry.get("ja", key)
        en = entry.get("en", "")
        wid = weapon_image_id_from_image_url(entry.get("imageURL", ""))
        if not wid:
            continue
        weapon_ja.setdefault(ja, []).append(wid)
        if en:
            weapon_en.setdefault(en, []).append(wid)

    for key, entry in (chara_data or {}).items():
        ja = entry.get("ja", entry.get("name", key))
        en = entry.get("en", "")
        cid = chara_image_id_from_image_url(entry.get("imageURL", ""))
        if not cid:
            continue
        chara_ja.setdefault(ja, []).append(cid)
        if en:
            chara_en.setdefault(en, []).append(cid)

    return weapon_ja, weapon_en, chara_ja, chara_en
