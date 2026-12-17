# Sultan's Agent — Communications Engineering AI Assistant

A custom AI Agent built with Google ADK (Agent Development Kit) and Gemini API for Communications Engineering students.

## Features
- Read local homework and lecture files (`PDF`, `TXT`, `MD`, `CSV`, `PY`) from `my_files/`.
- Generate and save university project plans in `outputs/projects/`.
- Draft and save LinkedIn posts in `outputs/linkedin_drafts/`.
- Track homework tasks and deadlines in `outputs/tasks.json`.
- Chat from your phone via the Telegram bot (`telegram_bot.py`).

## Quick Start
1. Create a virtual environment and install dependencies:
   pip install -r requirements.txt
2. Copy `.env.example` to `study_agent/.env` and add your keys (`GOOGLE_API_KEY`, `TELEGRAM_BOT_TOKEN`).
3. Run the web UI: `adk web .`
   Or run the Telegram bot: `python telegram_bot.py`
