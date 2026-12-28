# FIFA World Cup 2026 Logistics Optimizer

![Karte aller Reisen der 48 Teams zwischen Quartier und Stadion](site/film/wm-breit-ende.jpg)

Wo hätten die 48 Teams der WM 2026 wohnen sollen? Mit denselben Quartieren, nur anders
verteilt, wären sie im ganzen echten Turnier **10,2 % weniger gereist** (450.149 → 404.253 km),
geplant nur mit Wissen von vor dem Eröffnungsspiel. Details unter
[Nachprüfung am echten Turnier](#nachprüfung-am-echten-turnier-2026-12-26).

**Live:** https://tpakey.github.io/wc26-logistics-optimizer/

## Website

`site/` ist die fertige Seite, reines HTML, CSS und JavaScript ohne Build. Alle Zahlen kommen
aus `site/data.json`.

```bash
python -m tools.export_site_data            # Zahlen neu rechnen
python -m http.server 8903 --directory site # ansehen: http://localhost:8903
```

Der Eröffnungsfilm entsteht in Blender aus denselben Daten: `python film/daten.py`, dann
`Blender -b --python film/karte.py -- art=wm hoch=0 film=0-250 B=1600 SA=32 mb=1 ziel=<Ordner>`.

## Der ursprüngliche Optimierer (nur Gruppenphase)

Er wählt für die Gruppenphase (72 Spiele, 16 Gastgeberstädte), welches Team in welcher
Camp-Stadt wohnt, sodass die Gesamt-Reisedistanz minimal wird, unter einer harten
Kapazitätsgrenze je Stadt. Kanonisches Ergebnis: **187.270 km gegenüber den realen FIFA-Camps (239.858 km),
also −22 %**, deterministisch und beweisbar optimal (exakter Transport-Solver).
(−22 % ist die gerundete Darstellung von exakt **−21,9 %** — dieselbe Zahl, zwei
Rundungen; die Cap-Sensitivitätstabelle im Abschnitt *Status* führt den exakten
Wert −21,9 %, der Fließtext durchgängig die gerundete −22 %.)

Das eigentliche Thema dieses Projekts ist nicht die Optimierung selbst (im Kern
ein Transportproblem), sondern die Frage, ob man den eigenen Zahlen trauen darf.
Der Optimierer wurde einem schonungslosen Audit unterzogen und auf dessen Befunde
hin überarbeitet. Was dabei passiert ist, in Kurzform:

- **Von den vier ursprünglichen Optimierungszielen hielt nicht alles der Prüfung
  stand.** Eine Achse fiel ganz weg (CO2 — exakt proportional zur Distanz, eine
  eigene CO2-Optimierung wäre identisch zur km-Minimierung; jetzt als KPI geführt).
  Eine wurde ehrlich zurechtgerückt (die „Fan/Broadcast"-Achse maß nachweislich
  keine Reichweite → umbenannt in `markt`, neu fundiert auf echte Metro-/Nielsen-
  Daten und ausdrücklich als reiner Standort-Proxy benannt). Im Modell bleiben
  **drei Ziele** (reise / markt / ops). Erst unter der gewählten Kapazität **cap=3**
  kollabieren markt und ops zu Konstanten, sodass die **Headline ein sauberes
  Ein-Ziel-Transportproblem** ist; die cap=4-Pareto-Front nutzt alle drei weiter.
- **Die Headline-Zahl war zwischen dem früheren Dashboard und dem Vergleichstool
  inkonsistent.** Seitdem gibt es eine einzige kanonische Lösung. Eine Zahl, eine
  Wahrheit, per Test abgesichert.
- **Die Spielort-Daten wurden gegen eine zweite, unabhängige Quelle verifiziert**
  (ESPN und FBref): alle 72 Gruppen-Spielorte identisch, 0 Abweichungen, als Test
  verankert.
- **Die einzige gesetzte Annahme (max. 3 Teams pro Camp-Stadt) ist durchgerechnet,
  nicht behauptet.** Eine Sensitivitätskurve über cap=2 bis 6 zeigt den Trade-off
  zwischen Dispersion und Reise-km offen.
- **Bewusst nicht gebaut:** Branch-and-Price (das Problem ist polynomiell exakt
  lösbar, ein schweres Verfahren wäre Theater), Reisezeit-Constraints (bei 4 Tagen
  Spielabstand nie bindend), erfundene Hotel/Security-Daten in den Ops-Dossiers.
  Lieber ehrlich weglassen als beeindruckend faken.

Jeder Fix wurde verifiziert: unabhängige Nachrechnung, Schritt-für-Schritt-Vergleich
des schnellen Optimierers gegen die Vollberechnung, Mutationsproben für die
kritischen neuen Tests. Die volle Audit- und Remediation-Spur steht in
`docs/AUDIT_2026-06-26.md` und `docs/REMEDIATION_2026-06-26.md`.

---

## Nachprüfung am echten Turnier (2026-12-26)

Die −22 % gelten nur für die **Gruppenphase**, und die Lösung dahinter hat zwei
Schwächen: In 11 von 12 Gruppen wohnen Gegner derselben Gruppe in derselben
Camp-Stadt, und die K.-o.-Phase kommt nicht vor. `python -m
tools.compare_full_tournament` rechnet deshalb alle 104 Spiele nach. Entschieden wird
nur mit Wissen von vor dem Eröffnungsspiel (Elo, 20.000 simulierte Turniere),
bewertet wird am tatsächlichen Verlauf:

| Plan | Gruppenphase | ganzes Turnier, erwartet | ganzes Turnier, **echt** | Gruppen mit Gegnern am selben Ort |
|---|---:|---:|---:|---:|
| FIFA (reale Camps) | 239.858 km | 450.252 km | 450.149 km | 0 |
| Städte cap=3 (bisherige Headline) | −21,9 % | −11,8 % | −8,3 % ¹ | 11 |
| Städte cap=3, Gruppengegner getrennt | −13,7 % | −4,8 % | −1,7 % | 0 |
| Tausch der realen Camps, nur Gruppenphase | −16,3 % | −9,4 % | −8,1 % | 0 |
| **Tausch der realen Camps, ganzes Turnier** | −14,5 % | **−10,7 %** | **−10,2 %** | 0 |

¹ Für die Gruppenphase gibt es mehrere gleich gute Zuordnungen. Am ganzen echten Turnier
ergeben sie in Stichproben −8,1 % bis −9,2 %; gezeigt ist eine nach fester Regel gewählte.

**Tausch** heißt: dieselben realen Orte, gleich oft belegt, nur anders verteilt; die drei
Gastgeber bleiben, wo sie waren. Das ist der fairste Vergleich, denn er braucht
weder eine Annahme über Kapazitäten noch Camps direkt am Stadion.

Grenzen: Das echte Turnier ist nur *ein* Verlauf (90 % der Simulationen liegen zwischen
−13,8 % und −7,6 %). Angenommen ist, dass jedes Team sein Camp bis zum Ausscheiden behält
und je Spiel hin- und zurückfährt. Die Verteilung der Gruppendritten nimmt in der
Simulation die erste zulässige statt der FIFA-Tabelle. Quellen: Wikipedia (K.-o.-Spiele),
eloratings.net (Elo), jeweils in den Datendateien vermerkt.

---

KI-gestützter Logistik-Optimierer für die FIFA-Weltmeisterschaft 2026 (USA · Kanada · Mexiko, 48 Teams, 16 Gastgeberstädte, 104 Spiele vom 11. Juni bis 19. Juli 2026).

Anders als beim MLB-Projekt ist der **Match-Spielplan durch die FIFA fest vorgegeben** — optimiert wird daher die **Team-Logistik um diesen festen Plan herum**: vor allem die **Basislager-Zuordnung** (welches Team residiert in welcher Gastgeberstadt) und die daraus folgenden Reiserouten zu den Spielorten. Bewertet wird über **drei Zielgrößen** und konfigurierbare Tradeoff-Profile, unter **einer harten Kapazitäts-Constraint** (max. Teams je Camp-Stadt, `cap`; siehe Status).

## Was das Tool tut

Jedes der 48 Teams spielt drei Gruppenspiele an festgelegten Spielorten. Das Tool wählt je Team ein Basislager (eine der 16 Gastgeberstädte) so, dass über alle Teams hinweg drei Ziele gegeneinander abgewogen werden:

- **Reiselogistik** — Gesamt-Flugdistanz aller Mannschaften + Jetlag (Zeitzonen-Hops), Charter-Modell aus dem MLB-Projekt (700 km/h, 3 h Boden-Overhead, 0,5 h Jetlag-Aufschlag/Zone)
- **Markt-Standort** — Präferenz für Basislager in großen Gastgeber-Märkten (Proxy: Metropolregion-Größe der Camp-Stadt, US zusätzlich Nielsen-DMA-belegt; `data/host_market.json`). *Ehrlich:* das ist eine reine Standort-Präferenz, **keine** belastbare Fan-/Broadcast-Reichweite. Nur im cap=4-Modus wirksam (unter cap=3 konstant).
- **Volunteer/Ops** — Vermeidung von Überkonzentration mehrerer Teams in einer Stadt (Sicherheits-/Hotel-/Personal-Last)

**Als KPI (nicht optimiert):** CO2 (10 kg/km Charter) und Reisekosten (30 USD/km). CO2 ist exakt proportional zur Reise-km und daher **keine eigenständige Optimierungsachse** (würde sonst nur die km-Minimierung verdoppeln).

## Schnellstart

```bash
pip install -r requirements.txt

# Spielplan aus der offiziellen FIFA-Fixture-Liste importieren (ersetzt match_schedule.json):
python -m tools.import_fifa_fixtures
#   Quelle: data/fifa_fixtures_official.json (Slot-Format). Aktueller Datenstand:
#   ALLE 72 Gruppen-Spielorte offiziell, 0 Fallback (verifiziert per Test).
#   Der Importer hat einen Cluster-Fallback NUR für den Fall fehlender Venues
#   (venue=null) — er greift im jetzigen Datensatz nicht.

# Basislager-Optimierung (Balanced-Profil):
python -m src.wc.main --profile balanced --iterations 20000 --out output/wc/balanced.json

# Alle Profile vergleichen:
python -m src.wc.main --compare-all

# Pareto-Front über die 3 Zielgrößen (schreibt output/wc/pareto.json):
python -m src.wc.main --pareto --iterations 8000 --n-interior 8

# Nur Baseline (Basislager = Spielort des 1. Gruppenspiels) bewerten:
python -m src.wc.main --baseline --profile balanced
```

Profile: `balanced`, `team_health`, `markt_first`, `ops_light` (siehe `src/wc/profiles.py`).

## Architektur (WC-Kern)

```
FIFA World Cup 2026 Logistics Optimizer/
├── data/
│   ├── host_cities.json     16 Gastgeberstädte + Stadien + Kapazität + Koordinaten + Timezone + Region
│   ├── teams.json           48 Teams + Gruppen (A–L) + Konföderation + Gastgeber-Flag
│   ├── fifa_fixtures_official.json  Offizielle Fixture-Liste (Slot-Format) — Quelle für den Importer
│   └── match_schedule.json  104 Spiele (72 Gruppe + 32 K.o.); erzeugt von tools/import_fifa_fixtures.py
├── src/wc/                  WC-Kern (portiert aus dem MLB-Hauptpfad)
│   ├── geo.py               Haversine + Charter-Flugmodell + CO2/Kosten + DST-Zeitzonen
│   ├── loader.py            Lädt Städte/Teams/Spielplan, mappt Team -> Spielorte
│   ├── travel.py            Reise je Team gegeben Basislager (Round-Trip / Chained)
│   ├── scoring.py           3 Zielgrößen (reise/markt/ops) + CO2/Kosten als KPI
│   ├── canonical.py         kanonische Lösung (best-of-8) — eine Wahrheit f. Dashboard+compare
│   ├── profiles.py          Tradeoff-Profile + gewichtete Zielfunktion
│   ├── optimizer.py         Simulated Annealing über Basislager-Zuordnungen
│   ├── tournament.py        Ganzes Turnier: Elo-Simulation, erwartete Kosten, Zuordnung
│   └── main.py              CLI-Einstiegspunkt
├── site/                    Website
├── film/                    Quellen des Eröffnungsfilms (Blender)
├── tools/build_wc_schedule.py  Spielplan-Generator (Provenienz dokumentiert)
├── tests_wc/                Tests (34)
└── docs/HANDOVER_WC_PORT.md Modul-Landkarte MLB -> WC + Sprint-Plan für den 1:1-Vollport
```

## Datenquellen & Provenienz

- **Gastgeberstädte, Stadien, Kapazitäten, Regionen**: FIFA / Wikipedia „2026 FIFA World Cup" (Stand 2026-06).
- **Teams & Gruppen**: FIFA-Finalauslosung vom 5. Dez. 2025 (Gruppen A–L).
- **Spielplan**: Matchday-Daten, Paarungen **und alle 72 Gruppen-Spielorte real** (offizieller FIFA-Spielplan via ESPN, Stand 2026-06), importiert über `tools/import_fifa_fixtures.py`. **Unabhängig gegengeprüft** gegen eine zweite Quelle (FBref, abgerufen 2026-06-27): **72/72 Spielorte identisch**, 0 Abweichungen — als reproduzierbarer Test verankert (`tests_wc`, Referenz `data/venue_crosscheck_fbref.json`). K.o.-Slot-Struktur real; einige K.o.-Venues noch offen (für das Reisemodell der Gruppenphase irrelevant).

## Status / Port-Fortschritt

**Kanonische Headline-Zahl (eine Wahrheit, beweisbar optimal):** Gruppenphase,
kanonische Lösung (`balanced`, **harte Kapazität cap=3**, **exakt** via min-cost-
Transport, `src/wc/canonical.py`+`exact.py`): **187.270 km** gegenüber den realen
FIFA-Camps **239.858 km** → **−22 %** (naive Baseline „Camp = 1. Spielort": 211.485 km).
`tools/compare_vs_fifa` speist sich aus genau dieser Funktion. CO2 (KPI, Faktor 10 kg/km):
1.873 t vs 2.399 t.

**Die ehrliche Zahl wurde über mehrere Schritte realistischer (jeweils nach unten):**
- **−30 %** (früheste Fassung) — Artefakt: km zählte **doppelt** (`reise` + kollineares `nachhaltigkeit`=CO2).
- **−30 %** (167.510 km, exakt, **kein Cap**) — theoretisches Reise-Optimum, wenn Teams frei clustern dürften (mit den korrigierten Modellannahmen).
- **−22 %** (187.270 km, **cap=3**, exakt) — nach harter Dispersions-Constraint **und** Local-Transfer-Sockel. **Die Dispersion kostet +19.760 km (+11,8 %)** ggü. dem unbeschränkten Optimum. Das ist die belastbarste Zahl.

**Harte Constraint:** Je Camp-Stadt **max. `cap` Teams**, hart durchgesetzt
(eine verletzende Lösung wird nie betreten/zurückgegeben). **Default cap=3** (= 48 Teams/16 Städte;
am nächsten an der realen FIFA-Dispersion). `cap` ist eine **Annahme** (keine offizielle FIFA-Zahl) —
aber eine **durchgerechnete** (`python -m tools.cap_sensitivity`, Tabelle/Kurve unten):

| cap | km | vs FIFA | Slack | naive Baseline gültig? | Mehrziel |
|---:|---:|---:|---:|---|---|
| 2 | **infeasibel** (32 Slots < 48 Teams) | — | −16 | — | — |
| **3** (gewählt) | **187.270** | **−21,9 %** | 0 | nein | kollabiert (markt/ops konstant) |
| 4 | 168.522 | −29,7 % | 16 | ja | aktiv |
| 5 | 167.562 | −30,1 % | 32 | ja | aktiv |
| 6 | 167.510 | −30,2 % | 48 | ja | aktiv |

**cap=3 ist die engste sinnvolle Dispersion bei voller Auslastung** (16×3 = 48 = alle Teams, null Slack):
schärfer geht nicht (cap=2 infeasibel), lockerer (cap≥4) erlaubt Clustering und spart Reise-km — aber auf
Kosten der realitätsnahen Streuung (und schaltet das Mehrziel erst wieder frei). Der Sprung cap=4→6 bringt
fast nichts mehr (−0,6 %): das Reise-Optimum ist faktisch bei cap=4 erreicht, die Dispersion bei cap=3 kostet
gemessen **+19.760 km (+11,8 %)** ggü. dem freien Optimum. Bleibt eine Annahme — jetzt aber mit Trade-off-Kurve
belegt (Chart `dashboard/cap_sensitivity.html`, Daten `output/wc/cap_sensitivity.json`, verifiziert in `tests_wc`).
- Bei **cap=3** ist jede Stadt exakt voll → `markt`/`ops` werden **konstant** → das Problem ist
  effektiv **single-objective** „minimiere Reise bei exakt 3 Camps/Stadt" und **in Polynomialzeit
  EXAKT lösbar** (Transport-Problem, `src/wc/exact.py`). Daher ist die Headline **beweisbar optimal**,
  nicht heuristisch — ein schweres Branch-and-Price ist hier unnötig. Der SA (allgemeine Engine für
  cap=4/What-if) wird gegen den Exaktwert verifiziert.
- **cap=4** als Modus erhalten (markt/ops variieren → echte Mehrziel-Pareto-Front; die Headline bleibt cap=3).
- **Reisezeit-Machbarkeit/Ruhetage bewusst NICHT gebaut:** min. Spielabstand 4 Tage ≫ ~10 h Reise →
  der Constraint würde nie binden (Schein-Constraint). Datenbeleg in `docs/REMEDIATION_2026-06-26.md`.
- **Baseline-Gültigkeit unter cap=3:** FIFA-Camps gültig (max 1 Team/Ort); **naive Baseline ungültig** (max 4).

**Modell-Verfeinerungen (Audit-Erweiterung):**
- **Local-Transfer-Sockel** (~50 km Round-Trip/Spiel, Annahme): auch bei Basislager=Spielort-Stadt
  entsteht Bodentransfer → der frühere 0-km-Vorteil ist behoben (er bleibt strukturell klein und ist offengelegt).
- **`markt`-Achse mit echten Daten** (`data/host_market.json`): Marktgröße = Metropolregion (US zusätzlich
  Nielsen-DMA-belegt), statt der früheren Stadionkapazität. Bleibt ehrlich ein Standort-Proxy (kein Fan/Broadcast-Wert)
  und ist nur im cap=4-Modus wirksam.
- **Reproduzierbar:** alle Zahlen deterministisch (exakter Solver / feste Seeds).

**Fertig & lauffähig:** Datenlayer (72/72 offizielle Venues, 0 Fallback), Geo-/Reise-Modell mit
Local-Transfer, Scoring (echte Marktdaten), exakter Solver + SA mit harter Kapazität (Schritt-für-Schritt
verifiziert), Pareto-Explorer (cap=4), What-if-Engine, Ops-Dossiers, `compare_vs_fifa`, Venue-Cross-Check (FBref), Tests.

**Inzwischen umgesetzt:** What-if/Disruption-Engine (`src/wc/whatif.py`, exakte Re-Optimierung
unter force/forbid, meldet infeasible statt zu „reparieren"), Ops-Dossiers je Team
(`src/wc/dossier.py`, ehrliches Reise-Briefing ohne erfundene Hotel-/Security-Daten),
zweite unabhängige Quelle fürs Venue-Matching (FBref-Cross-Check, 72/72 identisch, als Test verankert).

**Bewusst noch offen (siehe `docs/HANDOVER_WC_PORT.md`):** restliche K.o.-Venues (für das
Reisemodell der Gruppenphase irrelevant; FBref führt sie nur ergebnisabhängig, nicht als feste
Slot-Venues). Reisezeit-/Ruhetage-Constraints sind datenbedingt nicht sinnvoll (s.o.).

## Verwandtes Projekt

Der Reiseoptimierer für den MLB-Spielplan, aus dem dieses Projekt entstanden ist:
[TPakey/mlb](https://github.com/TPakey/mlb). Sein Code lag früher auch hier und steckt noch
in der Git-Historie.

Inoffizielles Projekt, nicht mit der FIFA verbunden.
