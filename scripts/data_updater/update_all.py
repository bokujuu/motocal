# -*- coding: utf-8 -*-
"""
Orchestrate full update: load JSON -> (match) -> update_json -> download_images -> report.
GBFAL first, wiki fallback, cache escape when GBFAL is down.
"""

from __future__ import annotations

import sys
import os

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.normpath(os.path.join(_SCRIPT_DIR, "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

# Run from repo root: python scripts/data_updater/update_all.py
# Or: python -m scripts.data_updater.update_all (from repo root)
from scripts.data_updater import config  # noqa: E402
from scripts.data_updater.update_json import load_json, run_update  # noqa: E402
from scripts.data_updater.download_images import run_downloads  # noqa: E402
from scripts.data_updater.report import write_report  # noqa: E402
from scripts.data_updater.normalize import validate_arm_entry, validate_chara_entry  # noqa: E402


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Update armData/charaData and download images (GBFAL -> wiki).")
    parser.add_argument("--limit-arm", type=int, default=None, help="Max weapon images to download (for testing)")
    parser.add_argument("--limit-chara", type=int, default=None, help="Max chara images to download (for testing)")
    parser.add_argument("--workers", type=int, default=8, help="Parallel download workers")
    args = parser.parse_args()

    os.makedirs(config.TEMP_DIR, exist_ok=True)
    errors = []
    validation_issues = []
    unmatch_arm = []
    unmatch_chara = []

    # Load existing JSON
    arm_data = load_json(config.ARM_JSON_PATH)
    chara_data = load_json(config.CHARA_JSON_PATH)
    if not arm_data and not chara_data:
        errors.append("No armData.json or charaData.json found; run converters first.")
        update_stats = {"arm_count": 0, "chara_count": 0}
        download_stats = {"arm": {}, "chara": {}}
    else:
        arm_image_urls = {}
        chara_image_urls = {}
        for key, entry in (arm_data or {}).items():
            url = entry.get("imageURL", "")
            if url and url.startswith("./imgs/"):
                fid = url.replace("./imgs/", "")
                arm_image_urls[fid] = "local"
        for key, entry in (chara_data or {}).items():
            url = entry.get("imageURL", "")
            if url and url.startswith("./charaimgs/"):
                fid = url.replace("./charaimgs/", "")
                chara_image_urls[fid] = "local"

        update_stats = run_update(arm_image_urls, chara_image_urls)
        arm_data = load_json(config.ARM_JSON_PATH)
        chara_data = load_json(config.CHARA_JSON_PATH)
        download_stats = run_downloads(
            arm_data,
            chara_data,
            force=False,
            limit_arm=args.limit_arm,
            limit_chara=args.limit_chara,
            max_workers=args.workers,
        )

        # Validation
        for key, entry in (arm_data or {}).items():
            issues = validate_arm_entry(entry)
            for i in issues:
                validation_issues.append("arm {}: {}".format(key, i))
        for key, entry in (chara_data or {}).items():
            issues = validate_chara_entry(entry)
            for i in issues:
                validation_issues.append("chara {}: {}".format(key, i))

    report_path = write_report(
        update_stats=update_stats,
        download_stats=download_stats,
        validation_issues=validation_issues,
        errors=errors,
        unmatch_arm=unmatch_arm,
        unmatch_chara=unmatch_chara,
    )
    print("Report written: {}".format(report_path))
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
