"""Smoke- & Invarianten-Tests für den WC-2026-Kern (src/wc)."""
import math

from src.wc.loader import load_cities, load_teams, load_matches, team_venues
from src.wc.geo import haversine_km, leg
from src.wc.travel import all_travel
from src.wc.scoring import score
from src.wc.profiles import PROFILES, weighted_objective
from src.wc.optimizer import optimize, warm_start


def test_data_integrity():
    cities, teams = load_cities(), load_teams()
    assert len(cities) == 16
    assert len(teams) == 48
    groups = {}
    for t in teams.values():
        groups.setdefault(t.group, []).append(t)
    assert len(groups) == 12
    assert all(len(v) == 4 for v in groups.values())


def test_schedule_counts():
    matches = load_matches()
    assert len(matches) == 72  # 12 Gruppen x 6 Spiele
    tv = team_venues(matches)
    assert all(len(v) == 3 for v in tv.values())  # jedes Team 3 Gruppenspiele


def test_haversine_symmetry_and_known_distance():
    # NY <-> LA grob ~ 3940 km
    cities = load_cities()
    ny, la = cities["NYNJ"], cities["LAX"]
    d = haversine_km(ny.lat, ny.lon, la.lat, la.lon)
    assert 3800 < d < 4100
    assert math.isclose(d, haversine_km(la.lat, la.lon, ny.lat, ny.lon))


def test_optimizer_improves_or_matches_baseline():
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    base = warm_start(tv)
    base_tr = all_travel(base, tv, cities)
    base_obj = weighted_objective(score(base, base_tr, teams, cities), "balanced")
    res = optimize(teams, cities, tv, profile="balanced", iterations=3000, seed=42)
    assert res.objective <= base_obj + 1e-6


def test_determinism():
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    r1 = optimize(teams, cities, tv, iterations=2000, seed=7)
    r2 = optimize(teams, cities, tv, iterations=2000, seed=7)
    assert r1.assignment == r2.assignment
    assert math.isclose(r1.objective, r2.objective)


def test_schedule_has_knockout_and_provenance():
    import json
    from src.wc.loader import DATA
    sched = json.loads((DATA / "match_schedule.json").read_text())
    assert len(sched["group_matches"]) == 72
    assert len(sched["knockout"]) == 32          # R32..Finale
    assert "venue_provenance" in sched           # vom Importer gesetzt
    # K.o.-Slot-Struktur muss Finale (M104) enthalten
    assert any(k["match_id"] == "M104" and k["round"] == "FINAL" for k in sched["knockout"])


def test_pareto_frontier_nondominated_and_deterministic():
    """cap=4 (Explorationsmodus): echte Mehrziel-Front (>=2, keine Dominanz, deterministisch)."""
    from src.wc.pareto import sample_pareto_frontier, dominates
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    fr = sample_pareto_frontier(teams, cities, tv, master_seed=42,
                                iterations=1500, n_interior=4, cap=4)
    assert fr.n_non_dominated >= 2
    pts = fr.points
    for i, a in enumerate(pts):
        for j, b in enumerate(pts):
            if i != j:
                assert not dominates(a, b)
    fr2 = sample_pareto_frontier(teams, cities, tv, master_seed=42,
                                 iterations=1500, n_interior=4, cap=4)
    assert [p.label for p in fr.points] == [p.label for p in fr2.points]


def test_pareto_collapses_under_cap3():
    """Ehrliche Konsequenz von cap=3: markt UND ops sind über ALLE Front-Punkte
    konstant -> kein echter Trade-off mehr (single-objective min-Reise). Die Front
    besteht nur aus reise-Gleichständen."""
    from src.wc.pareto import sample_pareto_frontier
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    fr = sample_pareto_frontier(teams, cities, tv, master_seed=42,
                                iterations=1500, n_interior=4, cap=3)
    markts = {round(p.scores.markt, 3) for p in fr.points}
    opss = {round(p.scores.ops, 3) for p in fr.points}
    assert len(markts) == 1 and len(opss) == 1, (markts, opss)  # konstant -> kollabiert


