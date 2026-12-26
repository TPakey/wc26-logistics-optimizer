"""Camp-Wahl ueber das GANZE Turnier, geprueft am echten Verlauf der WM 2026.

Vergleicht die realen Quartiere mit drei Arten zu optimieren:

  Tausch   dieselben realen Orte, gleich oft belegt, nur besser verteilt
           (Gastgeber bleiben). Braucht keine Annahme ueber Kapazitaeten.
  Staedte  16 Gastgeberstaedte, hoechstens 3 Teams je Stadt (Grundmodell).
  ... und jeweils nur auf die Gruppenphase oder auf das erwartete Turnier.

Alle Entscheidungen nutzen nur Wissen von VOR dem Eroeffnungsspiel (Elo). Erst die
Bewertung nimmt die echten K.-o.-Paarungen.

Aufruf:  python -m tools.compare_full_tournament [--sims 20000] [--out datei.json]
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from src.wc.canonical import canonical_solution
from src.wc.loader import load_cities, load_matches, load_teams, team_venues
from src.wc.tournament import (actual_plays, leg_costs, play_probabilities,
                               rivals_sharing_camp, simulate, solve)
from tools.compare_vs_fifa import fifa_cities_and_assignment


# Klassen der Ersparnis in Prozent fuer die Verteilung auf der Website
HISTOGRAM_EDGES = np.arange(-20.0, 0.5, 0.5)


def build(n_sims: int = 20_000, seed: int = 2026) -> dict:
    host, teams = load_cities(), load_teams()
    matches = load_matches()
    tv = team_venues(matches)
    places, fifa = fifa_cities_and_assignment(host)
    tids = list(teams)

    # Reale Orte: gleiche Koordinaten = ein Ort mit mehreren Plaetzen
    first = {}
    for t in tids:
        c = places[fifa[t]]
        first.setdefault((c.lat, c.lon), fifa[t])
    fifa = {t: first[(places[s].lat, places[s].lon)] for t, s in fifa.items()}
    real_cap = dict(Counter(fifa.values()))
    sites = list(host) + list(real_cap)
    col = {s: j for j, s in enumerate(sites)}

    g_km, k_km, g_cost, k_cost = leg_costs(teams, sites, places, tv)
    sims = simulate(teams, matches, host, n_sims, seed)
    p = play_probabilities(sims, len(tids))
    p_real = play_probabilities(actual_plays(teams), len(tids))
    expected_cost = g_cost + np.einsum("tm,ms->ts", p, k_cost)

    def pick(cost, pool, cap, **kw):
        return solve(cost[:, [col[s] for s in pool]], pool, cap, teams, **kw)

    hosts = {t: fifa[t] for t in tids if teams[t].host}
    real, city, cap3 = list(real_cap), list(host), {c: 3 for c in host}
    plans = {
        "FIFA (reale Camps)": fifa,
        "Tausch, nur Gruppenphase": pick(g_cost, real, real_cap, fixed=hosts),
        "Tausch, ganzes Turnier": pick(expected_cost, real, real_cap, fixed=hosts),
        "Staedte cap=3, bisher": canonical_solution(teams, host, tv).assignment,
        "Staedte cap=3, Gruppengegner getrennt": pick(g_cost, city, cap3),
        "Staedte cap=3, getrennt, ganzes Turnier": pick(expected_cost, city, cap3),
    }
    rows, sim_ko = {}, {}
    for name, plan in plans.items():
        j = np.array([col[plan[t]] for t in tids])
        i = np.arange(len(tids))
        group = g_km[i, j].sum()
        ko = k_km[:, j]                                  # [spiel, team]
        sim_ko[name] = sum(ko[m, sims[:, m]].sum(axis=1) for m in range(ko.shape[0]))
        rows[name] = {
            "group_km": float(group),
            "expected_total_km": float(group + (p * ko.T).sum()),
            "actual_total_km": float(group + (p_real * ko.T).sum()),
            "groups_with_rivals_sharing": rivals_sharing_camp(plan, teams),
        }
    ref = rows["FIFA (reale Camps)"]
    for name, r in rows.items():
        for k in ("group_km", "expected_total_km", "actual_total_km"):
            r[k.replace("_km", "_pct")] = (r[k] / ref[k] - 1) * 100
        total = r["group_km"] + sim_ko[name]
        saving = (total / (ref["group_km"] + sim_ko["FIFA (reale Camps)"]) - 1) * 100
        r["pct_range_90"] = [float(x) for x in np.percentile(saving, [5, 95])]
        count, _ = np.histogram(saving, bins=HISTOGRAM_EDGES)
        r["histogram"] = [int(x) for x in count]
    champion = Counter()                                  # Plausibilitaet der Simulation
    for t, q in zip(tids, p[:, -1]):
        champion[t] = float(q)
    return {"n_sims": n_sims, "plans": rows, "assignments": plans,
            "final_probability": dict(champion.most_common(8))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sims", type=int, default=20_000)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    r = build(args.sims)
    print(f"\n{'Plan':<42}{'Gruppe km':>11}{'':>8}{'erwartet':>11}{'':>8}"
          f"{'ECHT km':>11}{'':>8}  Gruppen mit Gegnern am selben Ort")
    for name, x in r["plans"].items():
        print(f"{name:<42}{x['group_km']:>11,.0f}{x['group_pct']:>+7.1f}%"
              f"{x['expected_total_km']:>11,.0f}{x['expected_total_pct']:>+7.1f}%"
              f"{x['actual_total_km']:>11,.0f}{x['actual_total_pct']:>+7.1f}%"
              f"  {x['groups_with_rivals_sharing']:>2}"
              f"   [90 %: {x['pct_range_90'][0]:+.1f} bis {x['pct_range_90'][1]:+.1f}]")
    print(f"\nFinalchancen laut {r['n_sims']} Simulationen: "
          + ", ".join(f"{t} {q:.0%}" for t, q in r["final_probability"].items()))
    if args.out:
        args.out.write_text(json.dumps(r, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
