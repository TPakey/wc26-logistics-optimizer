"""Erzeugt data/match_schedule.json für die FIFA WC 2026 (Gruppenphase + K.o.-Skelett).

PROVENIENZ / EHRLICHE EINORDNUNG
--------------------------------
- REAL (FIFA/Wikipedia, Stand 2026-06):
    * Matchday-Datumsfenster der Gruppenphase (MD1 11.–17.6., MD2 18.–23.6., MD3 24.–27.6.)
    * Round-Robin-Paarungsschema je Gruppe (MD1: 1v2,3v4 · MD2: 1v3,4v2 · MD3: 4v1,2v3)
    * K.o.-Runden-Datumsfenster (R32 28.6.–3.7., R16 4.–7.7., QF 9.–11.7., HF 14./15.7., 3.Platz 18.7., Finale 19.7.)
- MODELLANNAHME (bis zum Import der offiziellen Fixture-Liste):
    * konkrete Stadionzuordnung je Einzelspiel. FIFA clustert die Gruppen regional,
      um Reisen zu minimieren; wir bilden das ab, indem jede Gruppe einer Region
      zugeordnet wird und ihre 6 Spiele über die Stadien dieser Region rotieren.
      Ersetzbar durch tools/import_fifa_fixtures.py (Sprint-WC-2).

Aufruf:  python -m tools.build_wc_schedule
"""
import json
import itertools
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# Region-Venue-Pools (IDs gemäß data/host_cities.json)
REGION_VENUES = {
    "West": ["VAN", "SEA", "SFO", "LAX"],
    "Central": ["DAL", "HOU", "KAN", "MEX", "GDL", "MTY"],
    "East": ["NYNJ", "BOS", "PHL", "MIA", "ATL", "TOR"],
}

# Matchday-Datum je Gruppe (REAL — "Schedule by group", Wikipedia)
MD1_DATE = {"A": "2026-06-11", "B": "2026-06-12", "D": "2026-06-12", "C": "2026-06-13",
            "E": "2026-06-14", "F": "2026-06-14", "G": "2026-06-15", "H": "2026-06-15",
            "I": "2026-06-16", "J": "2026-06-16", "K": "2026-06-17", "L": "2026-06-17"}
MD2_DATE = {"A": "2026-06-18", "B": "2026-06-18", "C": "2026-06-19", "D": "2026-06-19",
            "E": "2026-06-20", "F": "2026-06-20", "G": "2026-06-21", "H": "2026-06-21",
            "I": "2026-06-22", "J": "2026-06-22", "K": "2026-06-23", "L": "2026-06-23"}
MD3_DATE = {"A": "2026-06-24", "B": "2026-06-24", "C": "2026-06-24", "D": "2026-06-25",
            "E": "2026-06-25", "F": "2026-06-25", "G": "2026-06-26", "H": "2026-06-26",
            "I": "2026-06-26", "J": "2026-06-27", "K": "2026-06-27", "L": "2026-06-27"}

# Round-Robin-Paarungen (Positionen 1..4 innerhalb der Gruppe) — REAL
PAIRINGS = {
    1: [(1, 2), (3, 4)],
    2: [(1, 3), (4, 2)],
    3: [(4, 1), (2, 3)],
}

# Gruppe -> Region (Modellannahme: gleichmäßige Verteilung über 3 Regionen)
GROUP_REGION = {
    "A": "Central", "B": "West", "C": "East", "D": "Central",
    "E": "East", "F": "West", "G": "East", "H": "Central",
    "I": "West", "J": "East", "K": "Central", "L": "West",
}

KNOCKOUT = [
    {"round": "R32", "window": ["2026-06-28", "2026-07-03"], "matches": 16},
    {"round": "R16", "window": ["2026-07-04", "2026-07-07"], "matches": 8},
    {"round": "QF", "window": ["2026-07-09", "2026-07-11"], "matches": 4},
    {"round": "SF", "window": ["2026-07-14", "2026-07-15"], "matches": 2},
    {"round": "3RD", "window": ["2026-07-18", "2026-07-18"], "matches": 1},
    {"round": "FINAL", "window": ["2026-07-19", "2026-07-19"], "matches": 1},
]


def load_teams():
    teams = json.loads((DATA / "teams.json").read_text())["teams"]
    by_group = {}
    for t in teams:
        by_group.setdefault(t["group"], []).append(t["id"])
    return by_group


def build():
    by_group = load_teams()
    matches = []
    md_dates = {1: MD1_DATE, 2: MD2_DATE, 3: MD3_DATE}
    venue_cycle = {r: itertools.cycle(v) for r, v in REGION_VENUES.items()}
    mid = 1
    for group in sorted(by_group):
        slots = by_group[group]  # Positionen 1..4 in Auslosungsreihenfolge
        region = GROUP_REGION[group]
        for md in (1, 2, 3):
            for (a, b) in PAIRINGS[md]:
                matches.append({
                    "match_id": f"M{mid:03d}",
                    "stage": "group",
                    "group": group,
                    "matchday": md,
                    "date": md_dates[md][group],
                    "home": slots[a - 1],
                    "away": slots[b - 1],
                    "venue": next(venue_cycle[region]),
                    "venue_source": "model_region_cluster",
                })
                mid += 1
    schedule = {
        "_source": "Gruppenphase: Daten+Paarungen REAL (FIFA/Wikipedia 2026-06); "
                   "Stadionzuordnung MODELLANNAHME (regionales Clustering). "
                   "K.o.-Phase: Datumsfenster REAL, Teilnehmer/Venues offen.",
        "tournament": "FIFA World Cup 2026",
        "group_matches": matches,
        "knockout_skeleton": KNOCKOUT,
        "counts": {"group": len(matches), "knockout": sum(k["matches"] for k in KNOCKOUT),
                   "total": len(matches) + sum(k["matches"] for k in KNOCKOUT)},
    }
    out = DATA / "match_schedule.json"
    out.write_text(json.dumps(schedule, ensure_ascii=False, indent=2))
    print(f"geschrieben: {out}  ({len(matches)} Gruppenspiele, "
          f"{schedule['counts']['total']} Spiele gesamt)")


if __name__ == "__main__":
    build()
