"""Ganzes Turnier statt nur Gruppenphase: Camps unter Unsicherheit waehlen.

Das Grundmodell (``exact.py``) kennt nur die drei Gruppenspiele. Ein Camp muss
aber auch danach taugen, und vor dem Turnier weiss niemand, wer wohin kommt.

Ansatz
------
1. ``simulate``: Monte-Carlo-Turniere aus den Elo-Werten VOR dem Eroeffnungsspiel
   liefern je Team die Wahrscheinlichkeit, ein bestimmtes K.-o.-Spiel zu bestreiten.
2. ``cost_matrix``: Reisekosten sind linear in diesen Wahrscheinlichkeiten. Der
   Erwartungswert ueber alle Turniere ist deshalb wieder eine einfache
   Kostenmatrix Team x Camp, und das Problem bleibt EXAKT loesbar.
3. ``solve``: exakte Zuordnung (MILP) mit Kapazitaet je Ort und, neu, ohne
   Gruppengegner in derselben Camp-Stadt.

Reisemodell wie in ``travel.py``: Das Team behaelt sein Camp bis zum Ausscheiden
und faehrt je Spiel hin und zurueck.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from .geo import City
from .loader import DATA, Match, Team
from .scoring import JETLAG_KM_EQUIV
from .travel import compute_team_travel

HOME_ADVANTAGE_ELO = 100.0      # eloratings.net: Heimvorteil
GOALS_PER_MATCH = 2.6           # Annahme: typischer WM-Torschnitt
_HOST_COUNTRY = {"MEX": "Mexico", "USA": "USA", "CAN": "Canada"}


def load_elo() -> Dict[str, float]:
    return json.loads((DATA / "elo_pre_tournament.json").read_text())["elo"]


def load_knockout() -> List[dict]:
    """Alle 32 K.-o.-Spiele mit Slots, Ort, Datum und echtem Ausgang."""
    return json.loads((DATA / "wc2026_knockout.json").read_text())["matches"]


# ====================================================================
# Simulation
# ====================================================================

def _win_prob(diff):
    return 1.0 / (1.0 + 10.0 ** (-np.asarray(diff, float) / 400.0))


@lru_cache(maxsize=1)
def _supremacy_table() -> Tuple[np.ndarray, np.ndarray]:
    """Elo-Differenz -> Tordifferenz, sodass P(Sieg) + P(Remis)/2 der Elo-Formel
    entspricht (Poisson-Tore mit festem Torschnitt)."""
    k = np.arange(16)
    fact = np.cumprod(np.r_[1.0, np.arange(1.0, 16.0)])
    sup = np.linspace(-2.5, 2.5, 201)
    exp = []
    for s in sup:
        a, b = (GOALS_PER_MATCH + s) / 2, (GOALS_PER_MATCH - s) / 2
        joint = np.outer(np.exp(-a) * a ** k / fact, np.exp(-b) * b ** k / fact)
        exp.append(np.tril(joint, -1).sum() + 0.5 * np.trace(joint))
    exp = np.array(exp)
    return 400.0 * np.log10(exp / (1.0 - exp)), sup


@lru_cache(maxsize=None)
def _assign_thirds(groups: Tuple[str, ...], slots: Tuple[str, ...]) -> Tuple[int, ...]:
    """Verteilt acht Gruppendritte auf die erlaubten Slots (Index je Slot).

    FIFA legt die Verteilung fuer jede Kombination per Tabelle fest. Hier wird
    die erste zulaessige genommen; Ort und Gegner eines Dritten koennen deshalb
    im Einzelfall abweichen."""
    def rec(k, used):
        if k == len(slots):
            return ()
        for i, g in enumerate(groups):
            if i not in used and g in slots[k]:
                rest = rec(k + 1, used | {i})
                if rest is not None:
                    return (i,) + rest
        return None
    out = rec(0, frozenset())
    if out is None:
        raise ValueError(f"keine zulaessige Verteilung fuer {groups}")
    return out


def simulate(teams: Dict[str, Team], matches: Sequence[Match], cities: Dict[str, City],
             n: int = 20_000, seed: int = 2026) -> np.ndarray:
    """Simuliert ``n`` Turniere. Rueckgabe ``plays[sim, spiel, 2]``: Team-Index
    beider Teilnehmer je K.-o.-Spiel, in der Reihenfolge von ``load_knockout``."""
    rng = np.random.default_rng(seed)
    tids = list(teams)
    pos = {t: i for i, t in enumerate(tids)}
    elo_by_id = load_elo()
    elo = np.array([elo_by_id[t] for t in tids], float)
    home_in = {c: np.array([HOME_ADVANTAGE_ELO if _HOST_COUNTRY.get(t) == city.country
                            else 0.0 for t in tids]) for c, city in cities.items()}
    xp, fp = _supremacy_table()

    # --- Gruppenphase: Punkte, Tordifferenz, Tore, Los ---
    score = np.zeros((n, len(tids)))
    for m in matches:
        a, b = pos[m.home], pos[m.away]
        diff = elo[a] + home_in[m.venue][a] - elo[b] - home_in[m.venue][b]
        s = float(np.interp(diff, xp, fp))
        ga = rng.poisson((GOALS_PER_MATCH + s) / 2, n)
        gb = rng.poisson((GOALS_PER_MATCH - s) / 2, n)
        for t, own, other in ((a, ga, gb), (b, gb, ga)):
            points = 3 * (own > other) + (own == other)
            score[:, t] += points * 1e6 + (own - other) * 1e3 + own
    score += rng.random(score.shape) * 0.5
    groups = sorted({t.group for t in teams.values()})
    table = np.empty((n, len(groups), 3), int)
    for g, name in enumerate(groups):
        member = np.array([pos[t] for t in tids if teams[t].group == name])
        table[:, g] = member[np.argsort(-score[:, member], axis=1)[:, :3]]

    # --- Acht beste Dritte auf ihre Slots ---
    ko = load_knockout()
    third_slots = [(k, m["away_slot"][4:-1]) for k, m in enumerate(ko)
                   if m["away_slot"].startswith("3rd")]
    slot_sets = tuple(s for _, s in third_slots)
    third_score = np.take_along_axis(score, table[:, :, 2], axis=1)
    best8 = np.sort(np.argsort(-third_score, axis=1)[:, :8], axis=1)
    combos, inv = np.unique(best8, axis=0, return_inverse=True)
    order = np.array([_assign_thirds(tuple(groups[g] for g in c), slot_sets)
                      for c in combos])[inv.reshape(-1)]
    third_group = np.take_along_axis(best8, order, axis=1)

    # --- K.-o.-Baum ---
    rows = np.arange(n)
    plays = np.empty((n, len(ko), 2), int)
    winner, loser = {}, {}
    for k, m in enumerate(ko):
        for side, slot in enumerate((m["home_slot"], m["away_slot"])):
            if slot.startswith("3rd"):
                j = [i for i, _ in third_slots].index(k)
                who = table[rows, third_group[:, j], 2]
            elif slot.startswith("LM"):
                who = loser[int(slot[2:])]
            elif re.fullmatch(r"W\d+", slot):
                who = winner[int(slot[1:])]
            else:
                rank = 0 if slot[0] == "W" else 1
                who = table[:, groups.index(slot[-1]), rank]
            plays[:, k, side] = who
        a, b = plays[:, k, 0], plays[:, k, 1]
        adv = home_in[m["venue"]]
        a_wins = rng.random(n) < _win_prob(elo[a] + adv[a] - elo[b] - adv[b])
        num = int(m["match_id"][1:])
        winner[num], loser[num] = np.where(a_wins, a, b), np.where(a_wins, b, a)
    return plays


def play_probabilities(plays: np.ndarray, n_teams: int) -> np.ndarray:
    """``P[team, spiel]``: Anteil der Simulationen, in denen das Team dort spielt."""
    n, k, _ = plays.shape
    p = np.zeros((n_teams, k))
    for m in range(k):
        p[:, m] = np.bincount(plays[:, m].ravel(), minlength=n_teams) / n
    return p


def actual_plays(teams: Dict[str, Team]) -> np.ndarray:
    """Das echte Turnier im selben Format (eine 'Simulation')."""
    pos = {t: i for i, t in enumerate(teams)}
    return np.array([[(pos[m["team_a"]], pos[m["team_b"]]) for m in load_knockout()]])


# ====================================================================
# Kosten und exakte Zuordnung
# ====================================================================

def leg_costs(teams, sites: Sequence[str], places: Dict[str, City], team_venues
              ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(Gruppen-km, K.-o.-km je Spiel, dieselben zwei inkl. Jetlag-Aufschlag).

    Formen: ``[team, camp]`` und ``[spiel, camp]``."""
    def both(events):
        t = [compute_team_travel("", s, events, places) for s in sites]
        km = np.array([x.km for x in t])
        return km, km + JETLAG_KM_EQUIV * np.array([x.tz_hops for x in t])
    group = [both(team_venues[t]) for t in teams]
    ko = [both([(m["date"], m["venue"])]) for m in load_knockout()]
    return (np.array([g[0] for g in group]), np.array([k[0] for k in ko]),
            np.array([g[1] for g in group]), np.array([k[1] for k in ko]))


