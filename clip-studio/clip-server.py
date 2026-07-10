#!/usr/bin/env python3
"""Sports Clip Studio server — TTS, clips, podcast RSS, Openrestream + feed push.

Usage:
  python3 clip-server.py
  OPENRESTREAM_URL=http://127.0.0.1:3847 python3 clip-server.py

  # Serves UI + APIs on :8790
"""

from __future__ import annotations

import json
import os
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).parent))

from clips_api import configure_podcast, generate_rss, list_clips, register_clip
from feed_push import build_rtmp_url, ffmpeg_available, push_status, start_push, stop_push
from openrestream_bridge import (
    create_stream,
    go_live,
    health,
    list_channels,
    list_streams,
    obs_config,
    start_restream,
    stop_stream,
)
from tts_proxy import synthesize

PORT = int(os.environ.get("CLIP_PORT", os.environ.get("PORT", "8790")))
APP_ID = os.environ.get("CLIP_APP_ID", "sports-clip-studio")
PODCAST_TITLE = os.environ.get("CLIP_PODCAST_TITLE", "Sports Clip Studio — Live Clips")
PODCAST_DESC = os.environ.get(
    "CLIP_PODCAST_DESC",
    "Commentary clips + Openrestream rebroadcast for local OBS.",
)
PODCAST_AUTHOR = os.environ.get("CLIP_PODCAST_AUTHOR", "Sports Clip Studio")
OPENRESTREAM_URL = os.environ.get("OPENRESTREAM_URL", "http://127.0.0.1:3847").rstrip("/")
ROOT = Path(__file__).parent.resolve()

configure_podcast(APP_ID, PODCAST_TITLE, PODCAST_DESC, PODCAST_AUTHOR)


class ClipHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _base_from_request(self) -> str:
        return (
            self.headers.get("X-Openrestream-Url")
            or parse_qs(urlparse(self.path).query).get("base", [OPENRESTREAM_URL])[0]
        ).rstrip("/")

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        path = parsed.path

        if path == "/api/tts":
            text = qs.get("text", [""])[0]
            announcer = qs.get("announcer", ["default"])[0]
            locale = qs.get("locale", [None])[0]
            audio = synthesize(text, announcer, locale)
            if audio:
                self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg")
                self.send_header("Content-Length", str(len(audio)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(audio)
            else:
                self._json({"error": "TTS failed"}, 502)
            return

        if path == "/api/clips":
            self._json({"clips": list_clips(APP_ID), "app_id": APP_ID})
            return

        if path == "/api/podcast/feed.rss":
            host = self.headers.get("Host", f"localhost:{PORT}")
            body = generate_rss(APP_ID, f"http://{host}").encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/rss+xml; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/openrestream/health":
            base = self._base_from_request()
            result = health(base)
            result["openrestreamUrl"] = base
            result["proxy"] = True
            self._json(result, 200 if result.get("ok") else 502)
            return

        if path == "/api/openrestream/obs/config":
            base = self._base_from_request()
            stream_id = qs.get("streamId", [None])[0]
            result = obs_config(base, stream_id)
            status = 200 if "server" in result or "ingest" in str(result) else 502
            if result.get("error"):
                status = 404 if "No stream" in result.get("error", "") else 502
            self._json(result, status)
            return

        if path == "/api/openrestream/streams":
            self._json(list_streams(self._base_from_request()))
            return

        if path == "/api/openrestream/channels":
            self._json(list_channels(self._base_from_request()))
            return

        if path == "/api/feed/status":
            job = qs.get("jobId", [None])[0]
            self._json(push_status(job))
            return

        if path == "/api/integration":
            self._json(
                {
                    "app": "sports-clip-studio",
                    "openrestreamUrl": OPENRESTREAM_URL,
                    "ffmpeg": ffmpeg_available(),
                    "obs": {
                        "docs": "https://github.com/dglogan42/Openrestream/blob/main/obs/INSTALL.md",
                        "script": "obs/openrestream.lua in Openrestream repo",
                    },
                    "endpoints": [
                        "/api/openrestream/health",
                        "/api/openrestream/obs/config",
                        "/api/feed/push",
                        "/api/feed/stop",
                    ],
                }
            )
            return

        if path == "/":
            self.path = "/index.html"
            return super().do_GET()

        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = {}

        base = (data.get("base") or self._base_from_request()).rstrip("/")

        if path == "/api/clips":
            clip = register_clip(
                APP_ID,
                text=data.get("text", ""),
                announcer=data.get("announcer", "default"),
                commentator_name=data.get("commentator_name", "Announcer"),
                event_title=data.get("event_title", PODCAST_TITLE),
                caption=data.get("caption", ""),
            )
            host = self.headers.get("Host", f"localhost:{PORT}")
            self._json({"clip": clip, "feed_url": f"http://{host}/api/podcast/feed.rss"})
            return

        # Openrestream proxy mutations
        if path == "/api/openrestream/streams":
            result = create_stream(
                title=data.get("title", "Sports Clip Studio Live"),
                channel_ids=data.get("channelIds") or [],
                notes=data.get("notes", "Sports Clip Studio"),
                base=base,
            )
            self._json(result, 201 if result.get("id") else 502)
            return

        if path.startswith("/api/openrestream/streams/") and path.endswith("/go-live"):
            stream_id = path.split("/")[4]
            result = go_live(
                stream_id,
                await_ingest=bool(data.get("awaitIngest", True)),
                base=base,
            )
            self._json(result, 200 if result.get("ok") else 502)
            return

        if path.startswith("/api/openrestream/streams/") and path.endswith("/start-restream"):
            stream_id = path.split("/")[4]
            result = start_restream(stream_id, base=base)
            self._json(result, 200 if result.get("ok") else 502)
            return

        if path.startswith("/api/openrestream/streams/") and path.endswith("/stop"):
            stream_id = path.split("/")[4]
            result = stop_stream(stream_id, base=base)
            self._json(result, 200 if result.get("ok") else 502)
            return

        if path == "/api/feed/push":
            server = data.get("server") or ""
            key = data.get("key") or ""
            if not server or not key:
                # try fetch from openrestream
                cfg = obs_config(base, data.get("streamId"))
                server = server or cfg.get("server", "")
                key = key or cfg.get("key", "")
            if not server or not key:
                self._json(
                    {
                        "ok": False,
                        "error": "Missing OBS server/key — create a stream in Openrestream first",
                    },
                    400,
                )
                return
            try:
                rtmp = build_rtmp_url(server, key)
            except ValueError as e:
                self._json({"ok": False, "error": str(e)}, 400)
                return
            job_id = data.get("jobId") or data.get("streamId") or "sports-feed"
            result = start_push(
                job_id=job_id,
                rtmp_url=rtmp,
                source=data.get("source"),
                mode=data.get("mode") or "test",
            )
            self._json(result, 200 if result.get("ok") else 502)
            return

        if path == "/api/feed/stop":
            job_id = data.get("jobId") or "sports-feed"
            result = stop_push(job_id)
            self._json(result, 200 if result.get("ok") else 404)
            return

        self.send_error(404)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header(
            "Access-Control-Allow-Headers",
            "Content-Type, X-Openrestream-Url",
        )
        self.end_headers()

    def _json(self, data: dict, status: int = 200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    print(
        f"""
 ╔══════════════════════════════════════════════════════════╗
 ║  Sports Clip Studio + Openrestream / OBS bridge          ║
 ╠══════════════════════════════════════════════════════════╣
 ║  Studio UI   http://localhost:{PORT:<28}║
 ║  Openrestream {OPENRESTREAM_URL:<40}║
 ║  FFmpeg      {'yes' if ffmpeg_available() else 'NO — install for feed push':<40}║
 ║  APIs        /api/openrestream/*  /api/feed/*            ║
 ╚══════════════════════════════════════════════════════════╝
"""
    )
    HTTPServer(("0.0.0.0", PORT), ClipHandler).serve_forever()


if __name__ == "__main__":
    main()
