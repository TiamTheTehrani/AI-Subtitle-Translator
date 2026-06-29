"""Command-line interface and main entry point."""

import argparse
import logging
import os
import sys
from pathlib import Path

from .config import BATCH_SIZE, MAX_RETRIES, TranslationConfig
from .output import reassemble_srt, save_srt
from .parser import parse_srt
from .translator import translate_subtitles

log = logging.getLogger("srt_translator")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Translate an .srt subtitle file using an LLM.",
    )
    p.add_argument("input", help="Path to the input .srt file")
    p.add_argument(
        "-o", "--output",
        help="Output .srt path (default: input_translated.srt)",
    )
    p.add_argument(
        "--source-lang",
        default="English",
        help="Source language (default: English)",
    )
    p.add_argument(
        "--target-lang",
        default="Persian",
        help="Target language (default: Persian)",
    )
    p.add_argument(
        "--model",
        default="llama3",
        help="Model name (default: llama3)",
    )
    p.add_argument(
        "--api-url",
        default="http://localhost:11434/v1/chat/completions",
        help="OpenAI-compatible API endpoint",
    )
    p.add_argument(
        "--api-key",
        default="",
        help="API key (reads SRT_API_KEY env if empty)",
    )
    p.add_argument(
        "--batch-size",
        type=int,
        default=BATCH_SIZE,
        help=f"Lines per batch (default: {BATCH_SIZE})",
    )
    p.add_argument(
        "--max-retries",
        type=int,
        default=MAX_RETRIES,
        help=f"Retries per batch (default: {MAX_RETRIES})",
    )
    return p


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    if len(sys.argv) == 1:
        build_parser().print_help()
        sys.exit(0)

    args = build_parser().parse_args()

    config = TranslationConfig(
        source_lang=args.source_lang,
        target_lang=args.target_lang,
        api_url=args.api_url,
        model=args.model,
        api_key=args.api_key or os.environ.get("SRT_API_KEY", ""),
        batch_size=args.batch_size,
        max_retries=args.max_retries,
    )

    input_path = Path(args.input)
    if not input_path.is_file():
        log.error("Input file not found: %s", input_path)
        log.error("Usage: subtitle-translator <input.srt> [options]")
        sys.exit(1)

    output_path = args.output or f"{input_path.stem}_translated.srt"

    log.info("Configuration:")
    log.info("  Model:      %s", config.model)
    log.info("  API URL:    %s", config.api_url)
    log.info("  Languages:  %s -> %s", config.source_lang, config.target_lang)
    log.info("  Batch size: %d", config.batch_size)

    subtitles, lines = parse_srt(str(input_path))
    if not lines:
        log.error("No subtitle text found in the input file.")
        sys.exit(1)

    translated = translate_subtitles(lines, config)

    reassemble_srt(subtitles, translated)
    save_srt(subtitles, output_path)

    log.info("Done. %d entries translated.", len(translated))
