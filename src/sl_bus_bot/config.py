import os
from datetime import timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "busses.db"
SCHEDULES_CSV = DATA_DIR / "schedules.csv"

load_dotenv(PROJECT_ROOT / ".env")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

MODEL_NAME = os.getenv("GROQ_MODEL", "groq:qwen/qwen3.8-27b")
SL_TZ = timezone(timedelta(hours=5, minutes=30))
