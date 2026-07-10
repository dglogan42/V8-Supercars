"""Clip registry — Sports Clip Studio podcast feed for DAZZA lines."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "clip-studio"))

from clips_api import configure_podcast, generate_rss, list_clips, register_clip  # noqa: E402

APP_ID = "v8-supercars-dazza"

configure_podcast(
    APP_ID,
    title="DAZZA — V8 Supercars Bogan Commentary",
    description="Full-send Aussie bogan commentary clips from the Repco Supercars Championship.",
    author="Dazza McCrackin",
    guid_prefix="dazza-v8-clip",
)

__all__ = ["APP_ID", "generate_rss", "list_clips", "register_clip"]
