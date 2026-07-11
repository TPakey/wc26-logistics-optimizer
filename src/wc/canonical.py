"""Kanonische optimierte Lösung — EINE Zahl, EINE Wahrheit.

Dashboard (Headline-Score-Bug) und tools/compare_vs_fifa speisen sich aus
GENAU dieser Funktion, damit beide identische OPT-km/Prozent zeigen.

Definition (deterministisch, reproduzierbar):
  Profil 'balanced', best-of-8 (Seeds 42..49), 40.000 Iterationen je Lauf.
Begründung best-of-N: der gekoppelte Zielterm (markt/ops) ist multimodal;
best-of-N reduziert die Seed-Streuung auf 0 (deterministisch die beste Lösung).
Der separierbare km-Teil wird dabei verlässlich getroffen.
"""
from __future__ import annotations

from .optimizer import Result
from .exact import exact_min_reise

# cap=3: harte Kapazität (FIFA-treue Dispersion). Bei cap=3 ist das Problem
# single-objective (markt/ops konstant) und EXAKT lösbar (Transport, exact.py).
# Daher ist die Headline beweisbar OPTIMAL, nicht heuristisch.
CANON = {"profile": "balanced", "cap": 3, "method": "exact (min-cost assignment)"}


def canonical_solution(teams, cities, team_venues) -> Result:
    return exact_min_reise(teams, cities, team_venues, cap=CANON["cap"],
                           profile=CANON["profile"])
