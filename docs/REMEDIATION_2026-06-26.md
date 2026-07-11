# Remediation — Umsetzung des Audits (2026-06-26)

Bearbeitet: alle P0/P1/P2 aus `docs/AUDIT_2026-06-26.md`. Jeder Fix verifiziert.
Scope: nur Aufräumen/Korrigieren — die offenen Module wurden NICHT gebaut.

> **Lesehinweis (Chronologie):** Dieses Dokument ist ein Verlaufsprotokoll. Die
> Headline-Zahl wurde über mehrere Schritte ehrlich nach unten korrigiert:
> **174.489 (P0.1)** → **184.111 (Teil 3, cap)** → **187.270 (Teil 4, exakt + Local-Transfer)**.
> **Aktueller, kanonischer Stand ist 187.270 km / −22 % (= −21,9 %).** Auch die *naive
> Baseline* änderte sich über die Schritte (**208.235 → final 211.485**, durch das
> Local-Transfer-Modell). Die früheren Werte in den Abschnitten P0.1 und Teil 3 sind
> bewusst als historische Zwischenstände erhalten, NICHT als aktueller Stand zu lesen.

## Vorher / Nachher der Headline-Zahl (P0.1) — mit Beleg

| | Optimiert (km) | vs FIFA | CO2 (t) | Quelle |
|---|---|---|---|---|
| **Vorher** | Dashboard 172.788 (**−28 %**) ≠ compare 168.676 (**−30 %**) | inkonsistent | 950 (Faktor 5,5) | zwei Snapshots |
| **Nachher** | **174.489 (−27 %)** überall identisch | konsistent | 1.745 (Faktor 10) | `src/wc/canonical.py` |

Beleg (frisch ausgeführt):
- Dashboard `anchor_balanced.total_km` im HTML = **174.489**
- `tools.compare_vs_fifa` „Optimiert (16 Städte)" = **174.489**, „vs FIFA −27,3 %"
- Beide rufen dieselbe Funktion `canonical_solution()` (balanced, best-of-8, 40k, Seeds 42–49).

Kanonische Zahl = **174.489 km, −27 %** (FIFA 239.858 / naive Baseline 208.235).
*(Stand P0.1; aktueller kanonischer Wert **187.270 km / −22 %**, aktuelle naive Baseline **211.485** — beide änderten sich mit cap und Local-Transfer.)*

## Changelog (Datei · Was · Warum)

