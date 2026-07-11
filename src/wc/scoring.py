"""Multi-Objective-Scoring der Basislager-Zuordnung.

DREI Zielgrößen (alle als Kosten, kleiner = besser):

  reise   Team-Reiselogistik: Gesamt-km aller Teams + Jetlag (Zeitzonen-Hops,
          in km-Äquivalent). Die mit Abstand dominante Logistik-Größe.
  markt   Standort-Präferenz: Summe (1 − Stadionkapazität_der_Basislager-Stadt
          / max. Kapazität). Belohnt Basislager in großen Gastgeber-Märkten.
          HINWEIS: das ist eine reine Standort-Präferenz, KEINE belastbare
          Fan-/Broadcast-Reichweite (Spiele finden an den festen Spielorten statt).
  ops     Volunteer/Ops-Last: Überkonzentration von Teams pro Basislager-Stadt
          (quadratische Strafe über einer weichen Kapazität).

CO2 ist KEINE eigene Achse: CO2 = Gesamt-km × Faktor (exakt kollinear zu km).
CO2 (t) und Kosten (Mio$) werden nur als abgeleitete KPI mitgeführt, nicht
optimiert. Siehe docs/AUDIT_2026-06-26.md (P1.4) und docs/HANDOVER_WC_PORT.md.

Aggregiert wird gewichtet über ein Profil (src/wc/profiles.py).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict

from .geo import City
from .travel import TeamTravel
from .loader import Team, DATA

# Markt-/Reichweiten-Größe je Gastgeberstadt (echte Daten, data/host_market.json):
# US = Nielsen-DMA-belegt, Größe = Metropolregion (Mio.) als konsistenter Proxy.
_MARKET_MIO = {cid: v["metro_mio"]
               for cid, v in json.loads((DATA / "host_market.json").read_text())["cities"].items()}

# Jetlag in km-Äquivalent (Teil der Reise-Dimension)
JETLAG_KM_EQUIV = 250.0
# Ops: weiche Kapazität je Basislager-Stadt; darüber quadratische Strafe.
# 48 Teams / 16 Städte = im Schnitt 3 Teams/Stadt -> 3 ist die gleichmäßige Auslastung.
OPS_SOFT_CAPACITY = 3
OPS_OVERLOAD_PENALTY = 4000.0  # km-Äquivalent je Team über Kapazität (quadratisch)


@dataclass
class Scores:
    reise: float          # Zielgröße 1
    markt: float          # Zielgröße 2 (Standort-Präferenz, kein Fan/Broadcast-Wert)
    ops: float            # Zielgröße 3
    total_km: float       # KPI
    total_co2_t: float    # KPI (= total_km × Faktor; keine eigene Achse)
    total_cost_musd: float  # KPI

    def as_dict(self) -> dict:
        return {
            "reise": round(self.reise, 1),
            "markt": round(self.markt, 1),
            "ops": round(self.ops, 1),
            "total_km": round(self.total_km, 0),
            "total_co2_t": round(self.total_co2_t, 1),
            "total_cost_musd": round(self.total_cost_musd, 2),
        }


def max_city_load(assignment: Dict[str, str]) -> int:
    """Maximale Anzahl Teams in einer einzigen Camp-Stadt."""
    counts: Dict[str, int] = {}
    for base in assignment.values():
        counts[base] = counts.get(base, 0) + 1
    return max(counts.values()) if counts else 0


def is_feasible(assignment: Dict[str, str], cap: int) -> bool:
    """Harte Kapazitäts-Constraint: keine Stadt mit mehr als `cap` Teams."""
    return max_city_load(assignment) <= cap


def market_scores(cities: Dict[str, City]) -> Dict[str, float]:
    """Marktgröße je Stadt = Metropolregion-Größe (echte Daten, auf max normiert).
    Größer = größerer Markt. Fallback Stadionkapazität, falls Stadt nicht gelistet."""
    mio = {cid: _MARKET_MIO.get(cid) for cid in cities}
    if all(v is not None for v in mio.values()):
        mx = max(mio.values())
        return {cid: v / mx for cid, v in mio.items()}
    cap_max = max(c.capacity for c in cities.values())   # Fallback
    return {cid: c.capacity / cap_max for cid, c in cities.items()}


def score(assignment: Dict[str, str], travel: Dict[str, TeamTravel],
          teams: Dict[str, Team], cities: Dict[str, City]) -> Scores:
    total_km = sum(t.km for t in travel.values())
    total_tz = sum(t.tz_hops for t in travel.values())
    total_co2 = sum(t.co2_kg for t in travel.values())
    total_cost = sum(t.cost_usd for t in travel.values())

    reise = total_km + total_tz * JETLAG_KM_EQUIV

    market = market_scores(cities)
    markt = sum((1.0 - market[base]) for base in assignment.values()) * 1000.0

    counts: Dict[str, int] = {}
    for base in assignment.values():
        counts[base] = counts.get(base, 0) + 1
    ops = sum(OPS_OVERLOAD_PENALTY * (n - OPS_SOFT_CAPACITY) ** 2
              for n in counts.values() if n > OPS_SOFT_CAPACITY)

    return Scores(reise, markt, ops,
                  total_km, total_co2 / 1000.0, total_cost / 1e6)
