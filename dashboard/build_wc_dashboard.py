"""Baut ein eigenständiges Dashboard im FIFA-World-Cup-26™-Broadcast-Stil
für die Basislager-Optimierung — Look & Motion nach dem echten 2026-Paket.

Design-Grundlage: docs/DESIGN_FIFA2026_MOTION.md (Recherche 2026-07-10; Modul-/
Header-Stil 2026-07-11 anhand echter Broadcast-Screenshots nachgeschärft, §7).
Konstruktions-Grammatik (aus dem echten 2026-World-Feed, belegt per Screenshot):
  - Module/Kacheln: SCHWARZE Grundfläche mit DÜNNEM Broadcast-Gradient-Trim
    (Orange→Lime→Teal→Blau→Violett) als Kante/Outline — nie als Vollfläche
    (vgl. ONSIDE-Banner, POSSESSION CONTROL, MATCH MOMENTUM).
  - Header: weiß, fett, Versal auf Schwarz. Schlüsselzahlen/aktive Werte in
    MINT-Boxen mit schwarzem Text (wie Score- und „IN CONTEST"-Boxen im TV).
  - GOLD AUSSCHLIESSLICH für Trophäe/Emblem — nie als Füll-/Dekorfarbe.
  - Score-Bug in 3 Ebenen: Kontext-Strip → schwarze Pill (Mint-Score-Boxen,
    offizielles Emblem als Mittelstück, Kit-Dots) → weiße Uhr-Pill;
    roter Dock-Chip (Nachspielzeit-Zitat) für Δ Baseline.
  - Banner-Drop für Sektionstitel, Lineup-Stagger für Cards/Bars, schwarzer
    Banner-Wipe (ONSIDE-Zitat) beim Lösungswechsel, Count-ups für Kennzahlen.
  - Typo: Anton (Ersatz für den proprietären FWC-26-Font, VERSAL) + Oswald
    (kondensierte Sub-Labels) + Noto Sans (Daten — FIFAs echtes On-Air-Pairing).
  - Motion: nur transform/opacity, prefers-reduced-motion wird respektiert.

Original-Assets: offizielles „26"-Emblem (dashboard/assets/fifa26_emblem.png,
Wikipedia-Render) wird beim Build als Data-URI eingebettet — laut Auftraggeber
für dieses private Portfolio-Projekt ausdrücklich erlaubt; Footer weist das
Dashboard als inoffizielles Fan-Projekt aus.

Daten (FIFA-Camps, Baseline, Pro-Team-km) via src.wc berechnet & eingebettet —
keine Kennzahl ist hartkodiert.

Aufruf:  python dashboard/build_wc_dashboard.py   (vorher: python -m src.wc.main --pareto)
"""
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
DATA = ROOT / "data"
OUT = ROOT / "dashboard" / "wc_dashboard.html"
EMBLEM = ROOT / "dashboard" / "assets" / "fifa26_emblem.png"

from src.wc.geo import City
from src.wc.loader import load_cities, load_teams, load_matches, team_venues
from src.wc.travel import all_travel
from src.wc.optimizer import warm_start
from src.wc.canonical import canonical_solution, CANON


def _fifa_cities_assignment(host):
    raw = json.loads((DATA / "fifa_base_camps.json").read_text())["base_camps"]
    cities = dict(host)
    asg = {}
    for tid, c in raw.items():
        cid = f"CAMP_{tid}"
        cities[cid] = City(cid, c["place"], "", "", "", 0, c["lat"], c["lon"], c["timezone"], "")
        asg[tid] = cid
    return cities, asg


def _emblem_uri():
    if EMBLEM.exists():
        return "data:image/png;base64," + base64.b64encode(EMBLEM.read_bytes()).decode()
    return ""  # Template blendet dann den CSS-„26"-Fallback ein


def main():
    pareto = json.loads((ROOT / "output" / "wc" / "pareto.json").read_text())
    host = load_cities()
    teams = load_teams()
    tv = team_venues(load_matches())
    cities_raw = json.loads((DATA / "host_cities.json").read_text())["cities"]

    fc_cities, fifa_asg = _fifa_cities_assignment(host)
    fifa_tr = all_travel(fifa_asg, tv, fc_cities)
    fifa_total = round(sum(v.km for v in fifa_tr.values()))

    base_tr = all_travel(warm_start(tv), tv, host)
    base_total = round(sum(v.km for v in base_tr.values()))

    # KANONISCHE Lösung (cap=3) IMMER als erste Headline voranstellen (== compare),
    # unabhängig davon, ob die cap=4-Explorations-Front einen Balanced-Anker enthält.
    canon = canonical_solution(teams, host, tv)
    others = [p for p in pareto["points"] if p["label"] != "anchor_balanced"]
    canon_pt = {"label": "anchor_balanced", "weights": {}, "seed": 0,
                "scores": canon.scores.as_dict(), "assignment": canon.assignment}
    pareto["points"] = [canon_pt] + others

    for p in pareto["points"]:
        tr = all_travel(p["assignment"], tv, host)
        p["per_team_km"] = {t: round(v.km) for t, v in tr.items()}
        p["total_km"] = round(sum(v.km for v in tr.values()))

    geo = json.loads((DATA / "geo" / "na_paths.json").read_text())
    payload = json.dumps({
        "pareto": pareto, "cities": cities_raw, "geo": geo,
        "team_name": {t.id: t.name for t in teams.values()},
        "team_group": {t.id: t.group for t in teams.values()},
        "team_venues": {t: [v for _, v in tv[t]] for t in tv},
        "fifa": {"per_team_km": {t: round(v.km) for t, v in fifa_tr.items()}, "total_km": fifa_total},
        "baseline_total_km": base_total,
    }, ensure_ascii=False)
    html = _TEMPLATE.replace("/*__DATA__*/", payload).replace("__EMBLEM__", _emblem_uri())
    OUT.write_text(html, encoding="utf-8")
    print(f"geschrieben: {OUT}  ({len(pareto['points'])} Lösungen · FIFA {fifa_total:,} km · Baseline {base_total:,} km)")


