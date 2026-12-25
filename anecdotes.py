import logging
import os
import random

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger("autoboys")

URL = "https://baneks.ru/"
TTS_URL = "https://api.fish.audio/v1/tts"
SELECTOR = "body > main > section > article > p"
FALLBACK_ANECDOTE = (
    "Соре, мужик. Произошла ошибка при получении анека из интернета.\n"
    "Но всё равно держи базу:\n"
    "Купил мужик шляпу, а она ему как раз."
)


def extract_anecdote(html: str | bytes) -> str:
    paragraph = BeautifulSoup(html, "html.parser").select_one(SELECTOR)
    if paragraph is None:
        raise ValueError("на странице не найден текст анекдота")

    # <br> без перевода строки в исходнике не должен склеивать реплики
    for br in paragraph.find_all("br"):
        if not str(br.next_sibling or "").startswith(("\n", "\r")):
            br.insert_after("\n")

    text = paragraph.get_text().strip()
    if not text:
        raise ValueError("пустой текст анекдота")
    return text


async def get_anecdote() -> str:
    number = random.randint(1, 1142)
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=10) as client:
            response = await client.get(f"{URL}{number}")
            response.raise_for_status()
        # лимит Telegram на длину сообщения
        return extract_anecdote(response.content)[:4096]
    except Exception:
        logger.exception("Не удалось получить анекдот №%s", number)
        return FALLBACK_ANECDOTE


async def synthesize(text: str) -> bytes | None:
    """Озвучка через Fish Audio. None, если ключа нет или сервис не ответил."""
    api_key = os.environ.get("FISH_API_KEY")
    if not api_key:
        return None

    payload = {"text": text, "format": "opus"}
    # свой или разрешённый владельцем голос; без него будет голос по умолчанию
    if voice_id := os.environ.get("FISH_VOICE_ID"):
        payload["reference_id"] = voice_id

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                TTS_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "model": os.environ.get("FISH_MODEL") or "s3-pro-free",
                },
                json=payload,
            )
            response.raise_for_status()
        return response.content
    except Exception:
        logger.exception("Не удалось озвучить анекдот")
        return None