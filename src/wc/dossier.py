"""Ops-Dossier je Team — ehrliches Reise-Briefing aus den vorhandenen Daten.

Pro Team: Basislager, die 3 Gruppenspiele (Datum, Gegner, Spielort/Stadion) und
je Spiel die Reisekennzahlen (Round-Trip-km, Flugstunden, Zeitzonen-Hops),
plus Summen (km, CO2, Kosten, Jetlag-Hops, Flüge).

EHRLICH: Es werden NUR Größen ausgewiesen, die die Daten hergeben. Hotel-Namen,
Security-Details, Trainingsplätze etc. sind NICHT enthalten (keine Datengrundlage)
— sie wären erfunden. Entfernung = Charter-Großkreis (siehe geo.py), inkl.
Local-Transfer-Sockel bei Basislager=Spielort.
"""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
from typing import Dict, List

from .geo import City, leg, co2_kg, travel_cost_usd, LOCAL_TRANSFER_KM
from .loader import load_cities, load_teams, load_matches, team_venues, Match, Team
from .travel import compute_team_travel
from .canonical import canonical_solution


def _d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def team_matches(team_id: str, matches: List[Match]):
    out = []
    for m in matches:
        if m.home == team_id or m.away == team_id:
            opp = m.away if m.home == team_id else m.home
            out.append((m.date, m.venue, opp, m.matchday))
    return sorted(out)


def team_dossier(team_id: str, base: str, teams: Dict[str, Team],
                 cities: Dict[str, City], matches: List[Match]) -> str:
    t = teams[team_id]; bc = cities[base]
    rows = []
    for dt, v, opp, md in team_matches(team_id, matches):
        ven = cities[v]
        lg = leg(bc, ven, _d(dt))
        if lg.km > 0:
            km = 2 * lg.km; hrs = 2 * lg.total_hours; tz = 2 * lg.timezone_hops; mode = "Charter"
        else:
            km = LOCAL_TRANSFER_KM; hrs = 0.0; tz = 0; mode = "Local-Transfer"
        rows.append((md, dt, teams[opp].name if opp in teams else opp,
                     ven.city, ven.stadium, km, hrs, tz, mode))
    tt = compute_team_travel(team_id, base, [(dt, v) for dt, v, *_ in team_matches(team_id, matches)], cities)

    L = []
    L.append(f"# Ops-Dossier — {t.name} ({team_id}, Gruppe {t.group})\n")
    L.append(f"**Basislager:** {bc.city} — {bc.stadium} ({bc.country}, {bc.timezone})\n")
    L.append("## Gruppenspiele & Reise (Round-Trip vom Basislager)\n")
    L.append("| MD | Datum | Gegner | Spielort | Stadion | km | Flug h | Tz-Hops | Modus |")
    L.append("|---:|---|---|---|---|---:|---:|---:|---|")
    for md, dt, opp, city, stad, km, hrs, tz, mode in rows:
        L.append(f"| {md} | {dt} | {opp} | {city} | {stad} | {km:,.0f} | {hrs:.1f} | {tz} | {mode} |")
    L.append("")
    L.append("## Summen\n")
    L.append(f"- **Reise gesamt:** {tt.km:,.0f} km · {tt.hours:.1f} Flugstunden · {tt.tz_hops} Zeitzonen-Hops · {tt.n_flights} Flüge")
    L.append(f"- **CO2:** {co2_kg(tt.km)/1000:.2f} t (Charter, {co2_kg(1):.0f} kg/km) · **Reisekosten:** {travel_cost_usd(tt.km)/1e6:.2f} Mio$ (Proxy)")
    L.append("")
    L.append("> Quelle: offizieller FIFA-Gruppenspielplan (Spielorte/Daten), Charter-Großkreis-Modell. "
             "Hotel/Security/Trainingsplatz bewusst NICHT enthalten — dafür gibt es keine Datengrundlage.")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Ops-Dossier(s) je Team (kanonische Zuordnung)")
    ap.add_argument("--team", help="Team-ID (z. B. GER). Ohne --all/--team: alle ins --out.")
    ap.add_argument("--all", action="store_true", help="alle 48 Teams")
    ap.add_argument("--out", type=Path, default=Path("output/wc/dossiers"))
    args = ap.parse_args(argv)

    cities, teams = load_cities(), load_teams()
    matches = load_matches()
    asg = canonical_solution(teams, cities, team_venues(matches)).assignment

    if args.team:
        print(team_dossier(args.team, asg[args.team], teams, cities, matches))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    for tid in teams:
        (args.out / f"{tid}.md").write_text(
            team_dossier(tid, asg[tid], teams, cities, matches), encoding="utf-8")
    print(f"{len(teams)} Dossiers geschrieben nach {args.out}")


if __name__ == "__main__":
    main()
