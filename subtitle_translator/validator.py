"""Response parsing, line-count validation, and fallback recovery."""

import logging
import re

log = logging.getLogger("srt_translator")

_PREFIX_RE = re.compile(r"^\[(\d+)\]\s*(.*)", re.MULTILINE)


def parse_numbered_lines(
    raw: str,
    expected_count: int,
    expected_start: int,
) -> list[str]:
    """Extract translated text from the numbered response.

    Validates that exactly ``expected_count`` lines were returned with
    correct sequential numbering starting at ``expected_start + 1``.

    Raises ValueError on any mismatch so the caller can retry.
    """
    matches = _PREFIX_RE.findall(raw)

    if len(matches) != expected_count:
        raise ValueError(
            f"Line-count mismatch: expected {expected_count} lines "
            f"([1]-[{expected_count}]), got {len(matches)}. "
            f"Raw output:\n{raw[:500]}"
        )

    for i, (num_str, _) in enumerate(matches):
        expected_num = expected_start + i + 1
        if int(num_str) != expected_num:
            raise ValueError(
                f"Numbering mismatch at position {i}: "
                f"expected [{expected_num}], got [{num_str}]"
            )

    return [text for _, text in matches]


def parse_numbered_lines_fallback(raw: str, expected_count: int) -> list[str]:
    """Best-effort fallback when the primary parser fails.

    Splits on newlines, strips empties, and removes stray [N] prefixes.
    Returns up to ``expected_count`` lines — caller must pad/trim.
    """
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    stripped = []
    for line in lines:
        m = re.match(r"^\[(\d+)\]\s*(.*)", line)
        stripped.append(m.group(2) if m else line)
    return stripped
