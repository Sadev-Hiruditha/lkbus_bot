import os
import time
from collections import defaultdict
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request
from load_data import load_csv
from agent import ask_bus_bot


load_dotenv()
load_csv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

app = FastAPI()
user_requests = defaultdict(list)

def is_rate_limited(user_id: int, limit: int = 10, window_sec: int = 60) -> bool:
    now = time.time()
    user_requests[user_id] = [t for t in user_requests[user_id] if now - t < window_sec]
    if len(user_requests[user_id]) >= limit:
        return True
    user_requests[user_id].append(now)
    return False

async def send_telegram_message(chat_id: int, text: str):
    if not text or not text.strip():
        text = "Sorry, I couldn't generate a response. Please try again."
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"{TELEGRAM_API}/sendMessage",
            json={"chat_id": chat_id, "text": text},
        )
        if resp.status_code != 200:
            print("TELEGRAM ERROR:", resp.status_code, resp.text, flush=True)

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

    # 2. Input length guardrail
    if len(text) > 200:
        await send_telegram_message(chat_id, "Please keep your question under 200 characters.")
        return {"ok": True}

    # 3. Rate limit guardrail
    if is_rate_limited(user_id):
        await send_telegram_message(chat_id, "Too many requests. Please wait a minute and try again.")
        return {"ok": True}

    # 4. Run agent and reply
    try:
        reply = ask_bus_bot(text,user_id)
        print("AGENT REPLY:", repr(reply[:100]), flush=True)
    except Exception as e:
        print("BOT ERROR:", repr(e), flush=True)
        reply = "Sorry, something went wrong. Please try again."
    await send_telegram_message(chat_id, reply)
    return {"ok": True}