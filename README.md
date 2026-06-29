# AI-Subtitle-Translator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

AI-powered translation of `.srt` subtitle files. Preserves all original timestamps, formatting, and structure while translating only the text content.

## Features

- **Timestamp preservation** — only text lines are sent to the LLM; timestamps, index numbers, and SRT metadata stay untouched.
- **Batch processing** — translates in configurable chunks (default 25 lines) to balance latency and context.
- **Line-count validation** — each line is sent with a `[N]` prefix; the response is parsed and validated to match exactly. Mismatches trigger automatic retries.
- **HTML/style tag handling** — tags like `<font color="...">`, `<i>`, `<b>`, `<u>` pass through without being stripped or corrupted.
- **Fallback recovery** — if all retries fail, a best-effort parser attempts to salvage the output before falling back to original text.
- **Any OpenAI-compatible API** — works with Ollama, LM Studio, OpenAI, Together, Groq, or any local/remote endpoint that follows the `/v1/chat/completions` format.

## Project Structure

```
subtitle_translator/
  __init__.py      Package metadata
  __main__.py      Entry point for `python3 -m subtitle_translator`
  config.py        TranslationConfig dataclass + default prompt template
  parser.py        SRT parsing, text extraction, tag handling
  llm.py           OpenAI-compatible API client
  validator.py     Response parsing and line-count validation
  translator.py    Batch orchestration with retry logic
  output.py        SRT reassembly and file writing
  cli.py           Argument parsing and main()
```

## Requirements

- Python 3.10+

## Installation

### From source

```bash
git clone https://github.com/TiamTheTehrani/subtitle-translator.git
cd subtitle-translator
pip3 install .
```

### Development

```bash
git clone https://github.com/TiamTheTehrani/subtitle-translator.git
cd subtitle-translator
pip3 install -e ".[dev]"
pytest
```

## Usage

### Basic

```bash
python3 -m subtitle_translator input.srt
```

This produces `input_translated.srt` in the current directory.

### Full options

```bash
python3 -m subtitle_translator input.srt \
    --output translated.srt \
    --source-lang English \
    --target-lang Persian \
    --model llama3 \
    --api-url http://localhost:11434/v1/chat/completions \
    --batch-size 25 \
    --max-retries 3
```

### Environment variable for API key

```bash
export SRT_API_KEY="your-key-here"
python3 -m subtitle_translator input.srt
```

Or pass it directly:

```bash
python3 -m subtitle_translator input.srt --api-key "your-key-here"
```

### With OpenAI

```bash
python3 -m subtitle_translator input.srt \
    --api-url https://api.openai.com/v1/chat/completions \
    --model gpt-4o \
    --api-key sk-...
```

### With Ollama (local)

```bash
python3 -m subtitle_translator input.srt \
    --api-url http://localhost:11434/v1/chat/completions \
    --model llama3
```

## Customizing the Translation Prompt

The translation prompt is a configurable template in `subtitle_translator/config.py`. Edit `TRANSLATION_PROMPT_TEMPLATE` to change how the LLM is instructed. The template accepts these placeholders:

| Placeholder | Description |
|---|---|
| `{source_lang}` | Source language name |
| `{target_lang}` | Target language name |
| `{input_lines}` | Batch of numbered subtitle lines |

Example:

```python
TRANSLATION_PROMPT_TEMPLATE = """\
Translate these subtitles from {source_lang} to {target_lang}.
Keep the [N] numbering prefixes. One translated line per input line.

{input_lines}
"""
```

## CLI Reference

| Flag | Default | Description |
|---|---|---|
| `input` (positional) | — | Path to the input `.srt` file |
| `-o`, `--output` | `<input>_translated.srt` | Output file path |
| `--source-lang` | `English` | Source language |
| `--target-lang` | `Persian` | Target language |
| `--model` | `llama3` | Model name for the API |
| `--api-url` | `http://localhost:11434/v1/chat/completions` | OpenAI-compatible API endpoint |
| `--api-key` | (reads `SRT_API_KEY`) | API key for authentication |
| `--batch-size` | `25` | Number of subtitle lines per API call |
| `--max-retries` | `3` | Retry count when validation fails |

## How It Works

```
Input .srt ──► parser.parse_srt() ──► Extract text lines only
                                          │
                     ┌─────────────────────┘
                     ▼
             Split into batches (25 lines each)
                     │
                     ▼
         For each batch (translator.translate_batch):
           1. Format as "[1] line\n[2] line\n..."
           2. Inject into TRANSLATION_PROMPT_TEMPLATE
           3. POST to LLM API (llm.call_llm)
           4. Parse response, validate numbering (validator.parse_numbered_lines)
           5. Retry on mismatch (up to 3 times)
           6. Fallback parse if all retries fail
                     │
                     ▼
         Map translated lines back to original SubRipItem objects
         (timestamps, index numbers preserved as-is)
                     │
                     ▼
         output.save_srt() ──► Output .srt file
```

## License

[MIT](LICENSE)

## Error Handling

| Scenario | Behavior |
|---|---|
| Line count mismatch in response | Retries up to `--max-retries` times |
| API timeout or network error | Retries with delay between attempts |
| All retries exhausted | Attempts fallback parse; falls back to original text |
| Input file not found | Exits with error message |
| Empty subtitle file | Exits with error message |
