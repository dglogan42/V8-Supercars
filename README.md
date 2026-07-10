# V8 Supercars · DAZZA

**Bogan commentary PWA** for a **parody V8 tin-top fan series** — live demo race calls from **Darren “Dazza” McCrackin**, clip sharing via **Sports Clip Studio**, and rebroadcast hooks for **Openrestream / OBS**.

**Media policy:** UI art is **original / unlicensed** (generated fan graphics). No team photos, driver likenesses, or broadcaster logos.

Installable on **iOS**, **Android**, and desktop as a Progressive Web App.

![Season](https://img.shields.io/badge/Season-2026-e10600?style=flat-square)
![PWA](https://img.shields.io/badge/PWA-iOS%20%7C%20Android-3ddc84?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

## Features

| Feature | Description |
|--------|-------------|
| **DAZZA skill** | Full-send Aussie bogan commentator (`.grok/skills/dazza`) |
| **Live feed** | Simulated practice / quali / race moments with banter |
| **TTS** | Free Google Translate `en-AU` voice + browser speech fallback |
| **Clip Studio** | Trim lines, download audio, share to social / podcast RSS |
| **Rebroadcast** | Links to Sports Clip Studio (:8790) + Openrestream (:3847) |
| **PWA** | Add to Home Screen on iPhone / Android / desktop |
| **2026 data** | Parody calendar, fictional grid, original trackside art |

## Quick start

```bash
cd "/home/oem/V8 Supercars"
python3 server.py
```

Open **http://localhost:8766** (or the Network URL on your phone, same Wi‑Fi).

```bash
npm start   # same as python3 server.py
```

### Install on phone (iOS / Android)

| Platform | How |
|----------|-----|
| **iOS** | Safari → Share → **Add to Home Screen** |
| **Android** | Chrome → **Install app** / Add to Home screen |
| **Desktop** | Chrome / Edge → install icon in the address bar |

Serve over **HTTPS** or **localhost** for install + offline. Core UI is cached by `static/sw.js`.

### Rebroadcast with Sports Clip Studio

```bash
# Terminal 1 — this app
python3 server.py

# Terminal 2 — shared clip / OBS bridge (from monorepo)
cd /home/oem/sports-clip-studio
python3 clip-server.py
# → http://localhost:8790
```

Optional Openrestream for multistream + OBS RTMP:

```bash
cd /path/to/Openrestream
npm start
# RTMP ingest if configured (MediaMTX :1935)
```

Flow:

```
DAZZA commentary lines
        │ Clip Studio ✂️
        ▼
Sports Clip Studio (:8790)
        │ feed push / OBS
        ▼
Openrestream → Twitch / YouTube / Kick / local OBS rebroadcast
```

## DAZZA skill

Project skill: **`.grok/skills/dazza/SKILL.md`**

- Slash: `/dazza`
- Auto-invokes on bogan / Supercars commentary requests
- Also served at `GET /api/skill/dazza`

Stay in character as **Dazza McCrackin** for race calls, clip captions, and pit-lane chat.

## Usage

1. Pick an **event** (e.g. Tropical Street 500) and **session**
2. Hit **▶ Start DAZZA**
3. Toggle **Speak commentary aloud**
4. Tap **✂️** on any line → Clip Studio modal → download / share
5. **Call it!** for a full-screen DAZZA burst overlay
6. Use **Sports Clip Studio / Openrestream** links for local rebroadcast

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | App health |
| `/api/events` | GET | 2026 calendar |
| `/api/standings` | GET | Championship snapshot |
| `/api/drivers` | GET | Grid |
| `/api/broadcast` | GET | TV + rebroadcast links |
| `/api/commentary` | GET | Feed (`?event_id=&since=`) |
| `/api/start` | POST | Start commentary `{"event_id","session"}` |
| `/api/stop` | POST | Pause |
| `/api/reset` | POST | Clear feed |
| `/api/tts` | GET | MP3 (`?text=&commentator=dazza`) |
| `/api/clips` | GET/POST | Clip library |
| `/api/podcast/feed.rss` | GET | Podcast RSS |
| `/api/skill/dazza` | GET | Skill markdown |

Environment:

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8766` | HTTP port |
| `QUIET` | — | Suppress request logs |

## Project structure

```
V8 Supercars/
├── .gitignore
├── LICENSE                       # MIT
├── README.md
├── package.json
├── server.py
├── .grok/skills/dazza/SKILL.md   # DAZZA Grok skill
├── commentary/                   # Engine, lines, race sim, TTS, clips
├── clip-studio/                  # Sports Clip Studio assets + API
├── data/                         # calendar, drivers, standings JSON
├── icons/                        # PWA icons
└── static/                       # PWA shell (HTML/CSS/JS + assets)
```

## License

MIT — see [LICENSE](LICENSE).

## Disclaimer

Fan / spoof entertainment app. **Not affiliated with**, endorsed by, or connected to any real championship, sponsor, broadcaster, team, or driver. Grid names and rounds are **fictional parody**. All gallery/hero/event images are **original unlicensed fan art** generated for this project.