def test_all_profiles_run():
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    for p in PROFILES:
        res = optimize(teams, cities, tv, profile=p, iterations=1000, seed=1)
        assert res.scores.total_km > 0


# ---------------------------------------------------------------------------
# Audit-Remediation: Tests für die zentralen Claims (P0.3)
# ---------------------------------------------------------------------------
import json as _json
from src.wc.loader import DATA as _DATA
from src.wc.geo import LOCAL_TRANSFER_KM as _LT  # Sockel f. Camp==Spielort


def _hav(la1, lo1, la2, lo2):
    import math
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _independent_team_venues():
    sched = _json.loads((_DATA / "match_schedule.json").read_text())["group_matches"]
    tv = {}
    for m in sched:
        for t in (m["home"], m["away"]):
            tv.setdefault(t, []).append(m["venue"])
    return tv


def test_venue_provenance_zero_fallback():
    """Kern-Integritätsclaim: 72/72 offiziell, 0 Fallback (nicht nur Key-Existenz)."""
    sched = _json.loads((_DATA / "match_schedule.json").read_text())
    assert sched["venue_provenance"]["group_model_fallback"] == 0
    assert sched["venue_provenance"]["group_official"] == 72
    assert all(m["venue_source"] == "fifa_official" for m in sched["group_matches"])


def test_every_match_venue_resolves_to_city():
    cities = load_cities()
    sched = _json.loads((_DATA / "match_schedule.json").read_text())["group_matches"]
    for m in sched:
        assert m["venue"] in cities, f"unbekannte Venue-ID {m['venue']} in {m['match_id']}"


def test_scores_total_km_matches_independent_recompute():
    """scores.total_km == unabhängige Round-Trip-Nachrechnung (eigene Haversine)."""
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    coords = {cid: (c.lat, c.lon) for cid, c in cities.items()}
    itv = _independent_team_venues()
    res = optimize(teams, cities, tv, profile="balanced", iterations=2000, seed=3)
    indep = 0.0
    for t, base in res.assignment.items():
        bla, blo = coords[base]
        for v in itv[t]:
            if v != base:
                vla, vlo = coords[v]
                indep += 2 * _hav(bla, blo, vla, vlo)
            else:
                indep += _LT                      # Camp==Spielort: Local-Transfer-Sockel
    assert abs(res.scores.total_km - indep) < 1.0, (res.scores.total_km, indep)


def test_headline_km_regression():
    """FIFA-Baseline & naive Baseline unabhängig nachgerechnet (Regressionsgrenze)."""
    cities = load_cities()
    coords = {cid: (c.lat, c.lon) for cid, c in cities.items()}
    camps = _json.loads((_DATA / "fifa_base_camps.json").read_text())["base_camps"]
    itv = _independent_team_venues()

    fifa = 0.0
    for t, v in itv.items():
        c = camps[t]
        for ven in v:
            vla, vlo = coords[ven]
            fifa += 2 * _hav(c["lat"], c["lon"], vla, vlo)
    assert round(fifa) == 239858, round(fifa)

    base = 0.0
    for t, v in itv.items():
        first = v[0]
        fla, flo = coords[first]
        for ven in v:
            if ven != first:
                vla, vlo = coords[ven]
                base += 2 * _hav(fla, flo, vla, vlo)
            else:
                base += _LT                       # Camp==Spielort (1. Spiel): Sockel
    assert round(base) == 211485, round(base)


def test_canonical_solution_is_stable_and_known():
    """Kanonische Lösung (cap=3) ist deterministisch, feasibel und auf dem Wert."""
    from src.wc.canonical import canonical_solution, CANON
    from src.wc.scoring import is_feasible
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    r1 = canonical_solution(teams, cities, tv)
    assert is_feasible(r1.assignment, CANON["cap"])          # harte Kapazität eingehalten
    assert round(r1.scores.total_km) == 187270, round(r1.scores.total_km)
    r2 = canonical_solution(teams, cities, tv)
    assert r1.assignment == r2.assignment  # deterministisch (exakter Solver)


