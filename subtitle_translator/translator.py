"""Batch translation orchestration with retry logic."""

import logging
import time
from typing import Optional

import requests

from .config import TranslationConfig, TRANSLATION_PROMPT_TEMPLATE
from .llm import call_llm
from .parser import format_batch_lines
from .validator import parse_numbered_lines, parse_numbered_lines_fallback

log = logging.getLogger("srt_translator")


def translate_batch(
    lines: list[str],
    start_idx: int,
    config: TranslationConfig,
) -> list[str]:
    """Translate a single batch with retry and validation.

    Returns exactly ``len(lines)`` translated strings. On total failure
    returns the original lines as a last resort.
    """
    prompt = TRANSLATION_PROMPT_TEMPLATE.format(
        source_lang=config.source_lang,
        target_lang=config.target_lang,
        input_lines=format_batch_lines(lines, start_idx),
    )

    last_error: Optional[Exception] = None

    for attempt in range(1, config.max_retries + 1):
        try:
            raw = call_llm(prompt, config)
            return parse_numbered_lines(raw, len(lines), start_idx)
        except (ValueError, requests.RequestException) as exc:
            last_error = exc
            log.warning(
                "Attempt %d/%d failed for batch at index %d: %s",
                attempt,
                config.max_retries,
                start_idx,
                exc,
            )
            if attempt < config.max_retries:
                time.sleep(config.retry_delay)

    # Retries exhausted — fallback parse
    log.error(
        "All retries exhausted for batch at index %d. "
        "Attempting fallback parse (lines may be misaligned).",
        start_idx,
    )
    try:
        raw = call_llm(prompt, config)
        fallback = parse_numbered_lines_fallback(raw, len(lines))
        if len(fallback) == len(lines):
            return fallback
        if len(fallback) < len(lines):
            fallback.extend([""] * (len(lines) - len(fallback)))
        else:
            fallback = fallback[: len(lines)]
        log.warning(
            "Fallback produced %d lines (expected %d)",
            len(fallback),
            len(lines),
        )
        return fallback
    except requests.RequestException as exc:
        log.error("Fallback API call also failed: %s", exc)
        return lines


def translate_subtitles(
    lines: list[str],
    config: TranslationConfig,
) -> list[str]:
    """Translate all subtitle lines in batches."""
    total = len(lines)
    translated: list[str] = []

    for i in range(0, total, config.batch_size):
        batch = lines[i : i + config.batch_size]
        batch_num = i // config.batch_size + 1
        total_batches = (total + config.batch_size - 1) // config.batch_size
        log.info(
            "Translating batch %d/%d (lines %d-%d)",
            batch_num,
            total_batches,
            i + 1,
            min(i + config.batch_size, total),
        )
        result = translate_batch(batch, i, config)
        translated.extend(result)

    return translated
