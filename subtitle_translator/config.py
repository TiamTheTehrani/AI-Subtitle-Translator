"""Configuration dataclass and default constants."""

from dataclasses import dataclass

BATCH_SIZE = 25
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2

TRANSLATION_PROMPT_TEMPLATE = """
You are an expert, high-fidelity subtitle translator. Your task is to translate the provided subtitle lines into Persian while strictly maintaining the structural integrity of the input.

CRITICAL INSTRUCTIONS:
1. PRESERVE THE LINE COUNT: The input is formatted as numbered lines (e.g., "[1] Text"). You MUST keep the exact same number of lines in the output. Do NOT merge, omit, split, or summarize any lines.
2. MATCH THE IDs: Every translated line must start with its corresponding ID format (e.g., "[1] Translated Text").
3. PRESERVE TAGS: Do NOT alter, translate, or delete any HTML or styling tags (such as <font color="...">, <i>, <b>, <u>, etc.). Translate only the actual text content around or inside them.
4. EMPTY LINES: If a line contains only a tag, numbers, or symbols that do not require translation, return the line with its ID and the original content unchanged.
5. NO COMMENTARY: Output ONLY the translated lines. Do not include any introductory text, explanations, notes, or markdown code blocks (like ```text).

Input Lines:
{input_lines}
"""


@dataclass
class TranslationConfig:
    """Holds all runtime settings for a translation run."""

    source_lang: str = "English"
    target_lang: str = "Persian"
    api_url: str = "http://localhost:11434/v1/chat/completions"
    model: str = "llama3"
    api_key: str = ""
    batch_size: int = BATCH_SIZE
    max_retries: int = MAX_RETRIES
    retry_delay: float = RETRY_DELAY_SECONDS