**P0.1 — eine kanonische Zahl**
- `src/wc/canonical.py` (neu): `CANON` + `canonical_solution()` = best-of-8 @ 40k. Einzige Quelle der Headline.
- `tools/compare_vs_fifa.py:56–78` nutzt jetzt `canonical_solution()` statt freier `optimize(--profile/--iterations/--seed)`-Args (die „eine Wahrheit" untergruben).
- `dashboard/build_wc_dashboard.py:60–66` überschreibt den Pareto-`anchor_balanced` mit der kanonischen Lösung → Dashboard-Headline == compare.
- `src/wc/pareto.py:101–110` erzeugt den Balanced-Anker via `optimize_best` (CANON-Parameter).
- `output/wc/pareto.json` mit 40k neu erzeugt.

**P0.2 — veraltete Doku**
- `docs/HANDOVER_WC_PORT.md:60–66` „Bekannte Vereinfachungen": „regionales Clustering-Modell" → **72/72 offiziell, 0 Fallback**; plus weiche-Ziele-, struktureller-Vorteil-, CO2-/markt-Hinweise.
- `README.md:5,9,12–14` „vier Zielgrößen" → **drei** (reise/markt/ops); CO2 als KPI; „Fan & Broadcast" → ehrliches „Markt-Standort".
- `README.md:24–27` Schnellstart: Cluster-Fallback-Suggestion → „72/72 offiziell, 0 Fallback".
- `README.md:60` Architektur „4 Zielgrößen (…/nachhaltigkeit/fan_broadcast/…)" → „3 (reise/markt/ops) + KPI"; `canonical.py` ergänzt.
- `README.md` Status komplett neu: kanonische Zahl, weiche Ziele, struktureller Vorteil, was fertig/offen ist (Pareto+Dashboard sind fertig, nicht mehr „offen").
- `src/wc/main.py:5,68,72,100` Reste (`sustainability`, `s.fan_broadcast`, „4 Dimensionen").

**P0.3 — fehlende Tests** (`tests/test_wc_core.py`, +6 Tests, gegengeprüft dass sie rot werden)
- `test_venue_provenance_zero_fallback` — `group_model_fallback==0` & alle `venue_source=='fifa_official'` (vorher nur Key-Existenz).
- `test_every_match_venue_resolves_to_city` — jede Venue-ID löst auf eine Stadt auf.
- `test_scores_total_km_matches_independent_recompute` — Scoring == eigene Haversine-Round-Trip-Rechnung.
- `test_headline_km_regression` — FIFA 239.858 & Baseline 208.235 unabhängig nachgerechnet (Gegenprobe: verschobene Koordinate → 246.652 → rot). *(Stand P0.1; Test prüft heute FIFA 239.858 / Baseline 211.485.)*
- `test_canonical_solution_is_stable_and_known` — kanonisch = 174.489 & deterministisch. *(Stand P0.1; Test prüft heute 187.270.)*
- `test_sa_reaches_exact_km_optimum` — reine km-Minimierung trifft 164.160.

**P1.4 — CO2 ehrlich**
- `src/wc/scoring.py`, `src/wc/profiles.py`: „nachhaltigkeit" als Achse **entfernt** (war exakt km×Faktor, kollinear). CO2 nur noch KPI.
- `src/wc/geo.py:21–24` CO2-Faktor **5,5 → 10,0 kg/km** (Narrowbody-Charter realistischer; relativ unverändert).

**P1.5 — fan_broadcast**
- `src/wc/scoring.py`: `fan_broadcast` → **`markt`** umbenannt + Docstring „keine Fan/Broadcast-Reichweite, nur Standort-Präferenz". Dashboard/main/pareto-Labels nachgezogen.

**P1.6 — struktureller Vorteil offengelegt**
- `tools/compare_vs_fifa.py:99–106` „Fairness 2": Basislager = Spielort (0 km) erlaubt, FIFA-Camps getrennt.
- `dashboard/build_wc_dashboard.py` Footer + `README.md` Status entsprechend.

**P1.7 — Balanced-Streuung**
- `src/wc/optimizer.py`: `optimize_best(restarts, base_seed)` = deterministisch beste aus N Seeds. Kanonisch nutzt best-of-8 → Streuung = 0 (reproduzierbar).
- Zusätzlich: Optimierer auf **inkrementelle Zielwert-Aktualisierung mit Kostentabellen** umgebaut (~600× schneller; identische Zahlen, am Ende authoritatives Re-Scoring + assert).

**P2.8 — pytest grün**
- `pytest.ini:3` `python_files = test_wc_*.py` → nacktes `pytest` sammelt nur WC-Tests, **14 passed, 0 Errors** (vorher 19 Collection-Errors aus MLB-Alt-Tests).

**P2.9 — toter/irreführender Code**
- `tools/generate_trip_dossier.py:1` prominenter „MLB-ALTLAST — nicht Teil der WC-Pipeline"-Banner.
- `src/wc/travel.py`, `src/wc/optimizer.py`: `chained=True`-Pfad **entfernt** (toter, nicht kalibrierter Pfad mit eigener Semantik).

**P2.10 — nur weiche Ziele**
- In README-Status und HANDOVER klar kommuniziert; harte Constraints als nächste Erweiterung vermerkt (nicht gebaut).

## Testlauf

`pytest` (nackt, `PYTHONPATH=.`): **14 passed in ~2,5 s**, 0 Errors.

## Designentscheidungen (offengelegt + begründet)

1. **CO2 als KPI statt Achse, Faktor 10.** CO2 war exakt `km×5,5` → keine eigene
   Trade-off-Achse; als 4. Ziel zu führen war irreführend. Faktor 10 ist für einen
   737/A320-Charter (Gesamtemission je km) realistischer; wirkt auf alle Varianten
   gleich, daher relativer Vergleich unverändert.
2. **`fan_broadcast` → `markt` (umbenannt, nicht ersetzt).** Der Wert misst
   nachweislich nur die Marktgröße der Camp-Stadt. Statt einen erfundenen
   Fan/Broadcast-Faktor zu erfinden (wäre wieder arbiträr), ehrlich benannt als
   reine Standort-Präferenz. Bleibt eine echte (wenn kleine) Trade-off-Achse.
3. **Kanonisch = best-of-8 (deterministisch).** Der gekoppelte Zielterm
   (markt/ops) ist multimodal (4,1 % Seed-Streuung). best-of-N ist Standard und
   reproduzierbar; der separierbare km-Teil wird ohnehin exakt getroffen. Damit
   ist die Headline eine feste Zahl, kein Zufallswert. (3 Ziele statt 4 ist Folge
   von Entscheidung 1.)

## Bewusst offen (NICHT in diesem Scope gebaut)

- What-if-/Disruption-Engine, Ops-Dossiers je Team, Branch-and-Price.
- **Harte Constraints** (FIFA-Ruhetage, Reisezeit-Machbarkeit) — nächste echte Methodik-Erweiterung.
- Restliche K.o.-Venues (nur HF/Platz3/Finale gesetzt; fürs Gruppenphasen-Reisemodell irrelevant).
- Optionaler Mindestabstand Camp↔Spielort (gegen den strukturellen Vorteil).
- Zweite unabhängige Quelle fürs Team→Stadion-Matching (bislang nur ESPN-Abgleich).

---

## Nachbesserung (Teil 2) — drei nachgezogene Punkte

**1. Inkrementeller Optimierer — Suchpfad-Äquivalenz bewiesen (nicht nur finale Zahl).**
`src/wc/optimizer.py` bekam einen optionalen Schritt-`trace` (RNG-Reihenfolge
unverändert: `random()` nur bei delta>0). Neuer Test
`tests_wc/test_wc_core.py::test_incremental_search_matches_full_recompute_stepwise`
stellt den inkrementellen Pfad im **multimodalen balanced-Modus** (Seeds 1,2,
je 2500 Iter) Schritt für Schritt gegen eine ehrliche Voll-Neuberechnung
(`all_travel`+`score`): in JEDEM Move wird `|delta_inkrementell − delta_voll| < 1e-6`
**und** die identische Akzeptanz-/Verwerf-Entscheidung geprüft.
**Ergebnis: 0 Mismatches** (Skript-Lauf: 8.396 Moves über 3 Seeds, 0 Abweichungen).
Damit ist der ~600x-Umbau verteidigt; **kein Bug**, die kanonische Zahl bleibt 174.489 *(Stand P0.1; final 187.270)*.

**2. pytest-Quarantäne sauber statt Namensschema-Trick.**
WC-Tests nach `tests_wc/` verschoben (eigenes `conftest.py` hält `src/` im Pfad);
`pytest.ini`: `testpaths = tests_wc`, `python_files = test_*.py` (Default
wiederhergestellt). Die MLB-Alt-Tests unter `tests/` sind durch das Verzeichnis
quarantänisiert, nicht durch einen Namensfilter. Beleg: `tests_wc/test_imports.py`
(bewusst NICHT `test_wc_*` benannt) wird gesammelt. Nacktes `pytest`: **16 passed, 0 Errors.**

**3. Ehrlichkeits-Erklärung −27 % vs −30 %** in `README.md` (Status) verankert:
früher zählte km doppelt (`reise` + kollineares `nachhaltigkeit`), was balanced
km-lastig machte und die Einsparung auf −30 % aufblähte; nach Entfernen der
kollinearen Achse sind die **−27 % die korrekte, ehrliche** Zahl.

**Offen vermerkt (nicht gebaut): `markt`-Achse.** „Basislager in Stadt mit großem
Stadion" ist umbenannt, aber als Optimierungsziel weiterhin arbiträr motiviert
(siehe HANDOVER §5). Offene methodische Frage: wozu dient die Achse inhaltlich?

---

## Teil 3 — Harte Constraints (2026-06-26)

**Datengrundlage geprüft (Orientierung).** Entscheidungsvariable = nur Basislager je Team
(16 Städte). Spielplan fix, **keine Anstoßzeiten** (nur Tagesdaten). Min. Spielabstand je Team
= **4 Tage** (Verteilung 4×12/5×24/6×52/7×8); längste Spielort↔Spielort-Distanz → **~10 h** Charter.

**Constraint-Entscheidung (mit Begründung):**
- **NICHT gebaut: Reisezeit-Machbarkeit & Mindest-Ruhetage** — bei 4 Tagen ≫ 10 h **niemals bindend**
  (Faktor ~10); Ruhetage folgen aus dem fixen Plan. Ein solcher Constraint wäre eine Scheinlösung.
  Ehrlich weggelassen (Datenbeleg oben).
- **GEBAUT: harte Kapazitätsgrenze je Camp-Stadt, `cap`.** Einzige Bedingung, die (a) Funktion der
  Entscheidungsvariable, (b) operativ real (Trainingsstätten/Hotels/Security), (c) bisher nur weich war.
  **Default cap=3** (= 48/16; am nächsten an FIFA-Dispersion: real max 2 Teams/Ort über 44 Orte → im
  16-Städte-Modell ist gleichmäßig 3/Stadt das engste Äquivalent). **`cap` = begründete ANNAHME**
  (keine offizielle FIFA-Quelle). **cap=4 als Modus** (Mehrziel bleibt).

**Durchsetzungsmechanismus — warum wirklich hart (`src/wc/optimizer.py`):**
- Feasibler Start (`_feasible_start`, greedy ≤cap) + Nachbarschaft, die Feasibility als Invariante hält:
  **SWAP** zweier Teams (Counts unverändert) ODER **Einzel-Move nur in eine Stadt mit Platz**
  (`counts[new] < cap`), sonst **sofort verworfen** (kein random(), kein Score). Keine Penalty.
- `optimize()` endet mit `assert is_feasible(best, cap)` → eine verletzende Lösung kann nie
  zurückkommen. Bei cap=3 (alle Städte voll) laufen nur Swaps — daher die Swap-Nachbarschaft.

**Verifikation (alles belegt):**
- **Exakt-Optimum:** min-Reise bei exakt 3/Stadt via min-cost-Transport (scipy `linear_sum_assignment`,
  16×3 Slots) = **205.459 Reise / 183.959 km** *(Stand Teil 3, vor Local-Transfer; aktuelles exaktes cap=3-Optimum **187.270 km**)*; kanonisch (SA best-of-8) = 205.611 / 184.111 →
  **+0,07 %** (quasi optimal).
- **Nie infeasibel:** 0/12 Seeds verletzen cap=3; cap=4 ebenfalls 0 (Test `test_optimizer_never_returns_infeasible`).
- **Stepwise (cap=3 & cap=4):** inkrementelles Δ **und** Feasibility-Entscheidung == Vollberechnung in
  JEDEM Move (Swap+Einzel+infeasible-Verwerfung), 0 Mismatches (Test `test_incremental_search_matches_full_recompute_stepwise`).
- **Mutationsprobe:** `test_is_feasible_detects_violation` (4 Teams in eine Stadt) → ungültig erkannt.

**Alte vs neue kanonische Zahl — „Machbarkeit kostet":**
| | km | vs FIFA |
|---|---|---|
| unbeschränkt (cap≥4, neuer Optimierer) | 172.877 | −28 % |
| **kanonisch cap=3 (neu)** | **184.111** | **−23 %** |

→ **Die harte Dispersions-Constraint kostet +11.235 km (+6,5 %)** und senkt die ehrliche Einsparung
von −28 % auf **−23 %**. Überall konsistent durchgezogen: `canonical.py` (cap=3), `compare_vs_fifa`
(184.111, −23,2 %, Baseline als cap-ungültig markiert), Dashboard-Headline (184, −23 %), README, dieses Doc.

**Baseline-Gültigkeit unter cap=3:** FIFA-Camps **gültig** (max 1 Team/Ort); **naive Baseline ungültig**
(max 4) — im compare-Output entsprechend gekennzeichnet.

**Single-objective-Kollaps (ehrlich):** Bei cap=3 sind `markt` und `ops` über alle gültigen Lösungen
**konstant** (verifiziert) → das Problem ist effektiv „minimiere Reise s.t. exakt 3/Stadt"; Pareto-Front,
Profile und Dashboard-Auswahl sind in diesem Modus **gegenstandslos** (Test `test_pareto_collapses_under_cap3`).
Deshalb läuft der **Pareto-Explorer im cap=4-Modus** (Mehrziel sinnvoll), während die **Headline cap=3**
bleibt.

**Tests:** nacktes `pytest` **19 passed** (inkl. der 5 neuen Constraint-Tests + Stepwise-Feasibility).

**Echte Quelle vs Annahme:** Spielabstände/Spielorte = real (FIFA/ESPN). **`cap`-Wert = Annahme**
(klar markiert). Exakt-Optimum-Vergleich = berechnet (scipy).

**Bewusst weiter offen:** What-if/Disruption, Ops-Dossiers, Branch-and-Price; Reisezeit/Ruhetage
(datenbedingt nicht sinnvoll); optionaler Mindestabstand Camp↔Spielort.

---

## Teil 4 — Modell-Finalisierung #3/#4/#5 (Backlog 1–7)

**#5 Local-Transfer-Sockel** (`src/wc/geo.py:LOCAL_TRANSFER_KM=50`, in `travel.py` + `optimizer._tables`):
Camp=Spielort kostet jetzt ~50 km Round-Trip/Spiel statt 0 → der strukturelle 0-km-Vorteil ist behoben.
Wert = **Annahme** (kein harter Beleg). Wirkt auf alle Varianten.

**#4 markt-Achse mit echten Daten** (`data/host_market.json`, `scoring.market_scores`):
Marktgröße = Metropolregion (Mio.), US zusätzlich mit Nielsen-2024/25-DMA-Rang belegt (gefetcht).
Ersetzt die frühere Stadionkapazität (arbiträr). Bleibt ehrlich ein **Standort-Proxy**, kein Fan/Broadcast-Wert;
nur im cap=4-Modus wirksam (unter cap=3 konstant). Test `test_market_uses_real_metro_data_not_capacity`.

**#3 Exakter Transport-Solver** (`src/wc/exact.py`, scipy `linear_sum_assignment`):
Unter cap=3 ist das Problem single-objective und **polynomiell exakt** lösbar → die kanonische Lösung
ist jetzt **beweisbar optimal** (`canonical.py` nutzt den Exakt-Solver, nicht mehr SA-best-of-8).
Ein schweres Branch-and-Price ist damit **unnötig** (ehrlich so dokumentiert). Der SA bleibt allgemeine
Engine (cap=4/What-if) und ist gegen den Exaktwert verifiziert (Test `test_exact_solver_optimal_lower_bound`).
`scipy` zu `requirements.txt` ergänzt.

**Neue kanonische Zahl (ersetzt Teil-3-Tabelle):**
| | km | vs FIFA |
|---|---|---|
| unbeschränktes Reise-Optimum (exakt, kein Cap) | 167.510 | −30 % |
| **kanonisch cap=3 (exakt, + Local-Transfer)** | **187.270** | **−22 %** |
| naive Baseline (cap=3-ungültig) | 211.485 | — |

→ Dispersion (cap=3) **kostet +19.760 km (+11,8 %)** (187.270 − 167.510). Überall durchgezogen: `canonical.py`/`exact.py`,
`compare_vs_fifa` (−21,9 %), Dashboard-Headline (187.270, −22 %), README. CO2-KPI 1.873 t vs 2.399 t.

**Tests:** nacktes `pytest` **21 passed** (+ Exakt-Solver-Optimalität, Markt-Daten, aktualisierte Regressionswerte).

---

## Teil 5 — Backlog #1/#2/#6 umgesetzt (2026-06-27)

**#1 What-if/Disruption-Engine** (`src/wc/whatif.py`): fügt der kapazitätsbeschränkten Min-Reise-
Zuordnung harte Zusatz-Constraints hinzu (`force` Team→Stadt, `forbid` Stadt-Blackout) und löst sie
**exakt neu** (gleiches Transport-Verfahren wie die Headline → Resultat bleibt beweisbar optimal unter
dem Szenario). Leerer Lösungsraum wird als `InfeasibleScenario` **gemeldet, nicht stillschweigend
repariert**. **Ehrliche Datenkonsequenz:** unter cap=3 (16×3=48 Slots = 48 Teams) gibt es **null
Slack** → jede `forbid`-Sperrung ist zwangsläufig infeasibel; Blackout-Szenarien brauchen `--cap 4`.
Tests: noop==kanonisch, force respektiert & nie billiger, Blackout braucht Slack, Kollision/Über-
Sperrung erkannt.

**#2 Ops-Dossiers** (`src/wc/dossier.py`): pro Team ein Reise-Briefing aus den vorhandenen Daten —
Basislager, die 3 Gruppenspiele (Datum/Gegner/Spielort/Stadion) und je Spiel km, Flugstunden,
Zeitzonen-Hops, Modus (inkl. Local-Transfer bei Basislager=Spielort), plus Summen (km/CO2/Kosten/
Flüge). **Ehrlich:** ausgewiesen wird nur, was die Daten hergeben; Hotel/Security/Trainingsplatz sind
**bewusst NICHT enthalten** (keine Datengrundlage) — sie wären erfunden. 48 Dossiers nach
`output/wc/dossiers`. Test: Dossier-Summe == `compute_team_travel`, 3 Spiele, Basislager genannt.

**#6 Zweite unabhängige Quelle fürs Venue-Matching:** die 72 Gruppen-Spielorte (Import via ESPN)
wurden gegen **FBref** (abgerufen 2026-06-27, Browser-Render) gegengeprüft — Stadionnamen auf unsere
Stadt-IDs gemappt (inkl. Aliasse Banorte→Azteca/MEX, Reliant→NRG/HOU, Estadio BBVA→MTY,
Akron→GDL, GEHA/Arrowhead→KAN), Abgleich pro (Matchday, Paarung). **Ergebnis: 72/72 identisch,
0 Abweichungen, 0 ungemappt.** Referenz als `data/venue_crosscheck_fbref.json` abgelegt und als
reproduzierbarer Test verankert; Mutationsprobe (ein gefälschter Spielort) lässt den Test korrekt
fehlschlagen. **#7 (restliche K.o.-Venues)** bleibt bewusst offen: FBref führt K.o.-Spielorte nur
ergebnisabhängig (gefüllter Bracket), nicht als feste Slot-Venues — fürs Gruppenphasen-Reisemodell
irrelevant.

**Tests:** nacktes `pytest` **27 passed**.

---

## Teil 6 — Cap-Sensitivität: die Annahme durchgerechnet (2026-06-27)

`cap` (max. Teams/Camp-Stadt) war die einzige nicht hergeleitete Größe der Headline. `tools/cap_sensitivity.py`
löst die kapazitätsbeschränkte Min-Reise mit dem **exakten** Solver (nicht SA) für cap = 2…6:

| cap | Slots | km | vs FIFA | genutzte Städte | Slack | naive Baseline gültig? | Mehrziel |
|---:|---:|---:|---:|---:|---:|---|---|
| 2 | 32 | **infeasibel** | — | — | −16 | — | — |
| **3** | 48 | **187.270** | −21,9 % | 16/16 | 0 | nein (max 4) | kollabiert |
| 4 | 64 | 168.522 | −29,7 % | 16/16 | 16 | ja | aktiv |
| 5 | 80 | 167.562 | −30,1 % | 16/16 | 32 | ja | aktiv |
| 6 | 96 | 167.510 | −30,2 % | 16/16 | 48 | ja | aktiv |

**Befunde:** (1) **cap=2 ist infeasibel** (16×2 = 32 Slots < 48 Teams) — saubere untere Grenze, nicht versteckt.
(2) **cap=3 reproduziert exakt die kanonische 187.270** (Konsistenz-Check gegen `canonical.py`). (3) **Monotonie
hält**: km fällt mit steigendem cap (lockerere Constraint nie teurer) — abgesichert per assert. (4) Der
Single-Objective-**Kollaps tritt nur bei cap=3 auf** (volle Auslastung → markt/ops zwangsläufig konstant);
**empirisch belegt**, indem markt/ops einer zweiten zulässigen Zuordnung verglichen werden (identisch bei cap=3,
verschieden ab cap=4). (5) Der Gewinn cap=4→6 ist marginal (−0,6 %) → das Reise-Optimum ist bei cap=4 praktisch
erreicht; **die Dispersion bei cap=3 kostet +19.760 km (+11,8 %)** ggü. dem freien Optimum (cap=6 = 167.510, deckt
sich mit dem früher separat ermittelten unbeschränkten Optimum).

**Begründung der Wahl cap=3:** engste sinnvolle Dispersion bei **voller Auslastung** (alle 16 Städte, je 3 Teams,
null Slack) — am nächsten an der realen FIFA-Streuung. Es bleibt eine **Annahme** (keine FIFA-Zahl), aber nun
mit Trade-off-Kurve hinterlegt statt nur verteidigt. Output: `output/wc/cap_sensitivity.json`,
Chart `dashboard/cap_sensitivity.html`. Verankert als `test_cap_sensitivity_feasible_monotone_consistent`.

**Tests:** nacktes `pytest` **28 passed**.
