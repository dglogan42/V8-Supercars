"""Parody events + demo race simulator for DAZZA commentary (no licensed media)."""

from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass, field
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def _load_json(name: str, default):
    path = DATA_DIR / name
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


DRIVERS_DEFAULT = [
    {"name": "Brick Feeney", "number": 88, "team": "Energy Drink Racing"},
    {"name": "Will Brownie", "number": 888, "team": "Energy Drink Racing"},
    {"name": "Cam Waterslide", "number": 6, "team": "Monster Mash Motors"},
    {"name": "Matt Payne-Day", "number": 19, "team": "Oil Slick Outfit"},
    {"name": "Brodie Cost-a-cheeky", "number": 17, "team": "Servo Shock Squad"},
    {"name": "Kai Allen-wrench", "number": 26, "team": "Oil Slick Outfit"},
    {"name": "Chaz Mozzarella", "number": 25, "team": "Green Machine Gang"},
    {"name": "Anton De Pastry", "number": 11, "team": "Servo Shock Squad"},
    {"name": "Tom Randlebar", "number": 55, "team": "Monster Mash Motors"},
    {"name": "Dave Reynolds-wrap", "number": 20, "team": "Tradie Beer Brigade"},
]

EVENTS_DEFAULT = [
    {
        "id": "townsville-500-2026",
        "name": "Tropical Street 500",
        "round": 7,
        "venue": "Northern Street Circuit (fan)",
        "dates": "10–12 Jul 2026",
        "status": "live",
        "sessions": ["Practice", "Qualifying", "Race 1", "Race 2"],
        "broadcast": ["Local rebroadcast", "Clip Studio"],
        "headline": "Why this street scrap is the round of the year (so far)",
        "image": "assets/event-live.jpg",
    },
    {
        "id": "darwin-2026",
        "name": "Tropical Triple",
        "round": 6,
        "venue": "Hidden Valley-style loop (fan)",
        "dates": "Jun 2026",
        "status": "complete",
        "sessions": ["Practice", "Qualifying", "Race 1", "Race 2", "Race 3"],
        "broadcast": ["Local rebroadcast", "Clip Studio"],
        "headline": "Tropical heat, soft walls, hard racing",
        "image": "assets/event-tropics.jpg",
    },
    {
        "id": "bathurst-1000-2026",
        "name": "The Mountain Enduro",
        "round": 11,
        "venue": "Mountain Circuit (fan)",
        "dates": "Oct 2026",
        "status": "upcoming",
        "sessions": ["Practice", "Qualifying", "The Top Ten Scrap", "The Great Race"],
        "broadcast": ["Local rebroadcast", "Clip Studio"],
        "headline": "The mountain is coming — pack the esky",
        "image": "assets/event-mountain.jpg",
    },
    {
        "id": "adelaide-500-2026",
        "name": "Street Fight Opener",
        "round": 1,
        "venue": "Southern Street Circuit (fan)",
        "dates": "Feb 2026",
        "status": "complete",
        "sessions": ["Practice", "Qualifying", "Race 1", "Race 2"],
        "broadcast": ["Local rebroadcast", "Clip Studio"],
        "headline": "Street fight season opener",
        "image": "assets/event-street.jpg",
    },
    {
        "id": "gold-coast-500-2026",
        "name": "Coastal Concrete 500",
        "round": 12,
        "venue": "Surf Street Circuit (fan)",
        "dates": "Oct 2026",
        "status": "upcoming",
        "sessions": ["Practice", "Qualifying", "Race 1", "Race 2"],
        "broadcast": ["Local rebroadcast", "Clip Studio"],
        "headline": "Concrete walls and beach vibes",
        "image": "assets/event-coast.jpg",
    },
]


def list_events() -> list[dict]:
    data = _load_json("calendar.json", {"events": EVENTS_DEFAULT})
    return data.get("events", EVENTS_DEFAULT)


