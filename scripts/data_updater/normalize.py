# -*- coding: utf-8 -*-
"""
Normalize: ensure entries conform to existing schema (docs/data_updater_schema.md).
Do not change keys (ja names); do not replace internal IDs (skill1, support*) with raw wiki text.
"""

# Required keys per type (subset; full list in docs/data_updater_schema.md)
ARM_REQUIRED = frozenset({
    "ja", "element", "type", "skill1", "skill2", "skill3",
    "element2", "element3", "minhp", "minattack", "hp", "attack",
    "series", "slvmax", "maxlv", "imageURL", "en"
})
CHARA_REQUIRED = frozenset({
    "name", "ja", "element", "type", "race", "sex",
    "fav1", "fav2", "support", "support2", "support3",
    "minhp", "hp", "minattack", "attack", "baseDA", "baseTA", "ougiRatio",
    "imageURL", "en"
})


def ensure_arm_image_url(entry: dict) -> dict:
    """Ensure imageURL is ./imgs/<id>.png format. Does not change other fields."""
    url = entry.get("imageURL", "")
    if not url or url.startswith("./imgs/"):
        return entry
    # If it's a bare filename or full URL, normalize to ./imgs/<filename>
    if ".png" in url:
        filename = url.split("/")[-1].split("?")[0]
        if not filename.endswith(".png"):
            filename = filename + ".png"
        entry = dict(entry)
        entry["imageURL"] = "./imgs/" + filename
    return entry


def ensure_chara_image_url(entry: dict) -> dict:
    """Ensure imageURL is ./charaimgs/<id>.png format."""
    url = entry.get("imageURL", "")
    if not url or url.startswith("./charaimgs/"):
        return entry
    if ".png" in url:
        filename = url.split("/")[-1].split("?")[0]
        if not filename.endswith(".png"):
            filename = filename + ".png"
        entry = dict(entry)
        entry["imageURL"] = "./charaimgs/" + filename
    return entry


def validate_arm_entry(entry: dict) -> list:
    """Return list of missing required keys or type issues. Empty if OK."""
    issues = []
    for k in ARM_REQUIRED:
        if k not in entry:
            issues.append("missing: {}".format(k))
    url = entry.get("imageURL", "")
    if url and not url.startswith("./imgs/"):
        issues.append("imageURL must be ./imgs/<id>.png")
    return issues


def validate_chara_entry(entry: dict) -> list:
    """Return list of missing required keys or type issues."""
    issues = []
    for k in CHARA_REQUIRED:
        if k not in entry:
            issues.append("missing: {}".format(k))
    url = entry.get("imageURL", "")
    if url and not url.startswith("./charaimgs/"):
        issues.append("imageURL must be ./charaimgs/<id>.png")
    return issues
