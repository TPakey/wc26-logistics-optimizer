"""Ganzes Turnier: Daten, Simulation und exakte Zuordnung."""
from __future__ import annotations

from collections import Counter

import numpy as np
import pytest

from src.wc.canonical import canonical_solution
from src.wc.loader import load_cities, load_matches, load_teams, team_venues
from src.wc.tournament import (actual_plays, leg_costs, load_elo, load_knockout,
                               play_probabilities, rivals_sharing_camp, simulate, solve)


@pytest.fixture(scope="module")
def world():
    host, teams, matches = load_cities(), load_teams(), load_matches()
    return host, teams, matches, team_venues(matches)


@pytest.fixture(scope="module")
def plays(world):
    host, teams, matches, _ = world
    return simulate(teams, matches, host, n=3_000, seed=1)


def test_knockout_data_is_a_consistent_bracket(world):
    host, teams, _, _ = world
    ko = load_knockout()
    assert [m["match_id"] for m in ko] == [f"M{i:03d}" for i in range(73, 105)]
    win = {int(m["match_id"][1:]): m["winner"] for m in ko}
    for m in ko:
        assert m["venue"] in host and m["winner"] in (m["team_a"], m["team_b"])
        for slot, t in ((m["home_slot"], m["team_a"]), (m["away_slot"], m["team_b"])):
            if slot[1:].isdigit():
                assert win[int(slot[1:])] == t
            elif not slot.startswith("LM"):
                assert teams[t].group in slot[1:].replace("rd", "")
    assert set(load_elo()) == set(teams)


def test_simulated_tournaments_are_valid(plays):
    assert (plays[:, :, 0] != plays[:, :, 1]).all()
    r32 = plays[:, :16].reshape(len(plays), -1)
    assert all(len(set(row)) == 32 for row in r32)      # 32 verschiedene Teams
    p = play_probabilities(plays, 48)
    assert p[:, :16].sum() == pytest.approx(32)
    assert p[:, -1].sum() == pytest.approx(2)


def test_simulation_is_deterministic_and_plausible(world, plays):
    host, teams, matches, _ = world
    assert (simulate(teams, matches, host, n=3_000, seed=1) == plays).all()
    p, elo, tids = play_probabilities(plays, 48)[:, -1], load_elo(), list(teams)
    order = np.argsort([-elo[t] for t in tids])
    assert p[order[:8]].sum() > 0.5 * p.sum()           # Favoriten dominieren das Finale
    assert p[order[-16:]].sum() < 0.05 * p.sum()


def test_solver_matches_canonical_and_separates_rivals(world):
    host, teams, _, tv = world
    sites = list(host)
    km, _, cost, _ = leg_costs(teams, sites, host, tv)
    cap = {c: 3 for c in sites}

    def total(m, plan):
        return sum(m[i, sites.index(plan[t])] for i, t in enumerate(teams))

    free = solve(cost, sites, cap, teams, separate_groups=False)
    canon = canonical_solution(teams, host, tv).assignment
    assert total(cost, free) == pytest.approx(total(cost, canon))   # zweiter exakter Weg
    apart = solve(cost, sites, cap, teams)
    assert rivals_sharing_camp(canon, teams) > 0
    assert rivals_sharing_camp(apart, teams) == 0
    assert max(Counter(apart.values()).values()) <= 3
    assert total(km, apart) > total(km, canon)


def test_knockout_aware_swap_beats_group_only_on_real_tournament():
    """Kernbefund: Entscheidung nur mit Vorwissen, Bewertung am echten Verlauf."""
    from tools.compare_full_tournament import build
    plans = build(n_sims=5_000)["plans"]
    group_only = plans["Tausch, nur Gruppenphase"]
    full = plans["Tausch, ganzes Turnier"]
    fifa = plans["FIFA (reale Camps)"]
    assert fifa["group_km"] == pytest.approx(239_858, abs=1)
    assert full["groups_with_rivals_sharing"] == 0
    assert full["expected_total_km"] < group_only["expected_total_km"]
    assert full["actual_total_km"] < group_only["actual_total_km"] < fifa["actual_total_km"]


def test_actual_tournament_has_every_match(world):
    assert play_probabilities(actual_plays(world[1]), 48).sum() == 64
