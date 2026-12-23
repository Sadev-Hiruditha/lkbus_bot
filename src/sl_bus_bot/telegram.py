import httpx
from sl_bus_bot.config import TELEGRAM_API

WELCOME_TEXT = (
    "🚌 <b>Welcome to SL Bus Time Bot!</b>\n\n"
    "Ask me for Sri Lankan bus schedules in plain English.\n\n"
    "<b>Examples:</b>\n"
    "• <code>Kandy to Kurunegala</code>\n"
    "• <code>Hedeniya to Kurunegala after 05:00</code>\n"
    "• <code>Next bus from Colombo to Kandy</code>\n\n"
    "<i>Tap a popular route below or type your own:</i>"
)

WELCOME_KEYBOARD = {
    "keyboard": [
        [{"text": "Kandy to Kurunegala"}, {"text": "Colombo to Kandy"}],
        [{"text": "Galle to Colombo"}, {"text": "Kandy to Anuradhapura"}],
    ],
    "resize_keyboard": True,
    "one_time_keyboard": False,
}


async def send_typing(chat_id: int) -> None:
    url = f"{TELEGRAM_API}/sendChatAction"
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            await client.post(url, json={"chat_id": chat_id, "action": "typing"})
        except Exception:
            pass


async def send_telegram_message(
    chat_id: int,
    text: str,
    reply_markup: dict | None = None,
) -> None:
    url = f"{TELEGRAM_API}/sendMessage"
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
