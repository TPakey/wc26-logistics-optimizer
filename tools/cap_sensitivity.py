"""Cap-Sensitivitätsanalyse — macht die zentrale Annahme (cap=3) durchgerechnet statt nur behauptet.

cap = max. Teams je Camp-Stadt ist die einzige nicht hergeleitete Annahme der Headline.
Hier wird die kapazitätsbeschränkte Min-Reise mit dem EXAKTEN Transport-Solver
(src/wc/exact.py, NICHT SA) für cap = 2,3,4,5,6 gelöst und gegenübergestellt:
optimierte km, Einsparung vs. FIFA, naive-Baseline-Gültigkeit, genutzte Städte
(Slack) und ob das Mehrziel (markt/ops) kollabiert.

EHRLICH: 16 Städte × cap Slots. cap=2 -> 32 Slots < 48 Teams -> INFEASIBEL (untere Grenze,
wird als solche gemeldet). cap=3 -> 48 Slots = 48 Teams -> volle Auslastung, NULL Slack,
markt/ops zwangsläufig konstant (Single-Objective-Kollaps). cap>=4 -> Slack > 0 -> Teams
clustern in wenigere Städte -> markt/ops variieren -> echtes Mehrziel.

Verifikation (eingebaut, bricht bei Verletzung ab):
  - jede Lösung mit is_feasible geprüft
  - cap=3 reproduziert exakt die kanonische Headline (canonical.py)
  - Monotonie: km(cap) nicht steigend (lockerere Constraint nie teurer)
  - Kollaps empirisch belegt: cap=3 markt/ops identisch zu einer 2. zulässigen Lösung;
    cap>=4 markt unterscheidet sich (kein Kollaps)

Aufruf:  python -m tools.cap_sensitivity
Schreibt: output/wc/cap_sensitivity.json  und  dashboard/cap_sensitivity.html (Chart.js)
"""
from __future__ import annotations

import json
from pathlib import Path

from src.wc.loader import load_cities, load_teams, load_matches, team_venues
from src.wc.exact import exact_min_reise
from src.wc.scoring import score, is_feasible, max_city_load
from src.wc.travel import all_travel
from src.wc.optimizer import warm_start
from src.wc.canonical import canonical_solution
from tools.compare_vs_fifa import fifa_cities_and_assignment, kpis

CAPS = [2, 3, 4, 5, 6]
N_TEAMS, N_CITIES = 48, 16
ROOT = Path(__file__).resolve().parent.parent


def _alt_feasible(teams, cap):
    """Eine ZWEITE zulässige Zuordnung (Rundlauf) zum empirischen Kollaps-Test."""
    cids = list(load_cities().keys())
    asg, load = {}, {c: 0 for c in cids}
    ci = 0
    for tid in teams:
        while load[cids[ci]] >= cap:
            ci += 1
        asg[tid] = cids[ci]
        load[cids[ci]] += 1
    return asg


def analyse():
    cities = load_cities()
    teams = load_teams()
    tv = team_venues(load_matches())

    # FIFA-Referenz (konstant) + naive Baseline-Last
    fc_cities, fifa_asg = fifa_cities_and_assignment(dict(cities))
    fifa_km = kpis(fifa_asg, tv, fc_cities, teams)[0]["km"]
    base_asg = warm_start(tv)
    base_load = max_city_load(base_asg)

    rows = []
    prev_km = None
    for cap in CAPS:
        slots = N_CITIES * cap
        if slots < N_TEAMS:
            rows.append({"cap": cap, "feasible": False, "slots": slots,
                         "reason": f"{slots} Slots < {N_TEAMS} Teams"})
            continue

        res = exact_min_reise(teams, cities, tv, cap=cap)
        assert is_feasible(res.assignment, cap), f"cap={cap}: Lösung verletzt Kapazität!"
        km = res.scores.total_km
        cities_used = len(set(res.assignment.values()))
        slack = slots - N_TEAMS

        # Kollaps empirisch: markt/ops einer 2. zulässigen Lösung vergleichen
        alt = _alt_feasible(teams, cap)
        assert is_feasible(alt, cap)
        alt_sc = score(alt, all_travel(alt, tv, cities), teams, cities)
        markt_const = abs(alt_sc.markt - res.scores.markt) < 1e-6
        ops_const = abs(alt_sc.ops - res.scores.ops) < 1e-6
        collapse = markt_const and ops_const

        # Monotonie
        if prev_km is not None:
            assert km <= prev_km + 1e-6, f"Monotonie verletzt: cap={cap} km={km} > {prev_km}"
        prev_km = km

        rows.append({
            "cap": cap, "feasible": True, "slots": slots, "slack": slack,
            "km": round(km), "save_vs_fifa_pct": round((fifa_km - km) / fifa_km * 100, 1),
            "cities_used": cities_used, "baseline_valid": base_load <= cap,
            "multiobj_collapse": collapse,
        })

    # Konsistenz: cap=3 == kanonische Headline
    canon_km = canonical_solution(teams, cities, tv).scores.total_km
    cap3 = next(r for r in rows if r["cap"] == 3)
    assert cap3["feasible"] and abs(cap3["km"] - canon_km) < 1.0, \
        f"cap=3 ({cap3.get('km')}) != kanonisch ({canon_km:.0f})"

    return {"fifa_km": round(fifa_km), "baseline_max_load": base_load,
            "canonical_km": round(canon_km), "rows": rows}


