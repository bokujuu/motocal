# -*- coding: utf-8 -*-
"""Wiki fallback: gbf-wiki.com attach URL for images when GBFAL fails."""

from . import config


def wiki_attach_url_for_filename(file_name: str) -> str:
    """
    Build gbf-wiki.com attach URL from filename (e.g. 1040311800.png).
    Same logic as scripts/download_image.py transform_wiki_url().
    """
    hex_part = file_name.encode("utf-8").hex().upper()
    return config.WIKI_ATTACH_BASE.format(hex=hex_part)
