"""Importer: liest die offizielle FIFA-Fixture-Liste (data/fifa_fixtures_official.json,
Slot-Format) und erzeugt daraus data/match_schedule.json mit ECHTEN Stadien je Spiel.

Ablauf:
  1. Offizielle Liste einlesen (Gruppenspiele + K.o.-Slot-Struktur).
  2. Gruppen-Slots (z.B. "A1".."L4") -> echte Team-IDs auflösen
     (Position 1..4 = Auslosungsreihenfolge je Gruppe aus teams.json).
  3. Venue je Spiel übernehmen. Fehlt ein Gruppen-Venue (null), wird transparent
     auf das regionale Cluster-Modell zurückgegriffen (mit Warnung + Zähler).
  4. K.o.-Spiele als Slot-Platzhalter (Teams erst nach Ergebnissen bekannt) mit
     echter Runde/Datum/Venue, soweit offiziell vorhanden.
  5. Validieren (72 Gruppenspiele, jedes Team genau 3) und match_schedule.json schreiben.

Sobald die offizielle Venue-Liste vollständig in fifa_fixtures_official.json steht,
liefert dieser Lauf einen 100% echten Spielplan — ohne Codeänderung.

Aufruf:  python -m tools.import_fifa_fixtures
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# Regionales Cluster-Fallback (nur für Gruppen-Spiele ohne offizielles Venue)
REGION_VENUES = {
    "West": ["VAN", "SEA", "SFO", "LAX"],
    "Central": ["DAL", "HOU", "KAN", "MEX", "GDL", "MTY"],
    "East": ["NYNJ", "BOS", "PHL", "MIA", "ATL", "TOR"],
}
GROUP_REGION = {"A": "Central", "B": "West", "C": "East", "D": "Central",
                "E": "East", "F": "West", "G": "East", "H": "Central",
                "I": "West", "J": "East", "K": "Central", "L": "West"}


def group_slot_map():
    """Position 1..4 je Gruppe -> Team-ID (Reihenfolge in teams.json = Auslosung)."""
    teams = json.loads((DATA / "teams.json").read_text())["teams"]
    by_group = {}
    for t in teams:
        by_group.setdefault(t["group"], []).append(t["id"])
    return {f"{g}{i+1}": ids[i] for g, ids in by_group.items() for i in range(len(ids))}


def run():
    official = json.loads((DATA / "fifa_fixtures_official.json").read_text())
    slot2team = group_slot_map()
    fallback_cycle = {r: itertools.cycle(v) for r, v in REGION_VENUES.items()}

    group_matches = []
    fallback_count = 0
    for m in sorted(official["group"], key=lambda x: x["match"]):
        g = m["group"]
        venue = m["venue"]
        source = "fifa_official"
        if not venue:
            venue = next(fallback_cycle[GROUP_REGION[g]])
            source = "model_region_cluster"
            fallback_count += 1
        group_matches.append({
            "match_id": f"M{m['match']:03d}", "stage": "group", "group": g,
            "matchday": m["matchday"], "date": m["date"],
            "home": slot2team[m["home_slot"]], "away": slot2team[m["away_slot"]],
            "venue": venue, "venue_source": source,
        })

    knockout = []
    for m in sorted(official["knockout"], key=lambda x: x["match"]):
        knockout.append({
            "match_id": f"M{m['match']:03d}", "stage": "knockout", "round": m["round"],
            "date": m.get("date"), "venue": m.get("venue"),
            "home_slot": m["home_slot"], "away_slot": m["away_slot"],
            "venue_source": "fifa_official" if m.get("venue") else "tbd",
        })

    # Validierung
    assert len(group_matches) == 72, f"erwartet 72 Gruppenspiele, {len(group_matches)}"
    appearances = {}
    for gm in group_matches:
        for t in (gm["home"], gm["away"]):
            appearances[t] = appearances.get(t, 0) + 1
    bad = {t: n for t, n in appearances.items() if n != 3}
    assert not bad, f"Teams mit != 3 Gruppenspielen: {bad}"

    official_venues = sum(1 for gm in group_matches if gm["venue_source"] == "fifa_official")
    schedule = {
        "_source": "Importiert via tools/import_fifa_fixtures aus data/fifa_fixtures_official.json. "
                   f"Gruppen-Venues: {official_venues}/72 offiziell, {fallback_count}/72 Cluster-Fallback. "
                   "K.o.-Slot-Struktur offiziell; K.o.-Venues offiziell soweit veröffentlicht.",
        "tournament": "FIFA World Cup 2026",
        "group_matches": group_matches,
        "knockout": knockout,
        "counts": {"group": len(group_matches), "knockout": len(knockout),
                   "total": len(group_matches) + len(knockout)},
        "venue_provenance": {"group_official": official_venues,
                             "group_model_fallback": fallback_count},
    }
    out = DATA / "match_schedule.json"
    out.write_text(json.dumps(schedule, ensure_ascii=False, indent=2))
    print(f"geschrieben: {out}")
    print(f"  Gruppenspiele: 72  | offizielle Venues: {official_venues}  | "
          f"Cluster-Fallback: {fallback_count}")
    print(f"  K.o.-Spiele:   {len(knockout)} (Slot-Struktur offiziell)")
    if fallback_count:
        print(f"  HINWEIS: {fallback_count} Gruppen-Venues noch Modell. Offizielle Stadien in "
              f"data/fifa_fixtures_official.json eintragen und neu laufen lassen -> 100% echt.")


if __name__ == "__main__":
    run()