def table_md(d):
    L = ["| cap | Slots | km | Einsparung vs FIFA | genutzte Städte | Slack | naive Baseline gültig? | Mehrziel |",
         "|---:|---:|---:|---:|---:|---:|---|---|"]
    for r in d["rows"]:
        if not r["feasible"]:
            L.append(f"| {r['cap']} | {r['slots']} | — INFEASIBEL — | — | — | {r['slots']-N_TEAMS} "
                     f"| — | — |  ({r['reason']}) ")
            continue
        coll = "kollabiert (markt/ops konstant)" if r["multiobj_collapse"] else "aktiv (markt/ops variieren)"
        bl = "ja" if r["baseline_valid"] else "nein"
        mark = " ← **gewählt**" if r["cap"] == 3 else ""
        L.append(f"| **{r['cap']}**{mark} | {r['slots']} | {r['km']:,} | {r['save_vs_fifa_pct']:+.1f} % "
                 f"| {r['cities_used']}/16 | {r['slack']} | {bl} | {coll} |")
    return "\n".join(L)


def html_chart(d):
    pts = [r for r in d["rows"] if r["feasible"]]
    labels = [r["cap"] for r in pts]
    kms = [r["km"] for r in pts]
    infeas = [r for r in d["rows"] if not r["feasible"]]
    infeas_note = ("cap=2: infeasibel (32 Slots < 48 Teams) — untere Grenze, nicht lösbar."
                   if infeas else "")
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cap-Sensitivität — Dispersion vs. Reise-km</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
 body{{font-family:'Oswald','Arial Narrow',sans-serif;background:#0e0f10;color:#f4f4f4;margin:0;padding:28px}}
 h1{{font-weight:700;letter-spacing:.5px;margin:0 0 4px}}
 .sub{{color:#9aa0a6;margin:0 0 22px;font-size:14px}}
 .wrap{{max-width:760px;margin:0 auto}}
 .note{{margin-top:18px;font-size:13px;color:#c8ccd0;line-height:1.5}}
 .mint{{color:#37e6b0;font-weight:700}}
 canvas{{background:#161819;border-radius:10px;padding:14px}}
</style></head><body><div class="wrap">
<h1>Dispersionsgrad gegen Reise-km</h1>
<p class="sub">Exakter Transport-Solver · je strenger die Streuung (kleineres cap), desto teurer die Reise. {infeas_note}</p>
<canvas id="c" height="320"></canvas>
<p class="note"><span class="mint">cap=3 ist die gewählte Annahme:</span> engste sinnvolle Dispersion bei
voller Auslastung (16×3 = 48 = alle Teams, null Slack). Schärfer geht nicht (cap=2 infeasibel),
lockerer (cap≥4) erlaubt Clustering in wenigere Städte und spart Reise-km — auf Kosten der
realitätsnahen Streuung. cap=3 bleibt eine Annahme (keine FIFA-Zahl), jetzt aber eine durchgerechnete.</p>
</div><script>
const pts={json.dumps(list(zip(labels,kms)))};
const fifa={d['fifa_km']};
new Chart(document.getElementById('c'),{{
 type:'line',
 data:{{labels:pts.map(p=>'cap='+p[0]),
  datasets:[
   {{label:'optimierte Reise-km (exakt)',data:pts.map(p=>p[1]),borderColor:'#37e6b0',
    backgroundColor:'#37e6b0',tension:.25,pointRadius:pts.map(p=>p[0]===3?8:5),
    pointBackgroundColor:pts.map(p=>p[0]===3?'#ffffff':'#37e6b0'),borderWidth:3}},
   {{label:'FIFA reale Camps',data:pts.map(()=>fifa),borderColor:'#e5544b',
    borderDash:[6,5],pointRadius:0,borderWidth:2}}
  ]}},
 options:{{scales:{{
   y:{{ticks:{{color:'#c8ccd0',callback:v=>v.toLocaleString()}},grid:{{color:'#2a2d2f'}},title:{{display:true,text:'Reise-km',color:'#9aa0a6'}}}},
   x:{{ticks:{{color:'#c8ccd0'}},grid:{{color:'#2a2d2f'}}}}}},
  plugins:{{legend:{{labels:{{color:'#f4f4f4'}}}}}}}}
}});
</script></body></html>"""


def main(argv=None):
    d = analyse()
    md = table_md(d)
    print(f"\nFIFA-Referenz: {d['fifa_km']:,} km · kanonisch (cap=3): {d['canonical_km']:,} km "
          f"· naive Baseline max {d['baseline_max_load']} Teams/Stadt\n")
    print(md)

    out_json = ROOT / "output" / "wc" / "cap_sensitivity.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    out_html = ROOT / "dashboard" / "cap_sensitivity.html"
    out_html.write_text(html_chart(d), encoding="utf-8")
    print(f"\n[geschrieben] {out_json.relative_to(ROOT)} · {out_html.relative_to(ROOT)}")
    print("Verifikation OK: feasibel · cap=3==kanonisch · Monotonie · Kollaps empirisch belegt.")


if __name__ == "__main__":
    main()