def solve(cost: np.ndarray, sites: Sequence[str], capacity: Dict[str, int],
          teams: Dict[str, Team], *, separate_groups: bool = True,
          fixed: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Exakte Camp-Zuordnung mit minimalen Gesamtkosten (HiGHS-MILP).

    ``separate_groups``: nie zwei Teams derselben Gruppe am selben Ort."""
    tids = list(teams)
    nt, ns = cost.shape
    groups = sorted({t.group for t in teams.values()})
    n_rows = nt + ns + (len(groups) * ns if separate_groups else 0)
    a = lil_matrix((n_rows, nt * ns))
    lo, hi = np.zeros(n_rows), np.ones(n_rows)
    lo[:nt] = 1
    hi[nt:nt + ns] = [capacity[s] for s in sites]
    for i, t in enumerate(tids):
        for j in range(ns):
            v = i * ns + j
            a[i, v] = 1
            a[nt + j, v] = 1
            if separate_groups:
                a[nt + ns + groups.index(teams[t].group) * ns + j, v] = 1
    ub = np.ones(nt * ns)
    for t, s in (fixed or {}).items():
        i = tids.index(t)
        ub[i * ns:(i + 1) * ns] = 0
        ub[i * ns + list(sites).index(s)] = 1
    res = milp(cost.ravel(), constraints=LinearConstraint(a.tocsc(), lo, hi),
               integrality=np.ones(nt * ns), bounds=Bounds(0, ub),
               options={"mip_rel_gap": 0.0})
    if not res.success:
        raise RuntimeError(f"Camp-Zuordnung nicht loesbar: {res.message}")
    pick = res.x.reshape(nt, ns).argmax(axis=1)
    return {t: sites[pick[i]] for i, t in enumerate(tids)}


def rivals_sharing_camp(assignment: Dict[str, str], teams: Dict[str, Team]) -> int:
    """Anzahl Gruppen, in denen mindestens zwei Gegner denselben Ort teilen."""
    c = Counter((teams[t].group, s) for t, s in assignment.items())
    return len({g for (g, _), k in c.items() if k > 1})
