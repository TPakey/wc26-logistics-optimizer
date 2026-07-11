"""Lädt die WC-2026-Stammdaten (Städte, Teams, Spielplan)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from .geo import City

DATA = Path(__file__).resolve().parent.parent.parent / "data"


@dataclass(frozen=True)
class Team:
    id: str
    name: str
    group: str
    confederation: str
    host: bool


@dataclass(frozen=True)
class Match:
    match_id: str
    stage: str
    group: str
    matchday: int
    date: str
    home: str
    away: str
    venue: str


def load_cities(path: Path = DATA / "host_cities.json") -> Dict[str, City]:
    raw = json.loads(path.read_text())["cities"]
    return {c["id"]: City(c["id"], c["city"], c["country"], c["region"],
                          c["stadium"], c["capacity"], c["lat"], c["lon"],
                          c["timezone"], c["roof"]) for c in raw}


def load_teams(path: Path = DATA / "teams.json") -> Dict[str, Team]:
    raw = json.loads(path.read_text())["teams"]
    teams = {t["id"]: Team(t["id"], t["name"], t["group"], t["confederation"],
                           bool(t.get("host"))) for t in raw}
    assert len(teams) == 48, f"erwartet 48 Teams, gefunden {len(teams)}"
    return teams


def load_matches(path: Path = DATA / "match_schedule.json") -> List[Match]:
    raw = json.loads(path.read_text())["group_matches"]
    return [Match(m["match_id"], m["stage"], m["group"], m["matchday"],
                  m["date"], m["home"], m["away"], m["venue"]) for m in raw]


def team_venues(matches: List[Match]) -> Dict[str, List[tuple]]:
    """Mappt Team-ID -> Liste (date, venue_id) ihrer Gruppenspiele (chronologisch)."""
    out: Dict[str, List[tuple]] = {}
    for m in matches:
        for tid in (m.home, m.away):
            out.setdefault(tid, []).append((m.date, m.venue))
    for tid in out:
        out[tid].sort()
    return out
