"""SRT reassembly and file output."""

import logging

import pysrt

log = logging.getLogger("srt_translator")


def reassemble_srt(subtitles: list[pysrt.SubRipItem], translated: list[str]) -> None:
    """Write translated text back into SubRipItem objects in place."""
    for item, text in zip(subtitles, translated):
        item.text = text


def save_srt(subtitles: list[pysrt.SubRipItem], filepath: str) -> None:
    """Write subtitles to disk as a valid .srt file."""
    subs = pysrt.SubRipFile(subtitles)
    subs.save(filepath, encoding="utf-8")
    log.info("Saved translated file: %s", filepath)
