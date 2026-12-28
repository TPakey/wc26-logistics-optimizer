"""Exakter Solver für die kapazitätsbeschränkte Min-Reise-Zuordnung.

Unter der harten Kapazität (≤ cap Teams/Stadt) und mit cap=3 ist `markt`/`ops`
konstant -> das Problem ist effektiv **single-objective** „minimiere Reise"
und ein klassisches **Transport-/Zuordnungsproblem**, das in POLYNOMIALZEIT
EXAKT lösbar ist (min-cost assignment, scipy `linear_sum_assignment`).

Deshalb ist ein schweres Branch-and-Price (MLB-Sinn) hier UNNÖTIG (Audit #3):
die Headline-Lösung ist beweisbar optimal, nicht nur heuristisch. Das Simulated
Annealing (optimizer.py) bleibt die allgemeine Engine für den cap=4-Mehrziel-
Modus / What-if; es wird gegen diesen Exaktwert verifiziert (Test: Lücke ~0%).

Modell: 16 Städte × cap „Slots" (>= 48 Teams). Kostenmatrix
cost[team][slot] = Reise-Beitrag des Teams in der Slot-Stadt (km + 250·tz-Hops,
inkl. Local-Transfer). linear_sum_assignment minimiert die Gesamtkosten und
weist jedem Team genau einen Slot zu -> je Stadt höchstens `cap` Teams.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment

from .optimizer import _tables, Result
from .scoring import score, JETLAG_KM_EQUIV
from .travel import all_travel
from .profiles import objective_from_weights, PROFILES


def exact_min_reise(teams, cities, team_venues, cap: int = 3,
                    profile: str = "balanced") -> Result:
    km, tz = _tables(teams, cities, team_venues)
    tids = list(teams.keys())
    cids = list(cities.keys())
    slots = [c for c in cids for _ in range(cap)]          # 16 × cap Slots
    cost = np.array([[km[t][s] + JETLAG_KM_EQUIV * tz[t][s] for s in slots]
                     for t in tids])
    # Mehrere Zuordnungen sind gleich gut. Damit jedes System dieselbe waehlt: Kosten auf 1 m
    # runden und Gleichstaende mit einer festen Stoerung (Summe < 0,5 m) entscheiden.
    tie = np.random.default_rng(0).random((len(tids), len(cids)))
    tie = np.repeat(tie, cap, axis=1) * 1e-5
    rows, cols = linear_sum_assignment(np.round(cost, 3) + tie)   # exakt: min Gesamt-Reise
    assignment = {tids[i]: slots[j] for i, j in zip(rows, cols)}
    sc = score(assignment, all_travel(assignment, team_venues, cities), teams, cities)
    obj = objective_from_weights(sc, PROFILES[profile])
    return Result(assignment, sc, obj, profile, iterations=0, cap=cap, restarts=0)
