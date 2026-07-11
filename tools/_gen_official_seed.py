"""Einmalig: erzeugt data/fifa_fixtures_official.json (Slot-Format, das der
Importer einliest). Befüllt mit allem authentisch Verifizierten:

  - Gruppenphase: Datum je Gruppe + Round-Robin-Paarungen (REAL, FIFA/Wikipedia).
    Venue je Spiel REAL nur wo bekannt (Eröffnung M1 = Estadio Azteca/MEX),
    sonst null -> Importer-Fallback aufs regionale Cluster-Modell.
  - K.o.-Phase: vollständige Slot-Struktur R32 (M73–M88), Bracket R16/VF/HF/Finale
    (M89–M104) — REAL (Wikipedia '2026 FIFA World Cup knockout stage').
    Venues REAL für HF (AT&T 14.7., Atlanta 15.7.), Spiel um Platz 3 (Miami 18.7.),
    Finale (MetLife 19.7.); übrige K.o.-Venues null.

Sobald die offizielle FIFA-Venue-Liste vorliegt: 'venue'-Felder in der erzeugten
JSON setzen (host_cities-ID) und tools.import_fifa_fixtures neu laufen lassen.
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

MD1 = {"A": "2026-06-11", "B": "2026-06-12", "D": "2026-06-12", "C": "2026-06-13",
       "E": "2026-06-14", "F": "2026-06-14", "G": "2026-06-15", "H": "2026-06-15",
       "I": "2026-06-16", "J": "2026-06-16", "K": "2026-06-17", "L": "2026-06-17"}
MD2 = {"A": "2026-06-18", "B": "2026-06-18", "C": "2026-06-19", "D": "2026-06-19",
       "E": "2026-06-20", "F": "2026-06-20", "G": "2026-06-21", "H": "2026-06-21",
       "I": "2026-06-22", "J": "2026-06-22", "K": "2026-06-23", "L": "2026-06-23"}
MD3 = {"A": "2026-06-24", "B": "2026-06-24", "C": "2026-06-24", "D": "2026-06-25",
       "E": "2026-06-25", "F": "2026-06-25", "G": "2026-06-26", "H": "2026-06-26",
       "I": "2026-06-26", "J": "2026-06-27", "K": "2026-06-27", "L": "2026-06-27"}
PAIRINGS = {1: [(1, 2), (3, 4)], 2: [(1, 3), (4, 2)], 3: [(4, 1), (2, 3)]}

# Bekannte Gruppen-Venues (host_cities-ID) je (group, matchday, pos_home, pos_away)
KNOWN_GROUP_VENUE = {("A", 1, 1, 2): "MEX"}  # Eröffnungsspiel Mexiko, Estadio Azteca

# K.o.-Slot-Struktur R32 (REAL). Slots: "W<grp>"=Sieger, "RU<grp>"=Zweiter,
# "3rd[ABCDF]"=bester Dritter aus Gruppen-Set.
R32 = [
    (73, "RUA", "RUB"), (74, "WE", "3rd[ABCDF]"), (75, "WF", "RUC"), (76, "WC", "RUF"),
    (77, "WI", "3rd[CDFGH]"), (78, "RUE", "RUI"), (79, "WA", "3rd[CEFHI]"), (80, "WL", "3rd[EHIJK]"),
    (81, "WD", "3rd[BEFIJ]"), (82, "WG", "3rd[AEHIJ]"), (83, "RUK", "RUL"), (84, "WH", "RUJ"),
    (85, "WB", "3rd[EFGIJ]"), (86, "WJ", "RUH"), (87, "WK", "3rd[DEIJL]"), (88, "RUD", "RUG"),
]
# R16 (M89–96), VF (97–100), HF (101–102), Platz 3 (103), Finale (104) — REAL Bracket.
LATER = [
    (89, "R16", "W74", "W77"), (90, "R16", "W73", "W75"), (91, "R16", "W76", "W78"),
    (92, "R16", "W79", "W80"), (93, "R16", "W83", "W84"), (94, "R16", "W81", "W82"),
    (95, "R16", "W86", "W88"), (96, "R16", "W85", "W87"),
    (97, "QF", "W89", "W90"), (98, "QF", "W93", "W94"), (99, "QF", "W91", "W92"), (100, "QF", "W95", "W96"),
    (101, "SF", "W97", "W98"), (102, "SF", "W99", "W100"),
    (103, "3RD", "LM101", "LM102"), (104, "FINAL", "W101", "W102"),
]
KNOCKOUT_VENUE_DATE = {
    101: ("DAL", "2026-07-14"),   # Halbfinale 1, AT&T Stadium (Arlington)
    102: ("ATL", "2026-07-15"),   # Halbfinale 2, Mercedes-Benz Stadium
    103: ("MIA", "2026-07-18"),   # Spiel um Platz 3, Hard Rock Stadium
    104: ("NYNJ", "2026-07-19"),  # Finale, MetLife Stadium
}


def build():
    group = []
    mid = 1
    md_dates = {1: MD1, 2: MD2, 3: MD3}
    for g in "ABCDEFGHIJKL":
        for md in (1, 2, 3):
            for (a, b) in PAIRINGS[md]:
                group.append({
                    "match": mid, "group": g, "matchday": md, "date": md_dates[md][g],
                    "home_slot": f"{g}{a}", "away_slot": f"{g}{b}",
                    "venue": KNOWN_GROUP_VENUE.get((g, md, a, b)),
                })
                mid += 1

    knockout = []
    for (m, h, a) in R32:
        v, d = KNOCKOUT_VENUE_DATE.get(m, (None, None))
        knockout.append({"match": m, "round": "R32", "date": d, "venue": v,
                         "home_slot": h, "away_slot": a})
    for (m, rnd, h, a) in LATER:
        v, d = KNOCKOUT_VENUE_DATE.get(m, (None, None))
        knockout.append({"match": m, "round": rnd, "date": d, "venue": v,
                         "home_slot": h, "away_slot": a})

    out = {
        "_source": "FIFA/Wikipedia 2026-06. Gruppen-Daten+Paarungen & K.o.-Slot-Struktur REAL; "
                   "Venues REAL für Eröffnung/HF/Platz3/Finale, übrige Gruppen-Venues null "
                   "(-> Importer-Fallback Cluster-Modell, bis offizielle Liste eingesetzt).",
        "_venue_ids": "host_cities.json-IDs; null = noch offiziell einzusetzen",
        "group": group,
        "knockout": knockout,
    }
    p = DATA / "fifa_fixtures_official.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    known = sum(1 for x in group if x["venue"])
    print(f"geschrieben: {p}  (Gruppe {len(group)}, davon {known} mit echtem Venue; "
          f"K.o. {len(knockout)})")


if __name__ == "__main__":
    build()