def test_sa_reaches_exact_km_optimum():
    """Reine km-Minimierung muss das exakt-separierbare Optimum treffen (164.160)."""
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    coords = {cid: (c.lat, c.lon) for cid, c in cities.items()}
    itv = _independent_team_venues()
    def team_cost(cc, vs):
        return sum(_LT if v == cc else
                   2 * _hav(coords[cc][0], coords[cc][1], coords[v][0], coords[v][1])
                   for v in vs)
    exact = 0.0
    for t, vs in itv.items():
        best = min(cities, key=lambda cc: team_cost(cc, vs))
        exact += team_cost(best, vs)
    # cap=48 = effektiv UNBESCHRÄNKT: separierbares km-Optimum muss exakt getroffen
    # werden (mit der harten Default-Kapazität cap=3 wäre 164.160 infeasibel).
    res = optimize(teams, cities, tv, weights={"reise": 1.0, "markt": 0.0, "ops": 0.0},
                   iterations=15000, seed=1, cap=48)
    assert abs(res.scores.total_km - exact) < 1.0, (res.scores.total_km, exact)


def test_incremental_search_matches_full_recompute_stepwise():
    """Belegt Schritt für Schritt, dass der INKREMENTELLE Suchpfad in JEDEM Move
    (Swap UND Einzel-Move) dasselbe Delta, dieselbe Akzeptanz-Entscheidung UND
    dieselbe HARTE Feasibility-Entscheidung trifft wie eine Voll-Neuberechnung.
    Geprüft für cap=3 (Swap-getrieben) und cap=4 (gemischt). Erst damit sind der
    600x-Umbau UND die inkrementelle Kapazitätsprüfung verteidigt."""
    from src.wc.travel import all_travel as _all_travel
    from src.wc.scoring import score as _score
    from src.wc.optimizer import _feasible_start, _tables
    from src.wc.profiles import objective_from_weights, PROFILES
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    W = PROFILES["balanced"]
    km, tz = _tables(teams, cities, tv)
    tids = list(teams.keys())

    def full_obj(asg):
        return objective_from_weights(_score(asg, _all_travel(asg, tv, cities), teams, cities), W)

    for cap in (3, 4):
        for seed in (1, 2):
            trace = []
            optimize(teams, cities, tv, profile="balanced", iterations=2500,
                     seed=seed, cap=cap, trace=trace)
            ref, counts = _feasible_start(tids, km, tz, cities, cap)
            cur = full_obj(ref)
            moves = 0
            for rec in trace:
                k = rec[0]
                if k == "skip":
                    continue
                if k == "infeasible":          # Einzel-Move in volle Stadt -> hart verworfen
                    _, ti, old, new = rec
                    assert counts[new] >= cap, (cap, seed, "als infeasibel verworfen, aber Platz frei")
                    continue
                if k == "single":
                    _, ti, old, new, delta_inc, temp, rnd, acc = rec
                    assert ref[ti] == old
                    assert counts[new] < cap, (cap, seed, "Einzel-Move ausgeführt, aber Stadt voll")
                    cand = dict(ref); cand[ti] = new
                else:                          # swap
                    _, t1, t2, a, b, delta_inc, temp, rnd, acc = rec
                    assert ref[t1] == a and ref[t2] == b
                    cand = dict(ref); cand[t1] = b; cand[t2] = a
                delta_full = full_obj(cand) - cur
                assert abs(delta_full - delta_inc) < 1e-6, (cap, seed, k, delta_full, delta_inc)
                if rnd is None:
                    assert delta_full <= 1e-6, (cap, seed, "noRand aber delta_full>0", delta_full)
                    acc_full = True
                else:
                    acc_full = rnd < math.exp(-delta_full / max(temp, 1e-9))
                assert acc_full == acc, (cap, seed, delta_full, rnd, acc_full, acc)
                if acc:
                    if k == "single":
                        counts[old] -= 1; counts[new] += 1
                    ref = cand; cur = cur + delta_full
                moves += 1
            assert moves > 1000, f"zu wenige Moves verglichen ({moves})"


