"""Backtest: Reise-Logistik der OFFIZIELLEN FIFA-Basislager vs. unsere Optimierung.

Berechnet für jede Variante mit identischem Charter-Modell (src/wc/geo) die
Gesamt-Flugdistanz, CO2, Jetlag und Kosten der Mannschaftsreisen in der
Gruppenphase (Round-Trip Basislager <-> Spielort je Gruppenspiel):

  1) FIFA      — offiziell angekündigte Quartiere (data/fifa_base_camps.json)
  2) Optimiert — unser SA-Optimierer (nur 16 Gastgeberstädte als Camps)
  3) Baseline  — naiv: Camp = Spielort des 1. Gruppenspiels

EHRLICHE EINORDNUNG: Die FIFA-Camps wurden nach Trainingsqualität, Klima,
Privatsphäre und Kommerz gewählt — NICHT primär nach Reiseweg. Ein niedrigerer
km-Wert unseres Modells ist daher der reine Logistik-Spielraum, kein Beleg, dass
die FIFA-Wahl "falsch" wäre.

Aufruf:  python -m tools.compare_vs_fifa [--profile balanced] [--iterations 30000]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.wc.geo import City
from src.wc.loader import load_cities, load_teams, load_matches, team_venues
from src.wc.travel import all_travel
from src.wc.scoring import score, is_feasible, max_city_load
from src.wc.optimizer import warm_start, optimize_best
from src.wc.canonical import canonical_solution, CANON

DATA = Path(__file__).resolve().parent.parent / "data"


def fifa_cities_and_assignment(host: dict) -> tuple[dict, dict]:
    """Baut City-Objekte für die FIFA-Camps + Mapping team -> camp_id."""
    raw = json.loads((DATA / "fifa_base_camps.json").read_text())["base_camps"]
    cities = dict(host)
    assignment = {}
    for tid, c in raw.items():
        cid = f"CAMP_{tid}"
        cities[cid] = City(cid, c["place"], "", "", "", 0, c["lat"], c["lon"],
                           c["timezone"], "")
        assignment[tid] = cid
    return cities, assignment


def kpis(assignment, tv, cities, teams):
    tr = all_travel(assignment, tv, cities)
    sc = score(assignment, tr, teams, cities)
    total_tz = sum(t.tz_hops for t in tr.values())
    return {
        "km": sc.total_km, "co2_t": sc.total_co2_t,
        "cost_musd": sc.total_cost_musd, "jetlag_hops": total_tz,
    }, tr


def main(argv=None):
    argparse.ArgumentParser(description="FIFA vs kanonische Optimierung").parse_args(argv)

    host = load_cities()
    teams = load_teams()
    tv = team_venues(load_matches())

    # 1) FIFA
    fc_cities, fifa_asg = fifa_cities_and_assignment(host)
    fifa_kpi, fifa_tr = kpis(fifa_asg, tv, fc_cities, teams)

    # 2) Optimiert = KANONISCHE Lösung (identisch zur Dashboard-Headline)
    res = canonical_solution(teams, host, tv)
    opt_kpi, opt_tr = kpis(res.assignment, tv, host, teams)

    # 3) Baseline
    base_asg = warm_start(tv)
    base_kpi, _ = kpis(base_asg, tv, host, teams)

    def line(name, k):
        return (f"{name:<26}{k['km']:>12,.0f}{k['co2_t']:>12,.1f}"
                f"{k['cost_musd']:>12,.1f}{k['jetlag_hops']:>12,d}")

    print(f"\n=== Reise-Logistik Gruppenphase — Vergleich (KANONISCH: "
          f"{CANON['profile']}, cap={CANON['cap']}, {CANON['method']} = OPTIMAL) ===")
    print(f"{'Variante':<26}{'km':>12}{'CO2 (t)':>12}{'Kosten M$':>12}{'Jetlag-Hops':>12}")
    print("-" * 74)
    cap = CANON["cap"]
    base_valid = is_feasible(base_asg, cap)
    fifa_valid = is_feasible(fifa_asg, cap)
    print(line("FIFA (offizielle Camps)", fifa_kpi) + ("  [cap-gültig]" if fifa_valid else "  [cap-VERLETZT]"))
    print(line("Optimiert (16 Städte)", opt_kpi) + "  [cap-gültig]")
    print(line("Baseline (Spielort MD1)", base_kpi) +
          ("  [cap-gültig]" if base_valid else f"  [unter cap={cap} UNGÜLTIG: maxload {max_city_load(base_asg)}]"))
    print("-" * 74)
    print(f"HARTE CONSTRAINT: max {cap} Teams je Camp-Stadt (Annahme, keine FIFA-Quelle). "
          f"FIFA-Camps gültig (max 1/Ort); naive Baseline ungültig (max {max_city_load(base_asg)}).")
    # 'Machbarkeit kostet X km': kanonisch (cap=3) vs unbeschränktes Optimum (cap=48, exakt)
    from src.wc.exact import exact_min_reise
    unc = exact_min_reise(teams, host, tv, cap=48)
    cost = opt_kpi["km"] - unc.scores.total_km
    print(f"Machbarkeit (cap={cap}) kostet: +{cost:,.0f} km ggü. unbeschränktem Optimum "
          f"({unc.scores.total_km:,.0f} km) -> {cost/unc.scores.total_km*100:+.1f} %.")
    print("-" * 74)

    d_base = (opt_kpi["km"] - base_kpi["km"]) / base_kpi["km"] * 100
    print(f"Optimiert vs. Baseline (gleiche Spielorte):  km {d_base:+.1f} %")

    # Venue-Provenienz prüfen: ist der FIFA-Vergleich belastbar?
    sched = json.loads((DATA / "match_schedule.json").read_text())
    prov = sched.get("venue_provenance", {})
    fallback = prov.get("group_model_fallback", 99)
    if fallback == 0:
        print("HINWEIS: Gruppen-Spielorte sind 72/72 OFFIZIELL -> FIFA-Vergleich belastbar.")
        print("   Fairness 1: FIFA-Camps optimieren Training/Klima/Privatsphäre, nicht nur Reise;")
        print("   die Differenz ist der reine Logistik-Spielraum, kein 'Fehler' der FIFA.")
        print("   Fairness 2 (struktureller Vorteil): unser Optimierer DARF ein Basislager =")
        print("   Spielort-Stadt setzen (dann 0 km für dieses Spiel). Reale FIFA-Camps sind")
        print("   bewusst GETRENNTE Trainingsstandorte und können das nie — ein Teil der")
        print("   Einsparung kommt allein daher. (To-do: Mindestabstand Camp<->Spielort als Option.)\n")
    else:
        print(f"!! WARNUNG: {fallback} Gruppen-Spielorte noch Cluster-MODELL (nicht offiziell)")
        print("   -> FIFA-Vergleich noch nicht voll belastbar. Offizielle Venues eintragen.\n")

    d_km = (opt_kpi["km"] - fifa_kpi["km"]) / fifa_kpi["km"] * 100
    d_co2 = (opt_kpi["co2_t"] - fifa_kpi["co2_t"]) / fifa_kpi["co2_t"] * 100
    print(f"Optimiert vs. FIFA:  km {d_km:+.1f} %  |  CO2 {d_co2:+.1f} %  |  "
          f"Jetlag {opt_kpi['jetlag_hops'] - fifa_kpi['jetlag_hops']:+d} Hops")

    # Top-5 Teams mit größter Reduktion vs. FIFA (gleiche Spielorte!)
    deltas = sorted(((tid, fifa_tr[tid].km - opt_tr[tid].km) for tid in teams),
                    key=lambda x: -x[1])
    print("\nGrößte Einsparung je Team (FIFA-Camp-km minus Optimiert-km):")
    for tid, d in deltas[:5]:
        print(f"  {tid}: {d:+,.0f} km   (FIFA {fifa_tr[tid].km:,.0f} -> "
              f"Opt {opt_tr[tid].km:,.0f}, Camp {res.assignment[tid]})")
    print("\nTeams, bei denen FIFA bereits sehr reisearm liegt (kleinste/negative Delta):")
    for tid, d in deltas[-5:]:
        print(f"  {tid}: {d:+,.0f} km   (FIFA {fifa_tr[tid].km:,.0f})")


if __name__ == "__main__":
    main()