_TEMPLATE = r"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>FIFA World Cup 26™ — Logistics Optimizer</title>
<link rel="icon" type="image/png" href="__EMBLEM__">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Oswald:wght@500;600;700&family=Noto+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root{
    /* Palette nach dem echten 26er-Broadcast-Look (Hex aus Screenshots abgeleitet,
       s. docs/DESIGN_FIFA2026_MOTION.md §7). KEIN Gold als Dekor — Gold trägt nur
       das Emblem selbst (eingebettetes PNG). */
    --black:#101014; --panel:#0c0c10; --white:#FFFFFF;
    --teal:#00B2A9; --mint:#8FE8D9; --lblue:#6FB7E8;
    --coral:#FF5A2C; --purple:#7B4FE0; --lime:#B5E655; --blue:#2C5FC9; --red:#E5352B;
    /* Farbblock-Band-Palette (Host-City-Farbwelt, Auftraggeber-Referenz) */
    --lav:#8E7BE8; --cyan:#33C9D6; --pink:#F2538A; --violet:#5B2BD6; --yellow:#F2E84B; --green:#36A83B;
    --paper:#F4F2EC; --line:#e3e0d6; --muted:#6b6b76; --ink:#15151a; --grid:#232330; --tick:#8b8b96;
    /* Broadcast-Gradient — NUR als dünne Kante/Trim (ONSIDE-/Modul-Rahmen im TV) */
    --bcgrad:linear-gradient(100deg,var(--coral),var(--lime),var(--teal),var(--blue),var(--purple));
    /* Motion-Skala (docs/DESIGN_FIFA2026_MOTION.md §5) */
    --t-fast:150ms; --t-snap:250ms; --t-med:350ms; --t-reveal:450ms; --t-wipe:700ms;
    --ease-out:cubic-bezier(.16,1,.3,1); --ease-swift:cubic-bezier(.4,0,.2,1);
  }
  *{box-sizing:border-box;}
  body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 "Noto Sans",system-ui,sans-serif;}
  .disp{font-family:Anton,sans-serif;font-weight:400;text-transform:uppercase;} /* FWC-26-Ersatz */
  .cond{font-family:Oswald,sans-serif;}
  .num{font-variant-numeric:tabular-nums;}
  .page{max-width:1180px;margin:0 auto;padding:16px 20px 36px;}
  :focus-visible{outline:2px solid var(--teal);outline-offset:2px;border-radius:4px;}

  /* ===== Intro: Center-Split-Vorhang (Adaption, s. Design-Dok §3) ===== */
  #curtain{position:fixed;inset:0;z-index:1000;display:none;}
  html.anim #curtain{display:block;}
  #curtain .ch{position:absolute;top:0;bottom:0;width:50.5%;background:var(--black);
    transition:transform 650ms var(--ease-swift) 120ms;will-change:transform;}
  #curtain .ch.l{left:0;} #curtain .ch.r{right:0;}
  #curtain .cemb{position:absolute;inset:0;display:flex;flex-direction:column;gap:12px;align-items:center;
    justify-content:center;color:#fff;transition:opacity 300ms ease,transform 300ms ease;}
  #curtain .cemb img{height:118px;} #curtain .cemb .cfb{display:none;}
  #curtain .cwm{font-family:Anton;font-size:21px;letter-spacing:.1em;text-transform:uppercase;}
  #curtain.open .ch.l{transform:translateX(-101%);} #curtain.open .ch.r{transform:translateX(101%);}
  #curtain.open .cemb{opacity:0;transform:scale(.92);}

  /* ===== Banner-Wipe beim Lösungswechsel (ONSIDE-Zitat: schwarzes Band, Gradient-Kanten) ===== */
  #wipe{position:fixed;inset:0;z-index:900;pointer-events:none;display:none;overflow:hidden;}
  /* Band = 120 % Viewport-Breite; deckt die Fläche um die Animations-Mitte (≈ Re-Render-
     Zeitpunkt, 350 ms) komplett ab, damit der Inhaltswechsel unter dem Wipe passiert */
  #wipe .wband{position:absolute;top:-5%;bottom:-5%;left:-10%;width:120%;background:var(--bcgrad);
    transform:translateX(-115%) skewX(-12deg);display:flex;align-items:center;justify-content:center;}
  /* Gradient-Trim auf Vorder-/Hinterkante des Bands (sichtbar beim Durchzug, ONSIDE-Rahmen) */
  #wipe .wband::before{content:"";position:absolute;inset:0 10px;background:var(--black);}
  #wipe .wband span{position:relative;z-index:1;font-family:Anton;font-size:44px;color:#fff;
    letter-spacing:.06em;white-space:nowrap;transform:skewX(12deg);}
  #wipe.run{display:block;}
  /* Symmetrisches Easing: volle Abdeckung exakt bei halber Laufzeit (= Re-Render) */
  #wipe.run .wband{animation:wipeacross var(--t-wipe) cubic-bezier(.45,0,.55,1) forwards;}
  @keyframes wipeacross{from{transform:translateX(-115%) skewX(-12deg);}to{transform:translateX(115%) skewX(-12deg);}}

  /* ===== Reveal-System (Lineup-Stagger) ===== */
  html.anim .rv{opacity:0;transform:translateY(16px);}
  html.anim .rv.in{opacity:1;transform:none;
    transition:opacity var(--t-reveal) var(--ease-out),transform var(--t-reveal) var(--ease-out);}

  /* ===== Cards: schwarze Module im FARBBLOCK-Rahmen (Auftraggeber-Referenz):
     gebogenes, mehrfarbiges Titel-Band oben + dünne Farbkanten an Seiten/unten.
     Kein Gold; Titel weiß/Versal, Zusatz-Label mint. ===== */
  .card{position:relative;margin-bottom:20px;transition:transform var(--t-fast) var(--ease-out);}
  .card:hover{transform:translateY(-2px);}
  .bc{position:relative;background:var(--black);border-radius:18px;overflow:hidden;color:#fff;
    border-left:5px solid var(--e1,var(--cyan));border-right:5px solid var(--e2,var(--pink));
    border-bottom:5px solid var(--e3,var(--violet));}
  /* Hero-Variante ohne Titel-Band: dünne blaue Umrandung rundum (Score-Bug-Modul) */
  .bc.nb{border:3px solid var(--blue);}
  .bc .body{padding:14px 16px;}

  /* Titel-Band: SVG mit gebogenen, je Kachel unterschiedlichen Farbblock-Schnitten
     (topBands() injiziert die Flächen aus data-c/data-b1/data-b2) */
  .bhead{overflow:hidden;background:var(--black);}
  .top{position:relative;height:44px;overflow:hidden;will-change:transform;}
  .topsvg{position:absolute;inset:0;width:100%;height:100%;display:block;}
  .top .title{position:absolute;inset:0;z-index:2;display:flex;align-items:center;justify-content:center;
    gap:8px;font-family:Anton;font-size:15px;letter-spacing:.07em;text-transform:uppercase;color:#fff;
    white-space:nowrap;text-shadow:0 1px 3px rgba(0,0,0,.55);}
  .top .title em{font-style:normal;font-family:Oswald;font-weight:700;font-size:12px;letter-spacing:.08em;color:var(--mint);}
  html.anim .rv .top{transform:translateY(-110%);}
  html.anim .rv.in .top{transform:none;transition:transform var(--t-reveal) var(--ease-out) .08s;}

  /* ===== Topbar (Kontext-Ebene) ===== */
  .topbar{position:relative;background:var(--black);border-radius:16px;padding:12px 18px 15px;margin-bottom:20px;
    display:flex;align-items:center;gap:14px;overflow:hidden;}
  .topbar::after{content:"";position:absolute;left:0;right:0;bottom:0;height:4px;background:var(--bcgrad);}
  /* Weißer Chip hinterm Emblem (Lineup-Lower-Third-Beleg) — sonst verschwinden die
     schwarzen „26"-Ziffern des PNGs auf schwarzem Grund */
  .embchip{background:#fff;border-radius:10px;padding:4px 6px;display:flex;align-items:center;
    justify-content:center;flex:0 0 auto;}
  .topemb{height:40px;display:block;}
  .b26fb{width:40px;height:44px;border:2px solid #fff;border-radius:10px;display:none;align-items:center;
    justify-content:center;font-family:Anton;font-size:19px;color:#fff;flex:0 0 auto;}
  .embchip .b26fb{border-color:var(--black);color:var(--black);height:40px;}
  .topbar .wm{color:#fff;font-family:Anton;letter-spacing:.05em;font-size:19px;text-transform:uppercase;}
  .topbar .wm small{display:block;font-family:Oswald;font-weight:500;font-size:10.5px;letter-spacing:.16em;color:#b9b9c4;}
  .topbar .pick{margin-left:auto;display:flex;align-items:center;gap:9px;}
  .topbar .pick label{color:#b9b9c4;font-family:Oswald;font-weight:600;text-transform:uppercase;font-size:11px;letter-spacing:.12em;}
  select{font-family:Oswald;font-weight:600;text-transform:uppercase;background:#fff;color:var(--black);
    border:none;border-radius:8px;padding:7px 10px;font-size:13px;cursor:pointer;}

  /* ===== Score-Bug (3 Ebenen wie im echten 26er-World-Feed) ===== */
  .ctx{font-family:Oswald;font-weight:700;font-size:11px;letter-spacing:.18em;text-transform:uppercase;
    color:#fff;text-align:center;padding:9px 12px 8px;border-bottom:1px solid #232330;}
  /* Pill allein zentriert; Uhr-Gruppe absolut rechts, damit der Pokal exakt in der
     Kachelmitte sitzt (Uhr/Chip verschieben die Pill nicht) */
  .bugrow{position:relative;display:flex;align-items:center;justify-content:center;padding:16px;}
  /* Grid 1fr/auto/1fr: Emblem unabhängig von den Textbreiten (OPT vs FIFA) exakt mittig */
  .bug{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;background:var(--panel);
    border:1px solid #232330;border-radius:999px;padding:10px 22px;}
  .bside{display:flex;align-items:center;gap:12px;}
  .bside.l{justify-self:end;} .bside.r{justify-self:start;}
  .kdot{width:9px;height:9px;border-radius:50%;flex:0 0 auto;}
  .fchip{border-radius:6px;padding:3px 8px;font-family:Oswald;font-weight:700;font-size:10px;color:#fff;flex:0 0 auto;}
  .code{font-family:Anton;font-size:32px;line-height:1;letter-spacing:.02em;}
  /* Mint-Box mit schwarzem Text — exakt wie die Score-/„IN CONTEST"-Boxen im TV */
  .score{min-width:88px;text-align:center;font-family:Anton;font-size:34px;line-height:1.15;color:var(--black);
    background:var(--mint);border-radius:10px;padding:5px 12px;}
  .emb{margin:0 12px;display:flex;align-items:center;}
  .emb img{height:62px;} .emb .efb{display:none;width:46px;height:56px;border:2px solid #fff;border-radius:12px;
    align-items:center;justify-content:center;font-family:Anton;font-size:22px;}
  .clockwrap{position:absolute;right:16px;top:0;bottom:0;display:flex;align-items:center;gap:0;}
  /* Unter ~1080 px passt die Uhr-Gruppe nicht mehr neben die zentrierte Pill:
     eigene Zeile, zentriert */
  @media (max-width:1080px){
    .bugrow{flex-wrap:wrap;}
    .clockwrap{position:static;flex-basis:100%;justify-content:center;margin-top:12px;}
  }
  .clock{background:#fff;color:var(--black);border-radius:12px;padding:8px 16px;text-align:center;min-width:104px;}
  .clock .num{font-family:Anton;font-size:30px;line-height:1;display:block;}
  .clock small{font-family:Oswald;font-weight:600;font-size:9px;letter-spacing:.1em;color:#6b6b76;text-transform:uppercase;}
  .atchip{background:var(--red);color:#fff;border-radius:10px;padding:6px 10px;margin-left:8px;text-align:center;}
  .atchip .num,.atchip span{font-family:Anton;font-size:17px;line-height:1.1;display:block;}
  .atchip small{font-family:Oswald;font-weight:600;font-size:8px;letter-spacing:.08em;text-transform:uppercase;color:#ffd9d5;}
  html.anim .rv .atchip{opacity:0;transform:translateX(-14px);}
  html.anim .rv.in .atchip{opacity:1;transform:none;transition:opacity var(--t-snap) var(--ease-out) .55s,transform var(--t-snap) var(--ease-out) .55s;}

  /* Breakdown (Banner-Drop unterm Bug) */
  .breakdown{display:flex;gap:18px;align-items:center;padding:14px 18px 14px;margin-top:10px;border-top:1px solid #232330;flex-wrap:wrap;}
  /* Titel in Mint wie „POSSESSION" im TV-Stat-Panel */
  .breakdown h4{margin:0 0 6px;font-family:Anton;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--mint);}
  .breakdown ul{list-style:none;margin:0;padding:0;font-size:13px;min-width:230px;}
  .breakdown li{display:flex;align-items:center;gap:8px;padding:2px 0;}
  .dot{width:11px;height:11px;border-radius:3px;flex:0 0 auto;}
  .breakdown .val{margin-left:auto;font-family:Oswald;font-weight:700;padding-left:14px;}
  .baseinfo{margin-left:auto;text-align:right;font-size:12px;color:#b9b9c4;}

  /* ===== Possession-Leiste ===== */
  .poss{display:flex;align-items:center;gap:8px;}
  .poss .pflag{width:40px;height:26px;border-radius:6px;flex:0 0 auto;display:flex;align-items:center;justify-content:center;
    font-family:Oswald;font-weight:700;font-size:9px;color:#fff;}
  .poss .seg{height:42px;display:flex;align-items:center;justify-content:center;font-family:Anton;
    color:var(--black);font-size:18px;border-radius:9px;}
  .poss .l,.poss .r{background:#fff;}
  /* gestapelt wie „9% IN CONTEST" im TV: Wert oben, Label darunter */
  .poss .c{background:var(--mint);flex:0 0 auto;flex-direction:column;justify-content:center;
    padding:2px 14px;text-align:center;line-height:1.05;color:var(--black);}
  .poss .c .cap{display:block;font-family:Oswald;font-weight:600;font-size:9px;letter-spacing:.04em;}

  /* ===== Grid / Tabellen / Karte / KPIs ===== */
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:20px;}
  .grid .card{margin-bottom:0;}
  .full{grid-column:1/3;}
  /* füllt die rechte Grid-Zelle exakt — Unterkante bündig mit KPIs+Karte+Legende links */
  .tblbox{position:absolute;inset:0;overflow:auto;background:#fff;border-radius:10px;color:var(--ink);}
  table{width:100%;border-collapse:collapse;font-size:13px;}
  th,td{text-align:left;padding:5px 9px;border-bottom:1px solid var(--line);}
  th{color:var(--muted);text-transform:uppercase;font-size:10px;letter-spacing:.06em;font-family:Oswald;
    position:sticky;top:0;background:#fff;z-index:1;}
  tbody tr{cursor:pointer;transition:background var(--t-fast) linear;}
  tbody tr:hover{background:#f7f3e8;}
  tbody tr.selrow{background:#e9f8f3;box-shadow:inset 3px 0 0 var(--teal);}
  td .grp{display:inline-block;min-width:20px;text-align:center;background:var(--black);color:#fff;border-radius:4px;
    font-family:Oswald;font-weight:700;font-size:11px;padding:1px 5px;}
  #map{width:100%;height:360px;background:var(--panel);border-radius:12px;border:1px solid #232330;}
  circle.city{cursor:pointer;transform-box:fill-box;transform-origin:center;
    transition:transform var(--t-fast) var(--ease-out);}
  circle.city:hover{transform:scale(1.35);}
  html.anim circle.pop{transform:scale(0);}
  html.anim circle.pop.in{transform:scale(1);transition:transform var(--t-med) var(--ease-out);}
  html.anim circle.pop.in:hover{transform:scale(1.35);}
  text.clab{fill:#7c7c8a;font-size:9px;font-family:Oswald;pointer-events:none;}
  .hl-line{stroke:var(--teal);stroke-width:1.6;stroke-dasharray:5 4;fill:none;}
  .hl-ring{fill:none;stroke:#fff;stroke-width:2;}
  .hl-camp{fill:none;stroke:var(--teal);stroke-width:2.4;}
  @media (prefers-reduced-motion: no-preference){
    .hl-camp{animation:campPulse 1.6s ease-in-out infinite;}
    @keyframes campPulse{0%,100%{opacity:1;}50%{opacity:.35;}}
  }
  .legend{font-size:11.5px;color:#b9b9c4;margin-top:8px;}
  /* Making-of-Text */
  .making{max-width:920px;margin:0 auto;}
  .making p{margin:0 0 12px;font-size:13.5px;line-height:1.65;color:#c9c9d2;}
  .making p:last-child{margin-bottom:2px;}
  .making b{color:#fff;}
  .making code{font-family:ui-monospace,Menlo,monospace;font-size:12px;background:#1c1c26;
    border-radius:4px;padding:1px 5px;color:var(--mint);}
  .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:10px;}
  .kpi{background:var(--panel);border:1px solid #232330;border-radius:10px;padding:9px 11px;border-left:4px solid var(--teal);}
  .kpi .v{font-family:Anton;font-size:21px;color:#fff;}
  .kpi .l{font-size:10px;color:#b9b9c4;text-transform:uppercase;letter-spacing:.06em;font-family:Oswald;}
  .sub{display:flex;gap:8px;align-items:center;margin-bottom:8px;font-size:12px;color:#b9b9c4;text-transform:uppercase;
    letter-spacing:.05em;font-family:Oswald;}
  .sub select{background:#16161e;color:#fff;border:1px solid #2c2c38;}
  footer{max-width:1180px;margin:0 auto;padding:14px 20px 30px;color:#7a7a85;font-size:11px;line-height:1.5;}
  @media (max-width:860px){.grid{grid-template-columns:1fr;}.full{grid-column:auto;}.bugrow{gap:12px;}.clockwrap{margin-left:0;}}
</style>
<script>
  /* Vor dem ersten Paint: Motion nur ohne reduced-motion-Wunsch (Design-Dok §5) */
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches){document.documentElement.classList.add('anim');}
</script>
</head>
<body>
<div id="curtain" aria-hidden="true">
  <div class="ch l"></div><div class="ch r"></div>
  <div class="cemb">
    <span class="embchip" style="border-radius:16px;padding:10px 13px;">
      <img src="__EMBLEM__" alt="" onerror="this.style.display='none';this.nextElementSibling.style.display='flex'">
      <span class="cfb b26fb" style="width:74px;height:86px;font-size:36px">26</span>
    </span>
    <div class="cwm">FIFA World Cup 26™</div>
  </div>
</div>
<div id="wipe" aria-hidden="true"><div class="wband"><span>FIFA WORLD CUP 26™</span></div></div>

<div class="page">
  <header class="topbar rv">
    <span class="embchip">
      <img class="topemb" src="__EMBLEM__" alt="Offizielles Emblem der FIFA World Cup 26"
           onerror="this.style.display='none';this.nextElementSibling.style.display='flex'">
      <span class="b26fb">26</span>
    </span>
    <div class="wm">FIFA World Cup 26™ — Logistics Optimizer<small>Base-Camp Optimization · Gruppenphase · Optimiert vs FIFA</small></div>
    <div class="pick"><label for="solsel">Lösung</label><select id="solsel"></select></div>
  </header>

  <!-- SCORE-BUG: Kontext-Strip → Pill mit Emblem-Mittelstück → Uhr-Pill (nb = ohne Titel-Band) -->
  <section class="card rv">
    <div class="bc nb">
      <div class="ctx">FIFA World Cup 2026™ · Gruppenphase — Reise-km ×1000 · Optimiert vs FIFA</div>
      <div class="bugrow">
        <div class="bug">
          <span class="bside l">
            <span class="kdot" style="background:var(--teal)"></span>
            <span class="fchip" style="background:var(--teal);color:#06120f">OPT</span>
            <span class="code">OPT</span>
            <span class="score num" id="optkm">–</span>
          </span>
          <span class="emb">
            <img src="__EMBLEM__" alt="26" onerror="this.style.display='none';this.nextElementSibling.style.display='flex'">
            <span class="efb">26</span>
          </span>
          <span class="bside r">
            <span class="score num" id="fifakm">–</span>
            <span class="code">FIFA</span>
            <span class="fchip" style="background:var(--coral)">FIFA</span>
            <span class="kdot" style="background:var(--coral)"></span>
          </span>
        </div>
        <div class="clockwrap">
          <div class="clock"><span class="num" id="delta">–</span><small>vs FIFA</small></div>
          <div class="atchip"><span class="num" id="dbase">–</span><small>Δ Baseline</small></div>
        </div>
      </div>
      <div class="breakdown">
        <div style="width:96px;height:96px;flex:0 0 auto;"><canvas id="donut" width="96" height="96"></canvas></div>
        <div>
          <h4>Reise-km · <span id="sollabel">–</span></h4>
          <ul id="dimlist"></ul>
        </div>
        <div class="baseinfo">
          <div>Baseline (1. Spielort): <b class="num" id="baseline" style="color:#fff"></b> ×1000 km</div>
          <div style="margin-top:4px">Δ Optimiert vs Baseline: <b class="num" id="dbase2" style="color:var(--mint)"></b></div>
        </div>
      </div>
    </div>
  </section>

  <!-- REISE-ANTEIL (Possession-Stil) -->
  <section class="card rv">
    <div class="bc" style="--e1:var(--lav);--e2:var(--lime);--e3:var(--coral)">
      <div class="bhead"><div class="top" data-c="#8E7BE8,#2C5FC9,#A9E05A" data-b1="36,24,-7" data-b2="76,66,7">
        <span class="title">Reise-Anteil · Optimiert vs FIFA</span></div></div>
      <div class="body"><div class="poss" id="poss"></div></div>
    </div>
  </section>

  <div class="grid">
    <section class="card rv">
      <div class="bc" style="--e1:var(--cyan);--e2:var(--pink);--e3:var(--yellow)">
        <div class="bhead"><div class="top" data-c="#33C9D6,#5B2BD6,#F2538A" data-b1="22,12,9" data-b2="58,50,-9">
          <span class="title">Einsparung je Team</span></div></div>
        <div class="body"><canvas id="momentum" height="240"></canvas>
          <div class="legend">Über 0 (teal): Optimierung spart km · unter 0 (coral): FIFA-Camp bereits günstiger.</div>
        </div>
      </div>
    </section>
    <section class="card rv">
      <div class="bc" style="--e1:var(--coral);--e2:var(--lav);--e3:var(--blue)">
        <div class="bhead"><div class="top" data-c="#FF5A2C,#E5342A,#8E7BE8" data-b1="46,32,11" data-b2="72,84,-11">
          <span class="title">Pareto-Front</span></div></div>
        <div class="body">
          <div class="sub">X <select id="xdim"></select> Y <select id="ydim"></select></div>
          <canvas id="scatter" height="220"></canvas>
          <div class="legend">Punkt klicken = Lösung wählen · klein = besser · Mint = aktiv.</div>
        </div>
      </div>
    </section>
    <section class="card full rv">
      <div class="bc" style="--e1:var(--yellow);--e2:var(--cyan);--e3:var(--violet)">
        <div class="bhead"><div class="top" data-c="#F2E84B,#36A83B,#33C9D6" data-b1="42,30,14" data-b2="70,82,-11">
          <span class="title">Basislager-Aufstellung <em id="sollabel2"></em></span></div></div>
        <div class="body" style="display:grid;grid-template-columns:1.15fr 1fr;gap:16px;">
          <div>
            <div class="kpis" id="kpis"></div>
            <svg id="map" viewBox="0 0 620 360" preserveAspectRatio="xMidYMid meet"></svg>
            <div class="legend">Knotengröße = Teams je Basislager · Mint = belegt · Team-Zeile klicken: Camp + 3 Spielorte (Teal).</div>
          </div>
          <div style="position:relative;min-height:300px;">
            <div class="tblbox">
              <table id="assign"><thead><tr><th>Gr.</th><th>Team</th><th>Basislager</th><th>km</th></tr></thead><tbody></tbody></table>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>

  <!-- MAKING-OF: kurze Erklärung, wie das Projekt aufgebaut ist (Band = Gastgeber-Triade CAN/MEX/USA) -->
  <section class="card rv" style="margin-top:20px;">
    <div class="bc" style="--e1:var(--red);--e2:var(--green);--e3:var(--blue)">
      <div class="bhead"><div class="top" data-c="#E5352B,#36A83B,#2C5FC9" data-b1="30,20,8" data-b2="68,60,-8">
        <span class="title">Wie dieses Dashboard entsteht</span></div></div>
      <div class="body making">
        <p><b>Das Problem.</b> 48 Teams, 16 Gastgeberstädte, 72 fest terminierte Gruppenspiele. Gesucht ist je Team
        ein Basislager, sodass die Gesamt-Reisedistanz aller Mannschaften minimal wird — unter einer harten
        Kapazitätsgrenze (maximal drei Teams pro Camp-Stadt). Das ist im Kern ein Transportproblem, und genau so
        löse ich es: mit einem <b>exakten Min-Cost-Solver</b>, deterministisch und beweisbar optimal, kein
        heuristisches Raten. Verglichen wird gegen die real angekündigten FIFA-Camps und gegen eine naive
        Baseline (jedes Team wohnt an seinem ersten Spielort).</p>
        <p><b>Die Zahlen.</b> Das eigentliche Thema des Projekts ist Vertrauen in die eigenen Ergebnisse: Es gibt
        genau <b>eine kanonische Berechnung</b>, aus der sich diese Seite, das CLI-Vergleichstool und die
        Testsuite identisch speisen. Kein Wert in diesem HTML ist von Hand eingetragen — ein Python-Build-Skript
        rechnet alles aus den Rohdaten, bettet das Ergebnis als JSON in diese eigenständige Datei ein und
        clientseitiges Vanilla-JS + Chart.js rendern daraus, was du siehst. Alle 72 Spielorte sind gegen zwei
        unabhängige Quellen (ESPN und FBref) verifiziert, die Kapazitätsannahme ist per Sensitivitätskurve
        durchgerechnet statt behauptet, und was sich nicht sauber belegen ließ, ist bewusst nicht drin.</p>
        <p><b>Der Look.</b> Farben, Typografie und Motion folgen dem echten Broadcast-Paket der FIFA World Cup 26:
        Score-Bug-Grammatik mit Mint-Wertboxen, schwarze Module mit Farbblock-Bändern, Gold ausschließlich für die
        Trophäe — recherchiert aus Original-Übertragungen und dokumentiert im Design-Dossier des Repos. Die
        Animationen laufen ausschließlich über transform/opacity (60 fps) und respektieren
        <code>prefers-reduced-motion</code>.</p>
      </div>
    </div>
  </section>
</div>
<footer>
  Inoffizielles Fan-/Portfolio-Projekt, nicht mit der FIFA affiliiert oder von ihr unterstützt. Das offizielle
  FIFA-World-Cup-26™-Emblem und alle weiteren Marken werden nur zu Illustrationszwecken gezeigt und gehören ihren
  jeweiligen Inhabern (FIFA). Design/Motion orientiert am 2026er-Broadcast-Paket (docs/DESIGN_FIFA2026_MOTION.md).
  Spielorte: offizieller FIFA-Spielplan · Basislager: vom Optimierer berechnet · FIFA-Camps: offiziell angekündigte Quartiere.
  Headline „Balanced (kanonisch)" = best-of-8 @ 40k, harte Kapazität cap=3 (max 3 Teams/Stadt, Annahme), identisch zu tools/compare_vs_fifa.
  Bei cap=3 ist das Problem single-objective (markt/ops konstant); die übrigen Pareto-Punkte stammen aus dem cap=4-Explorationsmodus (Mehrziel).
  Der Optimierer darf Basislager = Spielort (0 km) setzen, reale FIFA-Camps sind getrennt — ein Teil der Einsparung kommt daher. CO2 = KPI (km×10 kg), keine Achse.
</footer>

<script>
const D = /*__DATA__*/;
const DIMS = D.pareto.dimensions;
const LBL = {reise:"Reise", markt:"Markt", ops:"Ops-Last"};
const pts = D.pareto.points;
const cityById={}; D.cities.forEach(c=>cityById[c.id]=c);
const FIFA_TOTAL=D.fifa.total_km, BASE_TOTAL=D.baseline_total_km;
const ANIM=document.documentElement.classList.contains('anim');
let sel=0, selTeam=null, donut, scatter, momentum;

/* Chart-Grunddesign (26er-Duo: Teal=Optimiert, Coral=FIFA; Mint=Auswahl/aktiv,
   Hellblau=Sekundärsegment wie im TV-Possession-Donut — KEIN Gold) */
const C_OPT='#00B2A9', C_FIFA='#FF5A2C', C_MINT='#8FE8D9', C_LBLUE='#6FB7E8', C_MIX='#7B4FE0';
Chart.defaults.font.family='"Noto Sans",sans-serif';
Chart.defaults.color='#8b8b96';
const chartAnim=(d,perIdx)=>ANIM?{duration:d,easing:'easeOutQuart',
  delay:perIdx?(ctx)=>(ctx.type==='data'?ctx.dataIndex*perIdx:0):0}:false;

/* Count-up (Pattern 10) — Endwert wird IMMER exakt als finaler String gesetzt */
function countUp(el,val,fmt,finalText,dur){
  dur=dur||800;
  if(!ANIM){el.textContent=finalText;el._v=val;return;}
  const from=(typeof el._v==='number')?el._v:0; el._v=val;
  if(el._raf)cancelAnimationFrame(el._raf);
  if(el._tmo)clearTimeout(el._tmo);
  const t0=performance.now();
  const step=t=>{const p=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-p,3);
    if(p<1){el.textContent=fmt(from+(val-from)*e);el._raf=requestAnimationFrame(step);}
    else{el.textContent=finalText;el._raf=null;}};
  el._raf=requestAnimationFrame(step);
  /* Fallback: setzt den Endwert auch, wenn rAF gedrosselt ist (Tab im Hintergrund) */
  el._tmo=setTimeout(()=>{if(el._raf){cancelAnimationFrame(el._raf);el._raf=null;}
    el.textContent=finalText;el._tmo=null;},dur+150);
}

/* Saubere Lösungsnamen (lückenlos) */
const NICE={anchor_balanced:'Balanced (kanonisch)',anchor_team_health:'Team-Health',anchor_markt_first:'Markt-First',anchor_ops_light:'Ops-Light'};
let mixN=0; const LABELS=pts.map(p=>NICE[p.label]||('Mix '+(++mixN)));
const solsel=document.getElementById('solsel');
solsel.innerHTML=pts.map((p,i)=>`<option value="${i}">${LABELS[i]}</option>`).join('');
solsel.onchange=()=>selectSolution(+solsel.value);

const xs=document.getElementById('xdim'), ys=document.getElementById('ydim');
DIMS.forEach(d=>{xs.add(new Option(LBL[d],d));ys.add(new Option(LBL[d],d));});
xs.value='reise';ys.value='ops';xs.onchange=ys.onchange=drawScatter;

/* Lösungswechsel mit Banner-Wipe (Pattern 6, ONSIDE-Stil); reduced-motion: direkter Austausch */
const wipe=document.getElementById('wipe');
let wiping=false;
function selectSolution(i){
  if(i===sel)return;
  if(!ANIM||wiping){sel=i;render();return;}
  wiping=true;
  wipe.classList.add('run');
  setTimeout(()=>{sel=i;render();},320);
  wipe.querySelector('.wband').addEventListener('animationend',()=>{wipe.classList.remove('run');wiping=false;},{once:true});
}

function project(lon,lat){const a=-128,b=-66,c=17,d=51;return[30+(lon-a)/(b-a)*560,340-(lat-c)/(d-c)*320];}
/* Karten-SVG (statisch): Mexiko/Kanada ausgefadet, USA scharf — neutrale 26er-Flächen */
const MAP_SVG=(function(){
  let g='<defs><linearGradient id="fadeG" x1="0" y1="0" x2="0" y2="1">'+
    '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'+
    '<stop offset="0.20" stop-color="#fff" stop-opacity="1"/>'+
    '<stop offset="0.82" stop-color="#fff" stop-opacity="1"/>'+
    '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'+
    '<mask id="fadeM"><rect width="620" height="360" fill="url(#fadeG)"/></mask></defs>';
  g+='<g mask="url(#fadeM)">';
  (D.geo.mx||[]).forEach(d=>g+=`<path d="${d}" fill="#15151d"/>`);
  (D.geo.ca||[]).forEach(d=>g+=`<path d="${d}" fill="#15151d"/>`);
  g+='</g>';
  (D.geo.us||[]).forEach(d=>g+=`<path d="${d}" fill="#1c1c26" stroke="#4a4a5c" stroke-width="1.2"/>`);
  return g;
})();

function render(){
  const p=pts[sel], s=p.scores;
  solsel.value=sel;
  document.getElementById('sollabel').textContent=LABELS[sel];
  document.getElementById('sollabel2').textContent=LABELS[sel];
  const optK=Math.round(p.total_km/1000), fifaK=Math.round(FIFA_TOTAL/1000);
  countUp(document.getElementById('optkm'),optK,v=>Math.round(v),String(optK));
  countUp(document.getElementById('fifakm'),fifaK,v=>Math.round(v),String(fifaK));
  const d=(p.total_km-FIFA_TOTAL)/FIFA_TOTAL*100;
  const dTxt=(d>=0?'+':'')+d.toFixed(0)+'%';
  countUp(document.getElementById('delta'),d,v=>(v>=0?'+':'')+v.toFixed(0)+'%',dTxt);
  document.getElementById('baseline').textContent=Math.round(BASE_TOTAL/1000);
  const db=(p.total_km-BASE_TOTAL)/BASE_TOTAL*100;
  const dbTxt=(db>=0?'+':'')+db.toFixed(1)+'%';
  countUp(document.getElementById('dbase'),db,v=>(v>=0?'+':'')+v.toFixed(1)+'%',dbTxt);
  document.getElementById('dbase2').textContent=dbTxt;
  /* breakdown: Optimiert + Ersparnis = FIFA */
  const saving=Math.max(0,FIFA_TOTAL-p.total_km);
  document.getElementById('dimlist').innerHTML=
    `<li><span class="dot" style="background:${C_OPT}"></span>Optimiert<span class="val">${Math.round(p.total_km/1000)}k</span></li>`+
    `<li><span class="dot" style="background:${C_LBLUE}"></span>Ersparnis vs FIFA<span class="val">${Math.round(saving/1000)}k</span></li>`+
    `<li><span class="dot" style="background:#fff"></span>= FIFA gesamt<span class="val">${Math.round(FIFA_TOTAL/1000)}k</span></li>`;
  drawDonut(p.total_km,saving);
  /* possession (Anteil opt vs fifa) */
  const sum=p.total_km+FIFA_TOTAL; const po=Math.round(p.total_km/sum*100), pf=100-po;
  document.getElementById('poss').innerHTML=
    `<span class="pflag" style="background:${C_OPT};color:#06120f">OPT</span>`+
    `<div class="seg l num" style="flex:${po}" id="possL">${po}%</div>`+
    `<div class="seg c">Δ${Math.abs(po-pf)}%<span class="cap">Differenz</span></div>`+
    `<div class="seg r num" style="flex:${pf}" id="possR">${pf}%</div>`+
    `<span class="pflag" style="background:${C_FIFA}">FIFA</span>`;
  countUp(document.getElementById('possL'),po,v=>Math.round(v)+'%',po+'%');
  countUp(document.getElementById('possR'),pf,v=>Math.round(v)+'%',pf+'%');
  /* KPIs (Count-up, exakter Endstring) */
  const kp=[["Reise-km",p.total_km,v=>Math.round(v).toLocaleString(),p.total_km.toLocaleString()],
            ["CO₂ (t)",s.total_co2_t,v=>v.toFixed(1),s.total_co2_t.toLocaleString()],
            ["Kosten Mio$",s.total_cost_musd,v=>v.toFixed(2),String(s.total_cost_musd)],
            ["Ops",Math.round(s.ops),v=>Math.round(v).toLocaleString(),Math.round(s.ops).toLocaleString()]];
  document.getElementById('kpis').innerHTML=kp.map((k,i)=>
    `<div class="kpi"><div class="v num" id="kpi${i}">–</div><div class="l">${k[0]}</div></div>`).join('');
  kp.forEach((k,i)=>countUp(document.getElementById('kpi'+i),k[1],k[2],k[3]));
  drawMap(p);
  /* Aufstellungs-Tabelle: Zeile klicken = Team-Highlight auf der Karte */
  const rows=Object.entries(p.assignment).sort((a,b)=>D.team_group[a[0]].localeCompare(D.team_group[b[0]])||a[0].localeCompare(b[0]));
  document.querySelector('#assign tbody').innerHTML=rows.map(([t,c])=>
    `<tr data-t="${t}" tabindex="0" class="${t===selTeam?'selrow':''}"><td><span class="grp">${D.team_group[t]}</span></td>`+
    `<td>${D.team_name[t]}</td><td>${cityById[c].city}</td><td class="num">${(p.per_team_km[t]||0).toLocaleString()}</td></tr>`).join('');
  document.querySelectorAll('#assign tbody tr').forEach(tr=>{
    const pick=()=>{selTeam=(selTeam===tr.dataset.t)?null:tr.dataset.t;
      document.querySelectorAll('#assign tbody tr').forEach(r=>r.classList.toggle('selrow',r.dataset.t===selTeam));
      applyHighlight();};
    tr.onclick=pick;
    tr.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pick();}};
  });
  applyHighlight();
  drawMomentum(p); drawScatter();
}

function drawMap(p){
  const counts={},byCity={};
  Object.entries(p.assignment).forEach(([t,c])=>{counts[c]=(counts[c]||0)+1;(byCity[c]=byCity[c]||[]).push(t);});
  const svg=document.getElementById('map');svg.innerHTML=MAP_SVG;const ns='http://www.w3.org/2000/svg';
  let k=0;
  D.cities.forEach(c=>{const[x,y]=project(c.lon,c.lat);const n=counts[c.id]||0;
    if(n){const h=document.createElementNS(ns,'circle');h.setAttribute('cx',x);h.setAttribute('cy',y);
      h.setAttribute('r',8+Math.sqrt(n)*6);h.setAttribute('fill','rgba(143,232,217,.16)');svg.appendChild(h);}
    const o=document.createElementNS(ns,'circle');o.setAttribute('cx',x);o.setAttribute('cy',y);o.setAttribute('r',n?4+Math.sqrt(n)*4:3);
    o.setAttribute('fill',n?C_MINT:'#3a3a4c');o.setAttribute('stroke',n?'#fff':'#2c2c3a');o.setAttribute('stroke-width',n?1.5:1);
    o.setAttribute('class','city pop');o.dataset.cid=c.id;
    const here=(byCity[c.id]||[]).map(t=>D.team_name[t]+" ("+D.team_group[t]+")").join(", ");
    o.innerHTML=`<title>${c.city} — ${n}${n?": "+here:""}</title>`;svg.appendChild(o);
    /* Pop-in nacheinander (Pattern 8) */
    if(ANIM){o.style.transitionDelay=(k*45)+'ms';requestAnimationFrame(()=>requestAnimationFrame(()=>{o.classList.add('in');
      o.addEventListener('transitionend',()=>{o.style.transitionDelay='';},{once:true});}));}
    else{o.classList.add('in');}
    k++;
    const l=document.createElementNS(ns,'text');l.setAttribute('x',x+(+o.getAttribute('r'))+3);l.setAttribute('y',y+3);
    l.setAttribute('class','clab');l.textContent=c.id;
    l.dataset.cid=c.id;l.dataset.x=x;l.dataset.y=y;l.dataset.r=o.getAttribute('r');
    svg.appendChild(l);});
  fixLabels(svg);
}

/* Label-Kollisions-Auflösung (nur Anzeige): Label weicht nach links bzw. nach oben aus,
   wenn es einen fremden Punkt überdeckt; danach entzerrt ein zweiter Pass Label-Paare
   (Audit-Befund: NYNJ×PHL, NYNJ→BOS, PHL→NYNJ, VAN→SEA) */
function fixLabels(svg){
  const labs=[...svg.querySelectorAll('text.clab')];
  const dots=[...svg.querySelectorAll('circle.city')].map(c=>({id:c.dataset.cid,x:+c.getAttribute('cx'),y:+c.getAttribute('cy'),r:+c.getAttribute('r')}));
  const pad=2;
  const hitsDot=l=>{const b=l.getBBox();
    return dots.some(d=>d.id!==l.dataset.cid && b.x-pad<d.x+d.r && d.x-d.r<b.x+b.width+pad
      && b.y-pad<d.y+d.r && d.y-d.r<b.y+b.height+pad);};
  labs.forEach(l=>{
    if(!hitsDot(l))return;
    const x=+l.dataset.x, y=+l.dataset.y, r=+l.dataset.r;
    l.setAttribute('text-anchor','end'); l.setAttribute('x',x-r-3);          // links vom Punkt
    if(!hitsDot(l))return;
    l.setAttribute('text-anchor','start'); l.setAttribute('x',x+r+3); l.setAttribute('y',y-r-2); // oberhalb rechts
    if(!hitsDot(l))return;
    l.setAttribute('text-anchor','end'); l.setAttribute('x',x-r-3);          // oberhalb links
  });
  for(let i=0;i<labs.length;i++)for(let j=i+1;j<labs.length;j++){
    const a=labs[i].getBBox(), b=labs[j].getBBox();
    if(a.x<b.x+b.width && b.x<a.x+a.width && a.y<b.y+b.height && b.y<a.y+a.height){
      const up=(+labs[i].getAttribute('y')<=+labs[j].getAttribute('y'))?labs[i]:labs[j];
      up.setAttribute('y',+up.getAttribute('y')-9);
    }
  }
}

/* Team-Highlight: Camp (Mint-Puls) + 3 Spielorte (weiße Ringe), Linien ziehen sich (Pattern 9) */
function applyHighlight(){
  const svg=document.getElementById('map'); const ns='http://www.w3.org/2000/svg';
  const old=svg.querySelector('#hl'); if(old)old.remove();
  if(!selTeam)return;
  const p=pts[sel]; const campId=p.assignment[selTeam]; if(!campId||!cityById[campId])return;
  const g=document.createElementNS(ns,'g'); g.id='hl';
  const [cx,cy]=project(cityById[campId].lon,cityById[campId].lat);
  (D.team_venues[selTeam]||[]).forEach((vid,i)=>{
    if(!cityById[vid])return;
    const[vx,vy]=project(cityById[vid].lon,cityById[vid].lat);
    const ln=document.createElementNS(ns,'line');
    ln.setAttribute('x1',cx);ln.setAttribute('y1',cy);ln.setAttribute('x2',vx);ln.setAttribute('y2',vy);
    ln.setAttribute('class','hl-line');
    const len=Math.hypot(vx-cx,vy-cy);
    if(ANIM){ln.style.strokeDasharray=len;ln.style.strokeDashoffset=len;
      ln.style.transition=`stroke-dashoffset 450ms cubic-bezier(.16,1,.3,1) ${i*90}ms`;
      requestAnimationFrame(()=>requestAnimationFrame(()=>{ln.style.strokeDashoffset='0';}));}
    g.appendChild(ln);
    const ring=document.createElementNS(ns,'circle');
    ring.setAttribute('cx',vx);ring.setAttribute('cy',vy);ring.setAttribute('r',8);ring.setAttribute('class','hl-ring');
    g.appendChild(ring);
  });
  const camp=document.createElementNS(ns,'circle');
  camp.setAttribute('cx',cx);camp.setAttribute('cy',cy);camp.setAttribute('r',11);camp.setAttribute('class','hl-camp');
  g.appendChild(camp);
  svg.appendChild(g);
}

function drawDonut(opt,saving){
  if(donut)donut.destroy();
  donut=new Chart(document.getElementById('donut'),{type:'doughnut',
    data:{labels:['Optimiert','Ersparnis'],datasets:[{data:[opt,saving],backgroundColor:[C_OPT,C_LBLUE],borderColor:'#101014',borderWidth:2}]},
    options:{responsive:false,cutout:'64%',animation:ANIM?{duration:700,easing:'easeOutQuart'}:false,
      plugins:{legend:{display:false},tooltip:{enabled:false}}}});
}
function drawMomentum(p){
  const arr=Object.keys(p.per_team_km).map(t=>({t,d:(D.fifa.per_team_km[t]||0)-p.per_team_km[t]}));
  arr.sort((a,b)=>b.d-a.d);
  if(momentum)momentum.destroy();
  momentum=new Chart(document.getElementById('momentum'),{type:'bar',
    data:{labels:arr.map(a=>a.t),datasets:[{data:arr.map(a=>a.d),backgroundColor:arr.map(a=>a.d>=0?C_OPT:C_FIFA),borderWidth:0,barPercentage:1,categoryPercentage:.9}]},
    options:{animation:chartAnim(650,10),
      plugins:{legend:{display:false},tooltip:{callbacks:{label:(c)=>c.label+": "+(c.raw>=0?'+':'')+Math.round(c.raw).toLocaleString()+" km"}}},
      scales:{x:{ticks:{color:'#7c7c8a',font:{size:9},maxRotation:90,minRotation:90},grid:{display:false}},
              y:{ticks:{color:'#8b8b96'},grid:{color:'#232330'},title:{display:true,text:'Δ km',color:'#8b8b96'}}}}});
}
function drawScatter(){
  const xd=xs.value,yd=ys.value;
  const data=pts.map((p,i)=>({x:p.scores[xd],y:p.scores[yd],i}));
  const col=pts.map((p,i)=>i===sel?C_MINT:(p.label.startsWith('anchor')?'#FFFFFF':C_MIX));
  const rad=pts.map((p,i)=>i===sel?11:6);
  if(scatter)scatter.destroy();
  scatter=new Chart(document.getElementById('scatter'),{type:'scatter',
    data:{datasets:[{data,pointBackgroundColor:col,pointBorderColor:pts.map((p,i)=>i===sel?'#fff':col[i]),
      pointBorderWidth:pts.map((p,i)=>i===sel?2:1),pointRadius:rad,pointHoverRadius:10}]},
    options:{animation:chartAnim(500,40),
      onClick:(e,els)=>{if(els.length)selectSolution(data[els[0].index].i);},
      onHover:(e,els)=>{e.native.target.style.cursor=els.length?'pointer':'default';},
      plugins:{legend:{display:false},tooltip:{callbacks:{label:(c)=>LABELS[c.raw.i]}}},
      scales:{x:{title:{display:true,text:LBL[xd],color:'#8b8b96'},ticks:{color:'#8b8b96'},grid:{color:'#232330'}},
              y:{title:{display:true,text:LBL[yd],color:'#8b8b96'},ticks:{color:'#8b8b96'},grid:{color:'#232330'}}}}});
}

/* ===== Intro-Choreografie: Vorhang öffnet sich aus der Mitte, Sektionen staffeln ===== */
function startReveals(){
  const els=[...document.querySelectorAll('.rv')];
  if(!ANIM){els.forEach(el=>el.classList.add('in'));render();return;}
  render();
  const io=new IntersectionObserver(entries=>{
    let j=0;
    entries.forEach(en=>{if(en.isIntersecting){
      en.target.style.transitionDelay=(j*60)+'ms';
      en.target.classList.add('in');
      en.target.addEventListener('transitionend',()=>{en.target.style.transitionDelay='';},{once:true});
      io.unobserve(en.target);j++;}});
  },{threshold:.12});
  els.forEach(el=>io.observe(el));
}
/* Titel-Bänder: je Kachel gebogene Farbblock-Schnitte (Positionen + Schlenker aus data-Attributen);
   Flächen liegen unter .title (z-index), reine Statik — kein Layout-/Animationskost */
function topBands(){
  document.querySelectorAll('.top[data-c]').forEach(top=>{
    const [c1,c2,c3]=top.dataset.c.split(',');
    const [t1,b1,w1]=top.dataset.b1.split(',').map(Number);
    const [t2,b2,w2]=top.dataset.b2.split(',').map(Number);
    const region=(t,b,bow)=>`M${t} 0 C ${t+bow} 15 ${b+bow} 29 ${b} 44 L100 44 L100 0 Z`;
    top.insertAdjacentHTML('afterbegin',
      `<svg class="topsvg" viewBox="0 0 100 44" preserveAspectRatio="none">`+
      `<rect width="100" height="44" fill="${c1}"/>`+
      `<path d="${region(t1,b1,w1)}" fill="${c2}"/>`+
      `<path d="${region(t2,b2,w2)}" fill="${c3}"/></svg>`);
  });
}
topBands();
const curtain=document.getElementById('curtain');
if(ANIM){
  window.addEventListener('load',()=>{
    setTimeout(()=>{
      curtain.classList.add('open');
      startReveals();
      curtain.querySelector('.ch.l').addEventListener('transitionend',()=>{curtain.style.display='none';},{once:true});
    },420);
  });
  /* Fallback: falls load hängt (z. B. CDN), Vorhang trotzdem öffnen */
  setTimeout(()=>{if(!curtain.classList.contains('open')){curtain.classList.add('open');startReveals();
    setTimeout(()=>{curtain.style.display='none';},900);}},2600);
}else{
  startReveals();
}
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
