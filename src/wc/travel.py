"""Reiseberechnung je Team auf Basis der Basislager-Zuordnung.

Modell (Gruppenphase): Das Team bezieht ein Basislager (eine der 16
Gastgeberstädte) und reist je Gruppenspiel zum Spielort und zurück
(Round-Trip — Standardverhalten von Nationalteams mit festem Camp).
Spielt das Team in seiner Basislager-Stadt, entsteht keine Flugreise (0 km)
— diese Idealisierung begünstigt optimierte Camps ggü. realen FIFA-Camps,
siehe Hinweis in tools/compare_vs_fifa.py.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Dict, List

from .geo import City, leg, co2_kg, travel_cost_usd, LOCAL_TRANSFER_KM


@dataclass
class TeamTravel:
    team_id: str
    base_camp: str
    km: float
    hours: float
    tz_hops: int
    co2_kg: float
    cost_usd: float
    n_flights: int


def _d(s: str) -> date:
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def compute_team_travel(team_id: str, base_camp: str,
                        venues: List[tuple], cities: Dict[str, City]) -> TeamTravel:
    base = cities[base_camp]
    km = hours = 0.0
    tz = flights = 0
    for dt, v in venues:
        lg = leg(base, cities[v], _d(dt))
        if lg.km > 0:                      # anderer Spielort: Charter Round-Trip
            km += 2 * lg.km
            hours += 2 * lg.total_hours
            tz += 2 * lg.timezone_hops
            flights += 2
        else:                              # Basislager == Spielort-Stadt: nur Local-Transfer
            km += LOCAL_TRANSFER_KM
    return TeamTravel(team_id, base_camp, km, hours, tz,
                      co2_kg(km), travel_cost_usd(km), flights)


def all_travel(assignment: Dict[str, str], team_venues: Dict[str, List[tuple]],
               cities: Dict[str, City]) -> Dict[str, TeamTravel]:
    """assignment: team_id -> base_camp_id. Liefert TeamTravel je Team."""
    return {tid: compute_team_travel(tid, base, team_venues.get(tid, []), cities)
            for tid, base in assignment.items()}
