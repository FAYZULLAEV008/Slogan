# Slogam Bot — AI Presentation Generator for Telegram

Telegram bot built with **Python**, **aiogram 3**, and **python-pptx** that generates structured `.pptx` slide decks from any topic using an OpenAI-compatible LLM API.

- **Live Bot:** [@slogam_bot](https://t.me/slogam_bot)

## Features

- Generates multi-slide PowerPoint (`.pptx`) presentations directly in Telegram chat
- Three built-in visual themes: **Academic**, **Tech**, and **Minimal**
- FSM conversation flow for topic input, slide generation, and style selection
- Works with OpenAI, OpenRouter, Groq, or any OpenAI-compatible endpoint

## Project Structure

```text
├── bot/
│   ├── ai_service.py          # Structured slide content generation via LLM API
│   ├── config.py              # Environment configuration
│   ├── handlers.py            # aiogram 3 routers and FSM handlers
│   ├── keyboards.py           # Inline keyboards for theme & action selection
│   ├── states.py              # FSM states
│   └── pptx_generator/
│       ├── generator.py       # PPTX deck builder
│       └── themes.py          # Color palettes and typography themes
├── tests/
│   └── test_generator.py      # Unit tests for PPTX generation
├── generate_demos.py          # Local demo deck generator
├── main.py                    # Bot entry point
├── requirements.txt
└── .env.example
```

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and set `BOT_TOKEN` and `OPENAI_API_KEY`:
   ```bash
   cp .env.example .env
   ```
3. Run the bot:
   ```bash
   python main.py
   ```
