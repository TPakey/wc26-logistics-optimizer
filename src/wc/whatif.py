"""What-if-/Disruption-Engine — exakte Re-Optimierung unter Zusatz-Constraints.

Baut auf dem exakten Transport-Solver (exact.py) auf: ein Szenario fügt der
kapazitätsbeschränkten Min-Reise-Zuordnung HARTE Zusatzbedingungen hinzu und
löst sie EXAKT neu. Drei Szenariotypen:

  force   {team: city}  — Team MUSS in dieser Stadt residieren (z. B. Verband legt sich fest).
  forbid  {city, ...}   — Stadt als Basislager GESPERRT (Stadion-/Stadt-Blackout, Security).
  (Reisestörung lässt sich als forbid einer Stadt oder force einer Verlegung abbilden.)

Garantien & Ehrlichkeit:
- Ergebnis ist wieder BEWEISBAR OPTIMAL unter den Zusatz-Constraints (exakt).
- Wird der Lösungsraum durch das Szenario leer (zu viele Sperrungen, widersprüchliche
  force-Vorgaben, Kapazität verletzt), wird das als InfeasibleScenario GEMELDET — nicht
  stillschweigend „repariert".
- Delta zur kanonischen Lösung wird berichtet (Re-Optimierung kann nur gleich oder teurer sein).

WICHTIG (Datenkonsequenz): Unter dem Default cap=3 gibt es 16×3 = EXAKT 48 Slots = 48 Teams,
also NULL Slack. Jede Stadt-Sperrung (`forbid`) macht den Lösungsraum dann zwangsläufig leer
(→ InfeasibleScenario). Blackout-/Disruption-Szenarien brauchen Slack → mit `--cap 4` ausführen.
`force` (Verlegung) funktioniert auch unter cap=3 (nur Umverteilung).

CLI:  python -m src.wc.whatif --force GER=MEX --forbid LAX --cap 4
"""
from __future__ import annotations

import argparse
from typing import Dict, Iterable, Optional

import numpy as np
from scipy.optimize import linear_sum_assignment

from .loader import load_cities, load_teams, load_matches, team_venues
from .optimizer import _tables, Result, DEFAULT_CAP
from .scoring import score, is_feasible, JETLAG_KM_EQUIV
from .travel import all_travel
from .profiles import objective_from_weights, PROFILES
from .canonical import canonical_solution


class InfeasibleScenario(Exception):
    pass


def whatif(teams, cities, team_venues,
           force: Optional[Dict[str, str]] = None,
           forbid: Optional[Iterable[str]] = None,
           cap: int = DEFAULT_CAP, profile: str = "balanced") -> Result:
    force = dict(force or {})
    forbid = set(forbid or [])
    km, tz = _tables(teams, cities, team_venues)
    tids = list(teams.keys())

    # --- Validierung der Vorgaben (harte Feasibility) ---
    for tm, c in force.items():
        if tm not in teams:
            raise InfeasibleScenario(f"force: unbekanntes Team {tm}")
        if c not in cities:
            raise InfeasibleScenario(f"force: unbekannte Stadt {c}")
        if c in forbid:
            raise InfeasibleScenario(f"force {tm}->{c} kollidiert mit forbid {c}")
    allowed = [c for c in cities if c not in forbid]
    # Rest-Kapazität je Stadt nach den force-Zuweisungen
    forced_load: Dict[str, int] = {}
    for c in force.values():
        forced_load[c] = forced_load.get(c, 0) + 1
    for c, n in forced_load.items():
        if n > cap:
            raise InfeasibleScenario(f"force: {n} Teams nach {c}, aber cap={cap}")
    remaining = [t for t in tids if t not in force]
    slots = [c for c in allowed for _ in range(cap - forced_load.get(c, 0))]
    if len(slots) < len(remaining):
        raise InfeasibleScenario(
            f"Lösungsraum leer: {len(remaining)} Teams, aber nur {len(slots)} freie "
            f"Slots (cap={cap}, {len(forbid)} Städte gesperrt).")

    # --- Exakte Zuordnung der übrigen Teams ---
    assignment = dict(force)
    if remaining:
        cost = np.array([[km[t][s] + JETLAG_KM_EQUIV * tz[t][s] for s in slots]
                         for t in remaining])
        rows, cols = linear_sum_assignment(cost)
        for i, j in zip(rows, cols):
            assignment[remaining[i]] = slots[j]

    assert is_feasible(assignment, cap)
    sc = score(assignment, all_travel(assignment, team_venues, cities), teams, cities)
    obj = objective_from_weights(sc, PROFILES[profile])
    return Result(assignment, sc, obj, profile, iterations=0, cap=cap, restarts=0)


def _parse_kv(items):
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        out[k.strip()] = v.strip()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="What-if / Disruption für die Basislager-Zuordnung")
    ap.add_argument("--force", action="append", help="TEAM=STADT (mehrfach)")
    ap.add_argument("--forbid", action="append", help="STADT sperren (mehrfach)")
    ap.add_argument("--cap", type=int, default=DEFAULT_CAP)
    args = ap.parse_args(argv)

    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    # Referenz = unbeschränktes Optimum BEI DIESEM cap (cap-passend, fairer Delta-Bezug)
    ref = whatif(teams, cities, tv, cap=args.cap)
    force = _parse_kv(args.force)
    forbid = args.forbid or []
    tag = "kanonisch" if args.cap == 3 else f"Optimum cap={args.cap}"
    print(f"Referenz ({tag}): {ref.scores.total_km:,.0f} km")
    canon = ref
    try:
        r = whatif(teams, cities, tv, force=force, forbid=forbid, cap=args.cap)
    except InfeasibleScenario as e:
        print(f"SZENARIO INFEASIBEL: {e}")
        return
    d = r.scores.total_km - canon.scores.total_km
    print(f"Szenario (force={force or '-'}, forbid={forbid or '-'}): "
          f"{r.scores.total_km:,.0f} km  ({d:+,.0f} km / {d/canon.scores.total_km*100:+.1f}%)")
    moved = sum(1 for t in r.assignment if r.assignment[t] != canon.assignment.get(t))
    print(f"Teams mit geändertem Basislager ggü. kanonisch: {moved}")
    for tm, c in (force or {}).items():
        print(f"  erzwungen: {tm} -> {cities[c].city}")


if __name__ == "__main__":
    main()
