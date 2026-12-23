# SL Bus Time Bot

Telegram bot powered by FastAPI, SQLite, and LangChain (Groq) for querying Sri Lankan bus timetables.

## Project Structure

```text
sl-bus-bot/
├── data/                  # schedules.csv and generated busses.db
├── src/sl_bus_bot/
│   ├── config.py          # Environment variables & path configuration
│   ├── db.py              # SQLite schema & timetable queries
│   ├── load_data.py       # CSV -> SQLite loader
│   ├── prompts.py         # LLM system prompt
│   ├── agent.py           # LangChain agent & schedule lookup tool
│   ├── telegram.py        # Telegram API helpers & /start welcome UI
│   ├── rate_limit.py      # Per-user sliding-window rate limiter
│   └── main.py            # FastAPI app & /webhook endpoint
└── tests/                 # Unit tests
```

## Setup

1. Copy `.env.example` to `.env` and fill in your credentials:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Install dependencies with `uv`:
   ```powershell
   uv sync
   ```

## Running

- **Start the FastAPI server (dev):**
  ```powershell
  uv run uvicorn sl_bus_bot.main:app --reload
  ```
- **Start via package script:**
  ```powershell
  uv run sl-bus-bot
  ```
- **Manually reload schedules into SQLite:**
  ```powershell
  uv run python -m sl_bus_bot.load_data
  ```
- **Run tests:**
  ```powershell
  uv run python -m unittest discover -s tests
  ```