def get_event(event_id: str) -> dict | None:
    for e in list_events():
        if e["id"] == event_id:
            return e
    return None


def list_drivers() -> list[dict]:
    data = _load_json("drivers.json", {"drivers": DRIVERS_DEFAULT})
    return data.get("drivers", DRIVERS_DEFAULT)


def standings() -> list[dict]:
    data = _load_json("standings.json", None)
    if data and data.get("drivers"):
        return data["drivers"]
    base = list_drivers()
    pts = [1480, 1390, 1375, 1206, 1187, 1171, 1102, 1044, 990, 945]
    out = []
    for i, d in enumerate(base):
        out.append({
            "pos": i + 1,
            "name": d["name"],
            "number": d["number"],
            "team": d["team"],
            "points": pts[i] if i < len(pts) else max(100, 900 - i * 40),
        })
    return out


@dataclass
class RaceSimulator:
    """Generates random race 'moments' for live DAZZA feed."""

    event_id: str = "townsville-500-2026"
    session: str = "Race 1"
    lap: int = 0
    total_laps: int = 88
    order: list[str] = field(default_factory=list)
    _tick: int = 0

    def __post_init__(self):
        drivers = list_drivers()
        names = [d["name"] for d in drivers]
        random.shuffle(names)
        self.order = names
        event = get_event(self.event_id)
        name = (event or {}).get("name", "")
        if "Mountain" in name:
            self.total_laps = 161
        elif "Street 500" in name or "Tropical Street" in name:
            self.total_laps = 88
        else:
            self.total_laps = random.choice([39, 48, 55, 70, 88])

    def reset(self, event_id: str | None = None, session: str | None = None):
        if event_id:
            self.event_id = event_id
        if session:
            self.session = session
        self.lap = 0
        self._tick = 0
        self.__post_init__()

    def next_moment(self) -> dict:
        self._tick += 1
        if self.session.lower().startswith("practice"):
            kind = random.choices(
                ["practice", "fast_lap", "banter", "pit"],
                weights=[4, 2, 3, 1],
            )[0]
        elif self.session.lower().startswith("qual"):
            kind = random.choices(
                ["quali", "fast_lap", "banter"],
                weights=[4, 3, 2],
            )[0]
        else:
            if self.lap == 0 and self._tick == 1:
                kind = "green"
            elif self.lap >= self.total_laps - 1:
                kind = random.choice(
                    ["last_lap", "chequered"]
                    if self.lap >= self.total_laps
                    else ["last_lap", "overtake"]
                )
            else:
                kind = random.choices(
                    ["overtake", "leader", "contact", "safety_car", "pit", "fast_lap", "banter"],
                    weights=[3, 2, 1, 1, 2, 2, 3],
                )[0]
            if kind not in ("banter", "safety_car") and random.random() < 0.55:
                self.lap = min(self.total_laps, self.lap + 1)

        leader = self.order[0]
        second = self.order[1] if len(self.order) > 1 else leader
        attacker = random.choice(self.order[1:4]) if len(self.order) > 3 else second
        defender = (
            self.order[self.order.index(attacker) - 1]
            if attacker in self.order and self.order.index(attacker) > 0
            else leader
        )

        if kind == "overtake" and attacker in self.order and defender in self.order:
            ai, di = self.order.index(attacker), self.order.index(defender)
            if ai > di:
                self.order[ai], self.order[di] = self.order[di], self.order[ai]

        if kind == "chequered":
            self.lap = self.total_laps

        return {
            "kind": kind,
            "lap": self.lap,
            "total_laps": self.total_laps,
            "session": self.session,
            "event_id": self.event_id,
            "leader": self.order[0],
            "attacker": attacker,
            "defender": defender,
            "driver": random.choice(self.order[:5]),
            "order": list(self.order[:8]),
            "timestamp": time.time(),
            "score": f"L{self.lap}/{self.total_laps} · P1 {self.order[0]}",
        }
