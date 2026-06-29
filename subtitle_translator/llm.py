"""OpenAI-compatible LLM API client."""

import logging

import requests

from .config import TranslationConfig

log = logging.getLogger("srt_translator")


def call_llm(prompt: str, config: TranslationConfig) -> str:
    """Send a single prompt to the LLM and return the raw response text."""
    headers = {"Content-Type": "application/json"}
    if config.api_key:
        headers["Authorization"] = f"Bearer {config.api_key}"

    payload = {
        "model": config.model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
    }

    resp = requests.post(
        config.api_url,
        headers=headers,
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()
