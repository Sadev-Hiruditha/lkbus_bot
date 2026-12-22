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

async def send_typing(chat_id: int):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendChatAction"
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            await client.post(url, json={"chat_id": chat_id, "action": "typing"})
        except Exception:
            pass

async def send_telegram_message(chat_id: int, text: str, reply_markup: dict | None = None):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup

    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.post(url, json=payload)
        # Fallback to plain text if HTML tags are invalid
        if res.status_code == 400:
            payload.pop("parse_mode", None)
            res = await client.post(url, json=payload)
        if res.status_code != 200:
            print("TELEGRAM ERROR:", res.status_code, res.text, flush=True)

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


    if text.strip() == "/start":
        welcome_text = (
        "🚌 <b>Welcome to SL Bus Time Bot!</b>\n\n"
        "Ask me for Sri Lankan bus schedules in plain English.\n\n"
        "<b>Examples:</b>\n"
        "• <code>Kandy to Kurunegala</code>\n"
        "• <code>Hedeniya to Kurunegala after 05:00</code>\n"
        "• <code>Next bus from Colombo to Kandy</code>\n\n"
        "<i>Tap a popular route below or type your own:</i>"
    )   
        welcome_keyboard = {
        "keyboard": [
            [{"text": "Kandy to Kurunegala"}, {"text": "Colombo to Kandy"}],
            [{"text": "Galle to Colombo"}, {"text": "Kandy to Anuradhapura"}],
        ],
        "resize_keyboard": True,
        "one_time_keyboard": False,
    }
        await send_telegram_message(chat_id, welcome_text, reply_markup=welcome_keyboard)
        return {"ok": True}
    


    # 2. Input length guardrail
    if len(text) > 200:
        await send_telegram_message(chat_id, "Please keep your question under 200 characters.")
        return {"ok": True}

    # 3. Rate limit guardrail
    if is_rate_limited(user_id):
        await send_telegram_message(chat_id, "Too many requests. Please wait a minute and try again.")
        return {"ok": True}

    # 4. Run agent and reply
    await send_typing(chat_id)
    try:
        reply = ask_bus_bot(text,user_id)
        print("AGENT REPLY:", repr(reply[:100]), flush=True)
    except Exception as e:
        print("BOT ERROR:", repr(e), flush=True)
        reply = "Sorry, something went wrong. Please try again."
    await send_telegram_message(chat_id, reply)
    return {"ok": True}