def test_optimizer_never_returns_infeasible():
    """Über mehrere Seeds und beide Cap-Modi darf NIE eine cap-verletzende Lösung
    zurückkommen (harte Durchsetzung)."""
    from src.wc.scoring import is_feasible, max_city_load
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    for cap in (3, 4):
        for seed in range(1, 7):
            r = optimize(teams, cities, tv, profile="balanced",
                         iterations=4000, seed=seed, cap=cap)
            assert is_feasible(r.assignment, cap), (cap, seed, max_city_load(r.assignment))


def test_exact_solver_optimal_lower_bound():
    """Exakter Transport-Solver (cap=3) ist feasibel und eine UNTERE SCHRANKE:
    keine SA-Lösung darf eine kleinere Reise haben (belegt Optimalität)."""
    from src.wc.exact import exact_min_reise
    from src.wc.scoring import is_feasible
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    ex = exact_min_reise(teams, cities, tv, cap=3)
    assert is_feasible(ex.assignment, 3)
    for seed in (1, 2, 3):
        sa = optimize(teams, cities, tv, profile="balanced", iterations=6000, seed=seed, cap=3)
        assert sa.scores.reise >= ex.scores.reise - 1.0, (sa.scores.reise, ex.scores.reise)


def test_market_uses_real_metro_data_not_capacity():
    """markt-Achse nutzt jetzt echte Marktgröße (Metro), nicht Stadionkapazität."""
    from src.wc.scoring import market_scores
    cities = load_cities()
    ms = market_scores(cities)
    assert ms["MEX"] == max(ms.values())   # Mexico City = größter Markt
    assert ms["MEX"] > ms["KAN"]
    assert ms["DAL"] < ms["MEX"]           # trotz größter Stadionkapazität nicht top


def test_cap_sensitivity_feasible_monotone_consistent():
    """Cap-Sensitivität: cap=2 infeasibel (untere Grenze), cap=3==kanonisch,
    km monoton nicht-steigend mit cap, Kollaps nur bei cap=3."""
    from tools.cap_sensitivity import analyse
    d = analyse()  # enthaelt bereits interne asserts (feasibility/monotonie/konsistenz)
    by = {r["cap"]: r for r in d["rows"]}
    assert by[2]["feasible"] is False                  # 32 Slots < 48 -> infeasibel
    assert by[3]["feasible"] and by[3]["km"] == round(d["canonical_km"])
    feas = [r for r in d["rows"] if r["feasible"]]
    kms = [r["km"] for r in feas]
    assert kms == sorted(kms, reverse=True)            # monoton nicht-steigend
    assert by[3]["multiobj_collapse"] is True          # cap=3 kollabiert
    assert by[4]["multiobj_collapse"] is False         # cap>=4 Mehrziel aktiv


def test_group_venues_match_independent_fbref_source():
    """#6: 72 Gruppen-Spielorte gegen unabhaengige Zweitquelle (FBref) pruefen.
    Importdaten stammen aus ESPN; FBref ist eine davon unabhaengige Quelle.
    Erwartung: vollstaendige Uebereinstimmung (am 2026-06-27 verifiziert)."""
    import json
    from pathlib import Path
    DATA = Path(__file__).resolve().parents[1] / "data"
    ref = json.loads((DATA / "venue_crosscheck_fbref.json").read_text())["venues"]
    grp = json.loads((DATA / "match_schedule.json").read_text())["group_matches"]
    assert len(ref) == 72
    diffs = []
    for m in grp:
        key = f"MD{m['matchday']}:" + "+".join(sorted((m["home"], m["away"])))
        assert key in ref, f"FBref-Quelle kennt Paarung nicht: {key}"
        if ref[key] != m["venue"]:
            diffs.append((key, "FBref=" + ref[key], "unser=" + m["venue"]))
    assert not diffs, f"Spielort-Abweichung ggue. FBref: {diffs}"


