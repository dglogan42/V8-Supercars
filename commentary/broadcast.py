"""Watch / listen / rebroadcast links — no broadcaster logos or brand assets."""

BROADCAST = {
    "tv": [
        {
            "name": "Local browser (this app)",
            "url": "/",
            "region": "local",
            "note": "DAZZA spoof feed only — original fan content",
        },
        {
            "name": "Open public motorsport news (generic)",
            "url": "https://en.wikipedia.org/wiki/Touring_car_racing",
            "region": "INT",
            "note": "Background reading — not an official partner",
        },
    ],
    "radio": [
        {
            "name": "DAZZA booth (in-app TTS)",
            "url": "#",
            "region": "local",
            "note": "Speak commentary aloud from the sidebar",
        },
    ],
    "rebroadcast": [
        {
            "name": "Sports Clip Studio",
            "url": "http://127.0.0.1:8790",
            "region": "local",
            "note": "Clip DAZZA lines, push feed to Openrestream / OBS",
        },
        {
            "name": "Openrestream dashboard",
            "url": "http://127.0.0.1:3847",
            "region": "local",
            "note": "Multistream + OBS RTMP ingest",
        },
    ],
}


def get_broadcast_links() -> dict:
    return BROADCAST
