"""Trägt die ECHTEN Gruppen-Stadien (Quelle: ESPN-Spielplan, gerendert via Browser,
abgeglichen 2026-06) in data/fifa_fixtures_official.json ein — gematcht über die
Teampaarung (ungeordnet). Danach: python -m tools.import_fifa_fixtures.

Stadt -> host_cities-ID:
  Mexico City=MEX, Guadalajara=GDL, Monterrey/Guadalupe=MTY, Arlington=DAL,
  Houston=HOU, Kansas City=KAN, Santa Clara=SFO, Inglewood=LAX, Seattle=SEA,
  Vancouver=VAN, Foxborough=BOS, Miami Gardens=MIA, Atlanta=ATL, Toronto=TOR,
  Philadelphia=PHL, East Rutherford=NYNJ
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# (TeamA, TeamB, Venue) — Reihenfolge egal; Venue = host_cities-ID
VENUES = [
    # Matchday 1
    ("MEX", "RSA", "MEX"), ("KOR", "CZE", "GDL"), ("CAN", "BIH", "TOR"),
    ("USA", "PAR", "LAX"), ("QAT", "SUI", "SFO"), ("BRA", "MAR", "NYNJ"),
    ("HAI", "SCO", "BOS"), ("AUS", "TUR", "VAN"), ("GER", "CUW", "HOU"),
    ("NED", "JPN", "DAL"), ("CIV", "ECU", "PHL"), ("SWE", "TUN", "MTY"),
    ("ESP", "CPV", "ATL"), ("BEL", "EGY", "SEA"), ("KSA", "URU", "MIA"),
    ("IRN", "NZL", "LAX"), ("FRA", "SEN", "NYNJ"), ("IRQ", "NOR", "BOS"),
    ("ARG", "ALG", "KAN"), ("AUT", "JOR", "SFO"), ("POR", "COD", "HOU"),
    ("ENG", "CRO", "DAL"), ("GHA", "PAN", "TOR"), ("UZB", "COL", "MEX"),
    # Matchday 2
    ("CZE", "RSA", "ATL"), ("SUI", "BIH", "LAX"), ("CAN", "QAT", "VAN"),
    ("MEX", "KOR", "GDL"), ("USA", "AUS", "SEA"), ("SCO", "MAR", "BOS"),
    ("BRA", "HAI", "PHL"), ("TUR", "PAR", "SFO"), ("NED", "SWE", "HOU"),
    ("GER", "CIV", "TOR"), ("ECU", "CUW", "KAN"), ("TUN", "JPN", "MTY"),
    ("ESP", "KSA", "ATL"), ("BEL", "IRN", "LAX"), ("URU", "CPV", "MIA"),
    ("NZL", "EGY", "VAN"), ("ARG", "AUT", "DAL"), ("FRA", "IRQ", "PHL"),
    ("NOR", "SEN", "NYNJ"), ("JOR", "ALG", "SFO"), ("POR", "UZB", "HOU"),
    ("ENG", "GHA", "BOS"), ("PAN", "CRO", "TOR"), ("COL", "COD", "GDL"),
    # Matchday 3
    ("CZE", "MEX", "MEX"), ("RSA", "KOR", "MTY"), ("BIH", "QAT", "SEA"),
    ("SUI", "CAN", "VAN"), ("MAR", "HAI", "ATL"), ("SCO", "BRA", "MIA"),
    ("PAR", "AUS", "SFO"), ("TUR", "USA", "LAX"), ("CUW", "CIV", "PHL"),
    ("ECU", "GER", "NYNJ"), ("JPN", "SWE", "DAL"), ("TUN", "NED", "KAN"),
    ("EGY", "IRN", "SEA"), ("NZL", "BEL", "VAN"), ("CPV", "KSA", "HOU"),
    ("URU", "ESP", "GDL"), ("NOR", "FRA", "BOS"), ("SEN", "IRQ", "TOR"),
    ("ALG", "AUT", "KAN"), ("JOR", "ARG", "DAL"), ("COL", "POR", "MIA"),
    ("COD", "UZB", "ATL"), ("CRO", "GHA", "PHL"), ("PAN", "ENG", "NYNJ"),
]


def slot_to_team():
    teams = json.loads((DATA / "teams.json").read_text())["teams"]
    by_group = {}
    for t in teams:
        by_group.setdefault(t["group"], []).append(t["id"])
    return {f"{g}{i+1}": ids[i] for g, ids in by_group.items() for i in range(4)}


def main():
    pair_venue = {frozenset((a, b)): v for a, b, v in VENUES}
    assert len(pair_venue) == 72, f"erwartet 72 eindeutige Paarungen, {len(pair_venue)}"

    s2t = slot_to_team()
    official = json.loads((DATA / "fifa_fixtures_official.json").read_text())
    set_count = 0
    missing = []
    for m in official["group"]:
        pair = frozenset((s2t[m["home_slot"]], s2t[m["away_slot"]]))
        v = pair_venue.get(pair)
        if v:
            m["venue"] = v
            set_count += 1
        else:
            missing.append((m["home_slot"], m["away_slot"]))
    official["_source"] = ("Gruppen-Daten/Paarungen & K.o.-Slot-Struktur REAL (FIFA/Wikipedia); "
                           "Gruppen-Venues REAL (ESPN-Spielplan, Browser-gerendert, 2026-06); "
                           "K.o.-Venues REAL für HF/Platz3/Finale, übrige offen.")
    (DATA / "fifa_fixtures_official.json").write_text(
        json.dumps(official, ensure_ascii=False, indent=2))
    print(f"Gruppen-Venues gesetzt: {set_count}/72")
    if missing:
        print(f"NICHT gematcht ({len(missing)}): {missing}")


if __name__ == "__main__":
    main()