def test_dossier_consistent_with_travel():
    from src.wc.dossier import team_dossier
    from src.wc.canonical import canonical_solution
    from src.wc.travel import compute_team_travel
    cities, teams = load_cities(), load_teams()
    matches = load_matches(); tv = team_venues(matches)
    asg = canonical_solution(teams, cities, tv).assignment
    txt = team_dossier("GER", asg["GER"], teams, cities, matches)
    assert cities[asg["GER"]].city in txt          # Basislager genannt
    assert txt.count("| Charter |") + txt.count("| Local-Transfer |") == 3   # 3 Spiele
    tt = compute_team_travel("GER", asg["GER"], tv["GER"], cities)
    assert f"{tt.km:,.0f} km" in txt               # Summe stimmt mit travel überein


def test_whatif_noop_equals_canonical():
    from src.wc.whatif import whatif
    from src.wc.canonical import canonical_solution
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    assert round(whatif(teams, cities, tv).scores.total_km) == \
           round(canonical_solution(teams, cities, tv).scores.total_km)


def test_whatif_force_respected_and_not_cheaper():
    from src.wc.whatif import whatif
    from src.wc.canonical import canonical_solution
    from src.wc.scoring import is_feasible
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    canon = canonical_solution(teams, cities, tv)
    r = whatif(teams, cities, tv, force={"GER": "MEX"})
    assert r.assignment["GER"] == "MEX"
    assert is_feasible(r.assignment, 3)
    assert r.scores.reise >= canon.scores.reise - 1.0   # Zusatz-Constraint: nie billiger


def test_whatif_blackout_needs_slack():
    """Ehrliche Datenkonsequenz: cap=3 hat NULL Slack -> jede Sperrung infeasibel.
    Blackout funktioniert erst mit cap=4 (Slack)."""
    from src.wc.whatif import whatif, InfeasibleScenario
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    try:
        whatif(teams, cities, tv, forbid=["LAX"], cap=3)
        assert False, "forbid unter cap=3 müsste infeasibel sein"
    except InfeasibleScenario:
        pass
    r = whatif(teams, cities, tv, forbid=["LAX", "SEA"], cap=4)   # cap=4 hat Slack
    assert all(v not in ("LAX", "SEA") for v in r.assignment.values())


def test_whatif_collision_and_overforbid_detected():
    from src.wc.whatif import whatif, InfeasibleScenario
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    for kw in (dict(force={"GER": "LAX"}, forbid=["LAX"]),
               dict(forbid=list(cities)[:14], cap=3)):
        try:
            whatif(teams, cities, tv, **kw)
            assert False, f"hätte infeasibel sein müssen: {kw}"
        except InfeasibleScenario:
            pass


def test_is_feasible_detects_violation():
    """Mutationsprobe: eine künstlich cap-verletzende Zuordnung MUSS als
    ungültig erkannt werden."""
    from src.wc.scoring import is_feasible, max_city_load
    cities, teams = load_cities(), load_teams()
    tv = team_venues(load_matches())
    r = optimize(teams, cities, tv, profile="balanced", iterations=2000, seed=1, cap=3)
    assert is_feasible(r.assignment, 3)
    bad = dict(r.assignment)
    victim = [t for t in bad if bad[t] != "NYNJ"][:4]   # 4 Teams in EINE Stadt zwingen
    for t in victim:
        bad[t] = "NYNJ"
    assert max_city_load(bad) >= 4
    assert not is_feasible(bad, 3)   # muss als ungültig erkannt werden
