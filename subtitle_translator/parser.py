"""SRT file parsing and text extraction."""

import logging
import re

import pysrt

log = logging.getLogger("srt_translator")

_TAG_RE = re.compile(r"<[^>]+>")


def parse_srt(filepath: str) -> tuple[list[pysrt.SubRipItem], list[str]]:
    """Parse an .srt file and return (subtitles, text_lines).

    Only extracts text content — timestamps and metadata remain in the
    SubRipItem objects untouched.
    """
    subs = pysrt.open(filepath, encoding="utf-8")
    lines = [item.text for item in subs]
    log.info("Parsed %d subtitle entries from %s", len(subs), filepath)
    return subs, lines


def strip_tags(text: str) -> str:
    """Remove HTML-like tags while keeping the underlying text."""
    return _TAG_RE.sub("", text)


def format_batch_lines(lines: list[str], start_idx: int) -> str:
    """Wrap lines with [N] prefixes for the AI prompt."""
    return "\n".join(
        f"[{start_idx + i + 1}] {line}" for i, line in enumerate(lines)
    )
