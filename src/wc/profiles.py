"""Tradeoff-Profile: Gewichtung der DREI Zielgrößen reise / markt / ops.

Die gewichtete (normierte) Summe ist die Zielfunktion des Simulated Annealing.

Änderung ggü. der ersten Fassung (Audit P1.4/P1.5):
- 'nachhaltigkeit' (CO2) ist KEINE eigene Achse mehr — CO2 ist exakt km×Faktor,
  also kollinear zu 'reise'. Eine separate CO2-Optimierung wäre identisch zur
  Reise-(km-)Minimierung; daher als KPI geführt, nicht als Ziel.
- 'fan_broadcast' -> 'markt' umbenannt (misst nur die Marktgröße der
  Basislager-Stadt, keine echte Fan/Broadcast-Reichweite).
- Profil 'sustainability' entfernt (wäre identisch zu reise-/km-Minimierung).
"""
from __future__ import annotations

from .scoring import Scores

PROFILES = {
    "balanced":    {"reise": 1.0, "markt": 1.0, "ops": 1.0},
    "team_health": {"reise": 3.0, "markt": 0.3, "ops": 1.0},   # wenig Reise/Jetlag
    "markt_first": {"reise": 0.7, "markt": 3.0, "ops": 1.0},   # Basislager in großen Märkten
    "ops_light":   {"reise": 0.8, "markt": 0.5, "ops": 3.0},   # Teams breit verteilen
}

# Normierungsfaktoren (alle 1.0 — 'reise' dominiert bewusst, da Reise die
# eigentliche Logistik-Größe ist; markt/ops verschieben die Lösung gezielt).
NORM = {"reise": 1.0, "markt": 1.0, "ops": 1.0}


def objective_from_weights(s: Scores, w: dict) -> float:
    """Gewichtete, normierte Zielsumme über die 3 Dimensionen (kleiner = besser)."""
    return (w["reise"] * s.reise / NORM["reise"]
            + w["markt"] * s.markt / NORM["markt"]
            + w["ops"] * s.ops / NORM["ops"])


def weighted_objective(s: Scores, profile: str = "balanced") -> float:
    return objective_from_weights(s, PROFILES[profile])
