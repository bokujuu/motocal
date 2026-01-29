# -*- coding: utf-8 -*-
"""
Report: write temp/reports/update_YYYYMMDD_HHMM.md (JST) with counts, unmatch, undownload, errors.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone, timedelta

from . import config


def jst_now() -> datetime:
    return datetime.now(timezone(timedelta(hours=9)))


def report_filename() -> str:
    t = jst_now()
    return "update_{:04d}{:02d}{:02d}_{:02d}{:02d}.md".format(
        t.year, t.month, t.day, t.hour, t.minute
    )


def write_report(
    update_stats: dict,
    download_stats: dict,
    validation_issues: list,
    errors: list,
    unmatch_arm: list,
    unmatch_chara: list,
) -> str:
    """
    Write report to temp/reports/update_YYYYMMDD_HHMM.md. Return path.
    """
    os.makedirs(config.REPORTS_DIR, exist_ok=True)
    path = os.path.join(config.REPORTS_DIR, report_filename())
    lines = [
        "# Data updater report",
        "",
        "**Generated (JST)**: {}".format(jst_now().strftime("%Y-%m-%d %H:%M")),
        "",
        "## Summary",
        "",
        "- armData entries: {}".format(update_stats.get("arm_count", 0)),
        "- charaData entries: {}".format(update_stats.get("chara_count", 0)),
        "",
        "## Image download",
        "",
        "### Weapons",
        "- GBFAL: {}".format(download_stats.get("arm", {}).get("gbfal", 0)),
        "- Wiki fallback: {}".format(download_stats.get("arm", {}).get("wiki", 0)),
        "- Existing (skipped): {}".format(download_stats.get("arm", {}).get("existing", 0)),
        "- Failed: {}".format(download_stats.get("arm", {}).get("failed", 0)),
        "",
        "### Characters",
        "- GBFAL: {}".format(download_stats.get("chara", {}).get("gbfal", 0)),
        "- Wiki fallback: {}".format(download_stats.get("chara", {}).get("wiki", 0)),
        "- Existing (skipped): {}".format(download_stats.get("chara", {}).get("existing", 0)),
        "- Failed: {}".format(download_stats.get("chara", {}).get("failed", 0)),
        "",
        "## Unmatched (no GBFAL ID / fallback used)",
        "",
    ]
    if unmatch_arm:
        lines.append("### Weapons (sample)")
        for item in unmatch_arm[:50]:
            lines.append("- {}".format(item))
        if len(unmatch_arm) > 50:
            lines.append("- ... and {} more".format(len(unmatch_arm) - 50))
        lines.append("")
    if unmatch_chara:
        lines.append("### Characters (sample)")
        for item in unmatch_chara[:50]:
            lines.append("- {}".format(item))
        if len(unmatch_chara) > 50:
            lines.append("- ... and {} more".format(len(unmatch_chara) - 50))
        lines.append("")
    if validation_issues:
        lines.append("## Validation issues")
        lines.append("")
        for issue in validation_issues[:100]:
            lines.append("- {}".format(issue))
        if len(validation_issues) > 100:
            lines.append("- ... and {} more".format(len(validation_issues) - 100))
        lines.append("")
    if errors:
        lines.append("## Errors")
        lines.append("")
        for err in errors:
            lines.append("- {}".format(err))
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path
