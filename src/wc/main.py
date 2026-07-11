"""CLI-Einstiegspunkt — FIFA World Cup 2026 Logistics Optimizer.

Beispiele:
    python -m src.wc.main                         # Balanced-Profil, Default-Iterationen
    python -m src.wc.main --profile team_health --iterations 40000
    python -m src.wc.main --compare-all           # alle Profile vergleichen
    python -m src.wc.main --baseline              # nur Warm-Start (Spielort MD1) bewerten
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .loader import load_cities, load_teams, load_matches, team_venues
from .travel import all_travel
from .scoring import score
from .profiles import PROFILES, weighted_objective
from .optimizer import optimize, warm_start


def _baseline(teams, cities, tv, profile):
    a = warm_start(tv)
    tr = all_travel(a, tv, cities)
    sc = score(a, tr, teams, cities)
    return a, sc, weighted_objective(sc, profile)


def run(profile: str, iterations: int, seed: int, out: Path | None):
    cities = load_cities()
    teams = load_teams()
    tv = team_venues(load_matches())

    _, base_sc, base_obj = _baseline(teams, cities, tv, profile)
    res = optimize(teams, cities, tv, profile=profile, iterations=iterations, seed=seed)

    print(f"\n=== FIFA WC 2026 — Basislager-Optimierung (Profil: {profile}) ===")
    print(f"Baseline (Spielort MD1):  {base_sc.total_km:>10,.0f} km | "
          f"{base_sc.total_co2_t:>7,.1f} t CO2 | obj {base_obj:,.0f}")
    print(f"Optimiert ({iterations} it):  {res.scores.total_km:>10,.0f} km | "
          f"{res.scores.total_co2_t:>7,.1f} t CO2 | obj {res.objective:,.0f}")
    delta = (res.scores.total_km - base_sc.total_km) / base_sc.total_km * 100
    print(f"Reise-km gg. Baseline:    {delta:+.1f} %")
    print("\nBasislager je Team:")
    for tid in sorted(res.assignment):
        print(f"  {tid} ({teams[tid].group})  ->  {res.assignment[tid]} "
              f"({cities[res.assignment[tid]].city})")

    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({
            "profile": profile, "iterations": iterations, "seed": seed,
            "scores": res.scores.as_dict(),
            "baseline_scores": base_sc.as_dict(),
            "assignment": res.assignment,
        }, ensure_ascii=False, indent=2))
        print(f"\ngeschrieben: {out}")


def run_pareto(iterations: int, seed: int, n_interior: int, out: Path | None):
    from .pareto import sample_pareto_frontier, DIMS
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    fr = sample_pareto_frontier(teams, cities, tv, master_seed=seed,
                                iterations=iterations, n_interior=n_interior, verbose=True)
    print(f"\n=== Pareto-Front: {fr.n_non_dominated} nicht-dominierte Lösungen "
          f"({fr.n_profiles_run if hasattr(fr,'n_profiles_run') else len(fr.all_evaluated)} Läufe) ===")
    print(f"{'Label':<16}{'km':>11}{'CO2(t)':>9}{'markt':>9}{'ops':>10}")
    for p in fr.points:
        s = p.scores
        print(f"{p.label:<16}{s.total_km:>11,.0f}{s.total_co2_t:>9,.0f}"
              f"{s.markt:>9,.0f}{s.ops:>10,.0f}")
    print("\nBeste je Dimension:")
    for d in DIMS:
        b = fr.best_by(d)
        print(f"  {d:<14}-> {b.label} ({b.scores.total_km:,.0f} km)")
    out = out or (Path("output/wc/pareto.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(fr.to_dict(), ensure_ascii=False, indent=2))
    print(f"\ngeschrieben: {out}")


def compare_all(iterations: int, seed: int):
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    print(f"\n=== Profilvergleich ({iterations} Iterationen, seed {seed}) ===")
    print(f"{'Profil':<16}{'km':>12}{'CO2 (t)':>12}{'obj':>14}")
    for p in PROFILES:
        res = optimize(teams, cities, tv, profile=p, iterations=iterations, seed=seed)
        print(f"{p:<16}{res.scores.total_km:>12,.0f}{res.scores.total_co2_t:>12,.1f}"
              f"{res.objective:>14,.0f}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="FIFA World Cup 2026 Logistics Optimizer")
    ap.add_argument("--profile", default="balanced", choices=list(PROFILES))
    ap.add_argument("--iterations", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--compare-all", action="store_true")
    ap.add_argument("--pareto", action="store_true", help="Pareto-Front über die 3 Dimensionen")
    ap.add_argument("--n-interior", type=int, default=8, help="zufällige Interior-Profile (Pareto)")
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    if args.pareto:
        run_pareto(args.iterations, args.seed, args.n_interior, args.out)
    elif args.compare_all:
        compare_all(args.iterations, args.seed)
    elif args.baseline:
        cities, teams = load_cities(), load_teams()
        tv = team_venues(load_matches())
        _, sc, obj = _baseline(teams, cities, tv, args.profile)
        print(f"Baseline {args.profile}: {sc.total_km:,.0f} km | "
              f"{sc.total_co2_t:,.1f} t CO2 | obj {obj:,.0f}")
    else:
        run(args.profile, args.iterations, args.seed, args.out)


if __name__ == "__main__":
    main()
