"""DAZZA commentary engine — race moments → bogan lines."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from . import dazza_lines as lines
from .race import get_event


@dataclass
class CommentaryLine:
    text: str
    commentator: str = lines.DAZZA
    commentator_name: str = "Dazza McCrackin"
    color: str = "#ff6b00"
    event_type: str = "banter"
    lap: str = ""
    score: str = ""
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "commentator": self.commentator,
            "commentator_name": self.commentator_name,
            "color": self.color,
            "event_type": self.event_type,
            "event_label": self.event_type,
            "lap": self.lap,
            "score": self.score,
            "timestamp": self.timestamp,
        }


class CommentaryEngine:
    def __init__(self):
        self._event_id = "townsville-500-2026"
        self._session = "Race 1"

    def set_event(self, event_id: str, session: str = "Race 1"):
        self._event_id = event_id
        self._session = session

    def _wrap(self, text: str, event_type: str, lap: str = "", score: str = "") -> CommentaryLine:
        info = lines.COMMENTATORS[lines.DAZZA]
        return CommentaryLine(
            text=text,
            commentator=lines.DAZZA,
            commentator_name=info["name"],
            color=info["color"],
            event_type=event_type,
            lap=lap,
            score=score,
        )

    def generate_session_start(self, event_id: str | None = None, session: str | None = None) -> list[CommentaryLine]:
        eid = event_id or self._event_id
        sess = session or self._session
        self.set_event(eid, sess)
        event = get_event(eid) or {}
        name = event.get("name", "Supercars")
        venue = event.get("venue", "the track")
        intro = lines.pick(lines.INTROS, event=name, venue=venue)
        second = f"Session: {sess}. Stand by for pure V8 chaos."
        return [
            self._wrap(intro, "intro"),
            self._wrap(second, "intro"),
        ]

    def generate_from_moment(self, moment: dict) -> list[CommentaryLine]:
        kind = moment.get("kind", "banter")
        lap = str(moment.get("lap", ""))
        score = moment.get("score", "")
        leader = lines.nick(moment.get("leader", "the leader"))
        attacker = lines.nick(moment.get("attacker", "someone"))
        defender = lines.nick(moment.get("defender", "someone else"))
        driver = lines.nick(moment.get("driver", moment.get("leader", "a legend")))

        text = ""
        if kind == "green":
            text = lines.pick(lines.GREEN_FLAG)
        elif kind == "overtake":
            text = lines.pick(lines.OVERTAKE, attacker=attacker, defender=defender)
            text += f" Through {lines.pick(lines.CORNERS)}!"
        elif kind == "contact":
            text = lines.pick(lines.CONTACT)
        elif kind == "safety_car":
            text = lines.pick(lines.SAFETY_CAR)
        elif kind == "pit":
            text = lines.pick(lines.PIT_STOP, driver=driver)
        elif kind == "fast_lap":
            text = lines.pick(lines.FAST_LAP, driver=driver)
        elif kind == "leader":
            text = lines.pick(lines.LEADER, driver=leader)
        elif kind == "last_lap":
            text = lines.pick(lines.LAST_LAP)
        elif kind == "chequered":
            text = lines.pick(lines.CHEQUERED, driver=leader)
        elif kind == "practice":
            text = lines.pick(lines.PRACTICE)
        elif kind == "quali":
            text = lines.pick(lines.QUALI)
        else:
            text = lines.random_banter()

        results = [self._wrap(text, kind, lap=lap, score=score)]

        # occasional double-up banter
        if kind in ("overtake", "contact", "chequered") and __import__("random").random() < 0.35:
            results.append(self._wrap(lines.random_banter(), "banter", lap=lap, score=score))

        return results

    def generate_outro(self) -> list[CommentaryLine]:
        return [self._wrap(lines.pick(lines.OUTROS), "outro")]
