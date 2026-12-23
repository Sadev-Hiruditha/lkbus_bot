from contextlib import asynccontextmanager
import os
from fastapi import FastAPI, Header, HTTPException, Request
import uvicorn
from sl_bus_bot.agent import ask_bus_bot
from sl_bus_bot.config import WEBHOOK_SECRET
from sl_bus_bot.load_data import load_csv
from sl_bus_bot.rate_limit import RateLimiter
from sl_bus_bot.telegram import (
    WELCOME_KEYBOARD,
    WELCOME_TEXT,
    send_telegram_message,
    send_typing,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_csv()
    yield


app = FastAPI(title="SL Bus Time Bot", lifespan=lifespan)
rate_limiter = RateLimiter(limit=10, window_sec=60)


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
):
    # 1. Verify request came from Telegram
    if x_telegram_bot_api_secret_token != WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized")

    data = await request.json()
    message = data.get("message")
    if not message or "text" not in message:
        return {"ok": True}

    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message["text"].strip()

    if text == "/start":
        await send_telegram_message(chat_id, WELCOME_TEXT, reply_markup=WELCOME_KEYBOARD)
        return {"ok": True}

    # 2. Input length guardrail
    if len(text) > 200:
        await send_telegram_message(chat_id, "Please keep your question under 200 characters.")
        return {"ok": True}

    # 3. Rate limit guardrail
    if rate_limiter.is_limited(user_id):
        await send_telegram_message(chat_id, "Too many requests. Please wait a minute and try again.")
        return {"ok": True}

    # 4. Run agent and reply
    await send_typing(chat_id)
    try:
        reply = ask_bus_bot(text, user_id)
        print("AGENT REPLY:", repr(reply[:100]), flush=True)
    except Exception as e:
        print("BOT ERROR:", repr(e), flush=True)
        reply = "Sorry, something went wrong. Please try again."
    await send_telegram_message(chat_id, reply)
    return {"ok": True}


def run() -> None:
    uvicorn.run(
        "sl_bus_bot.main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
    )
