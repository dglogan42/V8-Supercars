"""Free TTS via Google Translate (no API key) — DAZZA en-AU voice."""

import hashlib
import re
import urllib.error
import urllib.parse
import urllib.request

COMMENTATOR_VOICES = {
    "dazza": {
        "locale": "en-au",
        "label": "Dazza McCrackin",
        "rate_hint": 1.12,
        "pitch_hint": 1.05,
    },
}

DEFAULT_VOICE = COMMENTATOR_VOICES["dazza"]
MAX_TTS_CHARS = 200
_CACHE: dict[str, bytes] = {}
_CACHE_MAX = 128

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# Bogan slang → TTS-friendly pronunciation
_PRONUNCIATION = [
    (r"\byeah nah\b", "yeah, nah"),
    (r"\bnah yeah\b", "nah, yeah"),
    (r"\bVB\b", "V B"),
    (r"\bV8\b", "V eight"),
    (r"\bGen3\b", "gen three"),
    (r"\bKayo\b", "Kayo"),
    (r"\b7plus\b", "seven plus"),
]


def prepare_text(text: str) -> str:
    text = text.strip()
    for pat, rep in _PRONUNCIATION:
        text = re.sub(pat, rep, text, flags=re.IGNORECASE)
    text = re.sub(r"[^\w\s.,!'?\-–—]", "", text)
    if len(text) > MAX_TTS_CHARS:
        text = text[: MAX_TTS_CHARS - 3] + "..."
    return text


def get_voice(commentator_id: str) -> dict:
    return COMMENTATOR_VOICES.get(commentator_id, DEFAULT_VOICE)


def list_voices() -> list[dict]:
    return [{"id": k, **cfg} for k, cfg in COMMENTATOR_VOICES.items()]


def _cache_key(text: str, locale: str) -> str:
    return hashlib.md5(f"{locale}:{text}".encode()).hexdigest()


def synthesize_google(text: str, locale: str = "en-au") -> bytes | None:
    prepared = prepare_text(text)
    if not prepared:
        return None

    key = _cache_key(prepared, locale)
    if key in _CACHE:
        return _CACHE[key]

    params = urllib.parse.urlencode({
        "ie": "UTF-8",
        "client": "tw-ob",
        "tl": locale,
        "q": prepared,
    })
    url = f"https://translate.google.com/translate_tts?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            audio = resp.read()
            if len(audio) < 100:
                return None
            if len(_CACHE) >= _CACHE_MAX:
                _CACHE.pop(next(iter(_CACHE)))
            _CACHE[key] = audio
            return audio
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError):
        return None


def synthesize(text: str, commentator_id: str = "dazza") -> tuple[bytes | None, dict]:
    voice = get_voice(commentator_id)
    audio = synthesize_google(text, voice["locale"])
    return audio, voice
