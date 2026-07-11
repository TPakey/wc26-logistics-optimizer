"""Simulated-Annealing-Optimierer für die Basislager-Zuordnung — MIT harter
Kapazitätsgrenze je Stadt.

HARTE CONSTRAINT (Audit-Erweiterung 2026-06-26):
- Je Camp-Stadt dürfen höchstens `cap` Teams residieren. Default `cap=3`
  (= 48 Teams / 16 Städte; am nächsten an der realen FIFA-Dispersion, in der
  Teams maximal verteilt sind). `cap` ist eine begründete ANNAHME (keine
  offizielle FIFA-Quelle für eine exakte Zahl).
- Durchsetzung HART, nicht über Penalty: eine Lösung, die `cap` verletzt, wird
  vom Optimierer NIE betreten und NIE zurückgegeben. Mechanismus:
    * feasibler Startzustand (Greedy, respektiert cap),
    * Nachbarschaft erzeugt nur cap-erhaltende Zustände: SWAP zweier Teams
      (Counts unverändert) ODER Einzel-Move nur in eine Stadt mit Platz
      (counts[new] < cap), sonst sofort verworfen (kein random(), kein Score).
  Damit ist Feasibility eine Invariante über die gesamte Suche.
- Hinweis: bei cap=3 ist jede Stadt exakt voll (3) -> Einzel-Moves sind NIE
  machbar, die Suche läuft über SWAPs. Dann sind `markt` und `ops` konstant
  (siehe scoring.py) -> das Problem ist effektiv single-objective
  „minimiere Reise bei exakt 3 Camps/Stadt".

Performance: inkrementelle Zielwert-Aktualisierung mit Kostentabellen; finales
authoritatives Re-Scoring + assert (eine Wahrheit). `optimize_best` = best-of-N.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Dict, List

from .geo import City, leg, LOCAL_TRANSFER_KM
from .loader import Team
from .travel import all_travel
from .scoring import (score, Scores, market_scores, is_feasible, max_city_load,
                      JETLAG_KM_EQUIV, OPS_SOFT_CAPACITY, OPS_OVERLOAD_PENALTY)
from .profiles import objective_from_weights, weighted_objective, PROFILES, NORM

DEFAULT_CAP = 3  # max. Teams je Camp-Stadt (Annahme; FIFA-treue Dispersion)


@dataclass
class Result:
    assignment: Dict[str, str]
    scores: Scores
    objective: float
    profile: str
    iterations: int
    cap: int = DEFAULT_CAP
    restarts: int = 1


def warm_start(team_venues: Dict[str, List[tuple]]) -> Dict[str, str]:
    """Naiver Start: Basislager = Spielort des 1. Gruppenspiels (kann cap verletzen!)."""
    return {tid: venues[0][1] for tid, venues in team_venues.items() if venues}


def _d(s):
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def _tables(teams, cities, team_venues):
    """km[t][c], tz[t][c] (Round-Trip, identisch zu travel.compute_team_travel)."""
    cids = list(cities.keys())
    km = {t: {} for t in teams}
    tz = {t: {} for t in teams}
    for t in teams:
        vs = team_venues.get(t, [])
        for c in cids:
            base = cities[c]
            k = 0.0; h = 0
            for dt, v in vs:
                lg = leg(base, cities[v], _d(dt))
                if lg.km > 0:
                    k += 2 * lg.km
                    h += 2 * lg.timezone_hops
                else:
                    k += LOCAL_TRANSFER_KM   # Camp==Spielort: Local-Transfer (kein Flug)
            km[t][c] = k; tz[t][c] = h
    return km, tz


def _feasible_start(tids, km, tz, cities, cap):
    """Greedy feasibler Start: jedes Team in die billigste Stadt mit freiem Platz."""
    cost = {t: {c: km[t][c] + JETLAG_KM_EQUIV * tz[t][c] for c in cities} for t in tids}
    counts = {c: 0 for c in cities}
    asg = {}
    for t in tids:
        c = min((c for c in cities if counts[c] < cap), key=lambda c: cost[t][c])
        asg[t] = c; counts[c] += 1
    return asg, counts


def _objective(total_km, total_tz, sum_markt, counts, w):
    reise = total_km + total_tz * JETLAG_KM_EQUIV
    markt = sum_markt * 1000.0
    ops = sum(OPS_OVERLOAD_PENALTY * (n - OPS_SOFT_CAPACITY) ** 2
              for n in counts.values() if n > OPS_SOFT_CAPACITY)
    return (w["reise"] * reise / NORM["reise"]
            + w["markt"] * markt / NORM["markt"]
            + w["ops"] * ops / NORM["ops"])


def optimize(teams: Dict[str, Team], cities: Dict[str, City],
             team_venues: Dict[str, List[tuple]], profile: str = "balanced",
             iterations: int = 20000, seed: int = 42,
             t_start: float = 5000.0, t_end: float = 1.0,
             weights: dict | None = None, cap: int = DEFAULT_CAP,
             trace: list | None = None) -> Result:
    w = weights if weights is not None else PROFILES[profile]
    rng = random.Random(seed)
    km, tz = _tables(teams, cities, team_venues)
    market = market_scores(cities)
    city_ids = list(cities.keys())
    tids = list(teams.keys())

    cur, counts = _feasible_start(tids, km, tz, cities, cap)
    total_km = sum(km[t][cur[t]] for t in tids)
    total_tz = sum(tz[t][cur[t]] for t in tids)
    sum_markt = sum(1.0 - market[cur[t]] for t in tids)
    cur_obj = _objective(total_km, total_tz, sum_markt, counts, w)
    best, best_obj = dict(cur), cur_obj

    for i in range(iterations):
        frac = i / max(1, iterations - 1)
        temp = t_start * (t_end / t_start) ** frac
        single = rng.random() < 0.5

        if single:
            t = rng.choice(tids); old = cur[t]; new = rng.choice(city_ids)
            if new == old:
                if trace is not None: trace.append(("skip",))
                continue
            if counts[new] >= cap:                      # HART: infeasibel -> verwerfen
                if trace is not None: trace.append(("infeasible", t, old, new))
                continue
            n_km = total_km + km[t][new] - km[t][old]
            n_tz = total_tz + tz[t][new] - tz[t][old]
            n_markt = sum_markt + (market[old] - market[new])
            counts[old] -= 1; counts[new] += 1
            obj = _objective(n_km, n_tz, n_markt, counts, w)
            delta = obj - cur_obj
            rnd = None; accept = delta <= 0
            if not accept:
                rnd = rng.random(); accept = rnd < math.exp(-delta / max(temp, 1e-9))
            if accept:
                cur[t] = new
                total_km, total_tz, sum_markt, cur_obj = n_km, n_tz, n_markt, obj
                if obj < best_obj: best, best_obj = dict(cur), obj
            else:
                counts[old] += 1; counts[new] -= 1      # revert
            if trace is not None:
                trace.append(("single", t, old, new, delta, temp, rnd, accept))
        else:
            t1 = rng.choice(tids); t2 = rng.choice(tids)
            a = cur[t1]; b = cur[t2]
            if a == b:
                if trace is not None: trace.append(("skip",))
                continue
            n_km = total_km + km[t1][b] - km[t1][a] + km[t2][a] - km[t2][b]
            n_tz = total_tz + tz[t1][b] - tz[t1][a] + tz[t2][a] - tz[t2][b]
            # SWAP lässt counts (und damit markt/ops) unverändert -> feasibel per Konstruktion
            obj = _objective(n_km, n_tz, sum_markt, counts, w)
            delta = obj - cur_obj
            rnd = None; accept = delta <= 0
            if not accept:
                rnd = rng.random(); accept = rnd < math.exp(-delta / max(temp, 1e-9))
            if accept:
                cur[t1] = b; cur[t2] = a
                total_km, total_tz, cur_obj = n_km, n_tz, obj
                if obj < best_obj: best, best_obj = dict(cur), obj
            if trace is not None:
                trace.append(("swap", t1, t2, a, b, delta, temp, rnd, accept))

    # Authoritative Re-Score + Feasibility-Garantie
    assert is_feasible(best, cap), f"infeasible best (max load {max_city_load(best)} > cap {cap})"
    sc = score(best, all_travel(best, team_venues, cities), teams, cities)
    auth_obj = objective_from_weights(sc, w)
    assert abs(auth_obj - best_obj) < 1e-3, (auth_obj, best_obj)
    return Result(best, sc, auth_obj, profile, iterations, cap=cap)


def optimize_best(teams, cities, team_venues, profile="balanced",
                  iterations=20000, restarts=8, base_seed=42,
                  weights: dict | None = None, cap: int = DEFAULT_CAP) -> Result:
    """Beste (objektiv) aus `restarts` deterministischen Seeds. Stabil + reproduzierbar."""
    best = None
    for s in range(base_seed, base_seed + restarts):
        r = optimize(teams, cities, team_venues, profile=profile,
                     iterations=iterations, seed=s, weights=weights, cap=cap)
        if best is None or r.objective < best.objective:
            best = r
    best.restarts = restarts
    return best
