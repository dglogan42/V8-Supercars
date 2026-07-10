"""Watch / listen / rebroadcast links for Supercars coverage."""

BROADCAST = {
    "tv": [
        {
            "name": "Kayo Sports",
            "url": "https://kayosports.com.au/sports/motorsport",
            "region": "AU",
            "note": "Live Supercars every round",
        },
        {
            "name": "Foxtel",
            "url": "https://www.foxtel.com.au/",
            "region": "AU",
            "note": "Fox Sports motorsport channels",
        },
        {
            "name": "7plus",
            "url": "https://7plus.com.au/",
            "region": "AU",
            "note": "Free highlights & select coverage",
        },
        {
            "name": "Supercars.com Live Timing",
            "url": "https://www.supercars.com/",
            "region": "INT",
            "note": "Official news, video, live timing",
        },
    ],
    "radio": [
        {
            "name": "Race radio (official streams)",
            "url": "https://www.supercars.com/",
            "region": "AU",
            "note": "Team / race radio when available",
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
