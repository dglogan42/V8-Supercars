#!/usr/bin/env python3
"""V8 Supercars + DAZZA commentary server — PWA + Clip Studio + rebroadcast hooks."""

from __future__ import annotations

import json
import os
import random
import sys
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).parent))

from commentary import CommentaryEngine, RaceSimulator, get_event, list_events
from commentary.broadcast import get_broadcast_links
from commentary.clips import APP_ID, generate_rss, list_clips, register_clip
from commentary.race import list_drivers, standings
from commentary.tts import list_voices, synthesize

PORT = int(os.environ.get("PORT", "8766"))
STATIC_DIR = Path(__file__).parent / "static"

engine = CommentaryEngine()
_sessions: dict[str, dict] = {}
_lock = threading.Lock()


def get_session(event_id: str) -> dict:
    with _lock:
        if event_id not in _sessions:
            _sessions[event_id] = {
                "lines": [],
                "running": False,
                "thread": None,
                "event_id": event_id,
                "session": "Race 1",
                "sim": RaceSimulator(event_id=event_id),
                "leaderboard": [],
            }
        return _sessions[event_id]


def commentary_loop(event_id: str):
    sess = get_session(event_id)
    sim: RaceSimulator = sess["sim"]
    intro = engine.generate_session_start(event_id, sess["session"])
    with _lock:
        sess["lines"].extend([l.to_dict() for l in intro])

    while sess["running"]:
        moment = sim.next_moment()
        lines = engine.generate_from_moment(moment)
        with _lock:
            sess["lines"].extend([l.to_dict() for l in lines])
            sess["leaderboard"] = moment.get("order", [])
            if len(sess["lines"]) > 250:
                sess["lines"] = sess["lines"][-250:]
            if moment.get("kind") == "chequered":
                outro = engine.generate_outro()
                sess["lines"].extend([l.to_dict() for l in outro])
                sess["running"] = False
                break
        time.sleep(random.uniform(2.8, 6.5))

    sess["thread"] = None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def log_message(self, format, *args):
        if os.environ.get("QUIET"):
            return
        super().log_message(format, *args)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/health":
            self._json({
                "ok": True,
                "app": "v8-supercars-dazza",
                "commentator": "dazza",
                "clip_app_id": APP_ID,
            })
        elif path == "/api/events":
            self._json({"events": list_events()})
        elif path == "/api/event":
            eid = qs.get("id", ["townsville-500-2026"])[0]
            ev = get_event(eid)
            self._json({"event": ev} if ev else {"error": "not found"}, 404 if not ev else 200)
        elif path == "/api/standings":
            self._json({"drivers": standings()})
        elif path == "/api/drivers":
            self._json({"drivers": list_drivers()})
        elif path == "/api/broadcast":
            self._json(get_broadcast_links())
        elif path == "/api/commentary":
            eid = qs.get("event_id", ["townsville-500-2026"])[0]
            since = float(qs.get("since", ["0"])[0])
            sess = get_session(eid)
            lines = [l for l in sess["lines"] if l["timestamp"] > since]
            self._json({
                "lines": lines,
                "running": sess["running"],
                "event_id": eid,
                "session": sess["session"],
                "leaderboard": sess.get("leaderboard", []),
            })
        elif path == "/api/tts/voices":
            self._json({"voices": list_voices(), "provider": "google_translate"})
        elif path == "/api/tts":
            text = qs.get("text", [""])[0]
            commentator = qs.get("commentator", ["dazza"])[0]
            audio, voice = synthesize(text, commentator)
            if not audio:
                self._json({"error": "tts_unavailable"}, 503)
                return
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(audio)))
            self.send_header("X-Voice-Locale", voice.get("locale", "en-au"))
            self.end_headers()
            self.wfile.write(audio)
        elif path == "/api/clips":
            self._json({"clips": list_clips(APP_ID), "app_id": APP_ID})
        elif path == "/api/podcast/feed.rss":
            base = f"http://{self.headers.get('Host', f'localhost:{PORT}')}"
            rss = generate_rss(APP_ID, base_url=base)
            data = rss.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/rss+xml; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif path == "/api/skill/dazza":
            skill_path = Path(__file__).parent / ".grok" / "skills" / "dazza" / "SKILL.md"
            if skill_path.exists():
                body = skill_path.read_text(encoding="utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.send_header("Content-Length", str(len(body.encode("utf-8"))))
                self.end_headers()
                self.wfile.write(body.encode("utf-8"))
            else:
                self._json({"error": "skill not found"}, 404)
        else:
            # PWA: serve index for clean paths
            if path in ("/", ""):
                self.path = "/index.html"
            return SimpleHTTPRequestHandler.do_GET(self)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            body = {}

        if path == "/api/start":
            eid = body.get("event_id", "townsville-500-2026")
            session_name = body.get("session", "Race 1")
            sess = get_session(eid)
            with _lock:
                if sess["running"]:
                    self._json({"ok": True, "already_running": True, "event_id": eid})
                    return
                sess["session"] = session_name
                sess["sim"].reset(event_id=eid, session=session_name)
                sess["running"] = True
                t = threading.Thread(target=commentary_loop, args=(eid,), daemon=True)
                sess["thread"] = t
                t.start()
            self._json({"ok": True, "event_id": eid, "session": session_name})
        elif path == "/api/stop":
            eid = body.get("event_id", "townsville-500-2026")
            sess = get_session(eid)
            sess["running"] = False
            self._json({"ok": True, "running": False})
        elif path == "/api/reset":
            eid = body.get("event_id", "townsville-500-2026")
            sess = get_session(eid)
            sess["running"] = False
            time.sleep(0.05)
            with _lock:
                sess["lines"] = []
                sess["leaderboard"] = []
                sess["sim"].reset(event_id=eid, session=sess.get("session", "Race 1"))
            self._json({"ok": True, "reset": True})
        elif path == "/api/clips":
            clip = body if body else {}
            saved = register_clip(
                APP_ID,
                text=clip.get("text") or clip.get("quote") or "",
                announcer=clip.get("announcer") or clip.get("commentator") or "dazza",
                commentator_name=clip.get("commentator_name") or clip.get("announcer_name") or "Dazza McCrackin",
                event_title=clip.get("event_title") or clip.get("event_label") or "Supercars",
                caption=clip.get("caption") or "",
            )
            self._json({"ok": True, "clip": saved})
        else:
            self._json({"error": "not found"}, 404)

    def _json(self, obj, status=200):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    # Ensure icons available under static/
    icons_src = Path(__file__).parent / "icons"
    icons_dst = STATIC_DIR / "icons"
    icons_dst.mkdir(parents=True, exist_ok=True)
    if icons_src.exists():
        for p in icons_src.glob("*.png"):
            target = icons_dst / p.name
            if not target.exists():
                target.write_bytes(p.read_bytes())

    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"V8 Supercars · DAZZA commentary → http://0.0.0.0:{PORT}")
    print(f"  PWA install: open on phone (same Wi‑Fi) → Add to Home Screen")
    print(f"  Clip Studio rebroadcast: run sports-clip-studio on :8790")
    print(f"  Skill: /.grok/skills/dazza  or  GET /api/skill/dazza")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
