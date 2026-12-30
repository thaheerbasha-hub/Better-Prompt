# Better Prompt

A tiny local desktop app that turns any rough sentence into a clean,
error-free prompt that AI agents understand precisely.

## Features

- Two engines: **ChatGPT (OpenAI)** and **Gemini (Google)** — switch anytime.
- Fixes spelling and grammar, removes redundancy, structures the prompt.
- API keys stored locally in `config.json` (git-ignored, never committed).
- Zero external dependencies — pure Python standard library.

## Requirements

- Python 3.8+ (with Tkinter, included in standard Python on Windows).
- An API key for at least one engine:
  - [OpenAI](https://platform.openai.com/api-keys)
  - [Google AI Studio](https://aistudio.google.com/apikey)

## Run

```powershell
python app.py
```

Or double-click `run.bat`.

## Setup

1. Launch the app.
2. Click **Settings…**.
3. Paste your API key(s) and click **Save**.
4. Choose the engine from the dropdown.
5. Type a prompt and click **Improve Prompt**.

## Files

| File | Purpose |
|------|---------|
| `app.py` | The whole application |
| `config.json` | Your API keys (created on first save, not in git) |
| `run.bat` | One-click launcher for Windows |
