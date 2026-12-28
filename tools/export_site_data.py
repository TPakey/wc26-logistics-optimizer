"""Schreibt die Daten der Website: das echte Turnier, Spiel fuer Spiel.

Je Team das reale Quartier, das bessere Quartier (Tausch der realen Camps, geplant
fuer das ganze Turnier) und die Reise-km an jedem Spieltag bis zum Ausscheiden.

Aufruf:  python -m tools.export_site_data [--out site/data.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

from src.wc.loader import load_cities, load_matches, load_teams
from src.wc.tournament import load_knockout
from src.wc.travel import compute_team_travel
from tools.compare_full_tournament import HISTOGRAM_EDGES, build as compare
from tools.compare_vs_fifa import fifa_cities_and_assignment

ROOT = Path(__file__).resolve().parent.parent

# Die Website ist englisch, data/ fuehrt deutsche Teamnamen
ENGLISH = {
    "MEX": "Mexico", "RSA": "South Africa", "KOR": "South Korea", "CZE": "Czechia",
    "CAN": "Canada", "BIH": "Bosnia and Herzegovina", "QAT": "Qatar", "SUI": "Switzerland",
    "BRA": "Brazil", "MAR": "Morocco", "SCO": "Scotland", "AUS": "Australia", "TUR": "Türkiye",
    "GER": "Germany", "CIV": "Ivory Coast", "NED": "Netherlands", "SWE": "Sweden",
    "TUN": "Tunisia", "BEL": "Belgium", "EGY": "Egypt", "NZL": "New Zealand", "ESP": "Spain",
    "CPV": "Cape Verde", "KSA": "Saudi Arabia", "FRA": "France", "IRQ": "Iraq", "NOR": "Norway",
    "ARG": "Argentina", "ALG": "Algeria", "AUT": "Austria", "JOR": "Jordan", "COD": "DR Congo",
    "UZB": "Uzbekistan", "COL": "Colombia", "CRO": "Croatia",
}

# Kuerzel mexikanischer Bundesstaaten kennt kaum jemand (BC waere auch British Columbia)
MEXICO = re.compile(r", (JAL|HID|QR|NL)$|(?<=Tijuana), BC$")


def build() -> dict:
    host, teams = load_cities(), load_teams()
    places, _ = fifa_cities_and_assignment(host)
    names = json.loads((ROOT / "data" / "fifa_base_camps.json").read_text())["base_camps"]
    result = compare()
    real = result["assignments"]["FIFA (reale Camps)"]
    best = result["assignments"]["Tausch, ganzes Turnier"]

    games = [{"id": m.match_id, "round": "GROUP", "group": m.group, "date": m.date,
              "venue": m.venue, "teams": [m.home, m.away], "winner": None}
             for m in load_matches()]
    games += [{"id": m["match_id"], "round": m["round"], "group": None, "date": m["date"],
               "venue": m["venue"], "teams": [m["team_a"], m["team_b"]],
               "winner": m["winner"]} for m in load_knockout()]
    games.sort(key=lambda g: (g["date"], g["id"]))
    total = [0.0, 0.0]
    for g in games:
        g["km"] = [[round(compute_team_travel(t, plan[t], [(g["date"], g["venue"])], places).km, 1)
                    for t in g["teams"]] for plan in (real, best)]
        for k in (0, 1):
            total[k] += sum(g["km"][k])
    plans = result["plans"]
    expected = [plans[n]["actual_total_km"] for n in ("FIFA (reale Camps)", "Tausch, ganzes Turnier")]
    if any(abs(a - b) > 20 for a, b in zip(total, expected)):
        raise RuntimeError(f"Summe je Spiel {total} passt nicht zum Vergleich {expected}")

    sites = {s: {"name": MEXICO.sub(", Mexico", names[s[5:]]["place"]), "lat": places[s].lat, "lon": places[s].lon}
             for s in sorted(set(real.values()))}
    return {
        "camps": sites,
        "venues": {c.id: {"name": c.city, "country": c.country, "lat": c.lat, "lon": c.lon}
                   for c in host.values()},
        "teams": {t.id: {"name": ENGLISH.get(t.id, t.name), "group": t.group, "camp": [real[t.id], best[t.id]]}
                  for t in teams.values()},
        "games": games, "plans": plans, "simulations": result["n_sims"],
        "histogram_edges": [float(x) for x in HISTOGRAM_EDGES],
    }


def differences(a, b, path="") -> list[str]:
    """Abweichungen ausserhalb der Rundung (0,1 km); letzte Nachkommastellen haengen vom System ab."""
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [d for k in a for d in differences(a[k], b[k], f"{path}/{k}")]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{path}/{i}")]
    if isinstance(a, float) and isinstance(b, (int, float)):
        return [] if abs(a - b) <= 0.11 else [f"{path}: {a} statt {b}"]
    return [] if a == b else [f"{path}: {a} statt {b}"]


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, default=ROOT / "site" / "data.json")
    p.add_argument("--check", action="store_true", help="nur pruefen, ob die Datei zum Code passt")
    args = p.parse_args()
    out, data = args.out, build()
    if args.check:
        diff = differences(json.loads(json.dumps(data)), json.loads(out.read_text()))
        mark = "::error::" if os.environ.get("GITHUB_ACTIONS") else ""   # erscheint im GitHub-Lauf als Meldung
        print(f"{mark}{len(diff)} Abweichungen: " + "; ".join(diff[:20]) if diff else f"{out} passt zum Code")
        raise SystemExit(bool(diff))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(f"{out}: {out.stat().st_size / 1024:.0f} KB, {len(data['games'])} Spiele")


if __name__ == "__main__":
    main()
