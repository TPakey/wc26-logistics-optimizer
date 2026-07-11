"""Pareto-Front-Sampler für die Basislager-Zuordnung (portiert aus src/pareto.py).

Algorithmus (analog MLB-Hauptpfad):
  1. Anker-Läufe: ein SA-Lauf je benanntem Profil (betont je eine Dimension).
  2. Interior-Läufe: zufällige Gewichtungen per Dirichlet-Sampling (uniform
     über das Simplex der 3 Dimensionen) für bessere Frontier-Abdeckung.
  3. Dominanz-Filter: behält nur nicht-dominierte Punkte.
  4. Füllt bis >= N_MIN_NON_DOMINATED auf (Sicherheitsnetz gegen Endlosschleife).

Dimensionen (alle minimieren): reise, markt, ops.
Der Balanced-Anker wird über optimize_best (best-of-N) erzeugt und ist damit
identisch zur kanonischen Lösung (src/wc/canonical.py).
Deterministisch: Seed je Lauf = master_seed + run_index.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List

from .geo import City
from .loader import Team
from .scoring import Scores
from .optimizer import optimize, optimize_best
from .canonical import CANON
from .profiles import PROFILES

DIMS = ["reise", "markt", "ops"]  # alle: kleiner = besser
N_MIN_NON_DOMINATED = 7


@dataclass
class ParetoPoint:
    label: str
    weights: dict
    seed: int
    scores: Scores
    assignment: Dict[str, str]

    def vec(self) -> List[float]:
        return [getattr(self.scores, d) for d in DIMS]


@dataclass
class ParetoFrontier:
    points: List[ParetoPoint]
    all_evaluated: List[ParetoPoint]
    anchor_labels: List[str]
    master_seed: int

    @property
    def n_non_dominated(self) -> int:
        return len(self.points)

    def best_by(self, dim: str) -> ParetoPoint:
        return min(self.points, key=lambda p: getattr(p.scores, dim))

    def to_dict(self) -> dict:
        return {
            "dimensions": DIMS,
            "n_non_dominated": self.n_non_dominated,
            "master_seed": self.master_seed,
            "anchor_labels": self.anchor_labels,
            "points": [{
                "label": p.label, "weights": p.weights, "seed": p.seed,
                "scores": p.scores.as_dict(), "assignment": p.assignment,
            } for p in self.points],
        }


def dominates(a: ParetoPoint, b: ParetoPoint) -> bool:
    """a dominiert b: in allen Dimensionen <=, in mindestens einer strikt <."""
    va, vb = a.vec(), b.vec()
    return all(x <= y for x, y in zip(va, vb)) and any(x < y for x, y in zip(va, vb))


def filter_dominated(points: List[ParetoPoint]) -> List[ParetoPoint]:
    out = []
    for i, cand in enumerate(points):
        if not any(j != i and dominates(other, cand) for j, other in enumerate(points)):
            out.append(cand)
    return out


def _dirichlet_weights(rng: random.Random, alpha: float = 1.0) -> dict:
    """Uniforme Verteilung über das Simplex der 4 Dimensionen (Gamma-Variates)."""
    g = [rng.gammavariate(alpha, 1.0) for _ in DIMS]
    tot = sum(g) or 1.0
    # x4-Skalierung, damit die Summe der Gewichte ~ wie bei den Anker-Profilen liegt
    return {d: 4.0 * gi / tot for d, gi in zip(DIMS, g)}


def sample_pareto_frontier(teams: Dict[str, Team], cities: Dict[str, City],
                           team_venues: Dict[str, list], master_seed: int = 42,
                           iterations: int = 8000, n_interior: int = 8,
                           cap: int = 4, verbose: bool = False) -> ParetoFrontier:
    """cap=4 (Explorationsmodus): markt/ops variieren -> echte Mehrziel-Front.
    cap=3 (FIFA-treu): markt/ops konstant -> Front kollabiert zu 1 Punkt
    (single-objective min-Reise). Default hier cap=4, weil eine Pareto-Front nur
    bei Mehrziel sinnvoll ist; die kanonische Headline bleibt cap=3."""
    rng_meta = random.Random(master_seed)
    runs = [(f"anchor_{name}", dict(w)) for name, w in PROFILES.items()]
    runs += [(f"interior_{k}", _dirichlet_weights(rng_meta)) for k in range(n_interior)]
    anchor_labels = [lbl for lbl, _ in runs if lbl.startswith("anchor_")]

    evaluated: List[ParetoPoint] = []
    run_idx = 0
    for label, w in runs:
        seed = master_seed + run_idx
        res = optimize(teams, cities, team_venues, weights=w,
                       iterations=iterations, seed=seed, cap=cap)
        evaluated.append(ParetoPoint(label, w, seed, res.scores, res.assignment))
        if verbose:
            print(f"  [{run_idx+1}/{len(runs)}] {label}: km={res.scores.total_km:,.0f}")
        run_idx += 1

    non_dom = filter_dominated(evaluated)

    extra = 0
    while len(non_dom) < N_MIN_NON_DOMINATED and extra < 14:
        seed = master_seed + run_idx
        w = _dirichlet_weights(rng_meta)
        res = optimize(teams, cities, team_venues, weights=w,
                       iterations=iterations, seed=seed, cap=cap)
        evaluated.append(ParetoPoint(f"extra_{extra}", w, seed, res.scores, res.assignment))
        non_dom = filter_dominated(evaluated)
        run_idx += 1
        extra += 1

    return ParetoFrontier(non_dom, evaluated, anchor_labels, master_seed)
