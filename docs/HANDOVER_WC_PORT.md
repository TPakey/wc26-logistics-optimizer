# Handover — Port MLB → FIFA World Cup 2026

Stand: 2026-06-26. Dieses Dokument beschreibt (1) was bereits portiert und lauffähig ist, (2) die Modul-Landkarte MLB → WC für den verbleibenden 1:1-Vollport, und (3) einen Sprint-Plan.

## 1. Domänen-Unterschied (entscheidend)

| Aspekt | MLB | World Cup 2026 |
|---|---|---|
| Spielplan | wird **optimiert** (2.430 Spiele) | **fest durch FIFA** (104 Spiele) — wird *nicht* optimiert |
| Optimierungsvariable | Serien-Platzierung, Heim/Auswärts | **Basislager-Stadt je Team** + Reiserouten |
| Akteure | 30 Franchises, feste Heimstadien | 48 Nationalteams, **kein** festes Heimstadion |
| Regelwerk | MLBPA-CBA (AC-2.1.8/9 etc.) | FIFA-Erholungsregeln, Reisefenster zwischen Spieltagen |
| Zeitraum | ~6 Monate | 39 Tage (11.6.–19.7.2026) |
| Geografie | USA + Toronto | USA + Kanada + Mexiko (3 Zeitzonen-Cluster, 3 Länder) |

Folge: MLB-spezifische Module (CBA, Doubleheader, All-Star-Break, Retrosheet) haben **kein** direktes WC-Analogon und werden durch WC-Konzepte ersetzt, nicht 1:1 übersetzt.

## 2. Bereits portiert (src/wc/, lauffähig + getestet)

| Neu (WC) | Herkunft (MLB) | Inhalt |
|---|---|---|
| `geo.py` | `distance.py`, `timezones.py`, `metrics.py` | Haversine, Charter-Flugmodell (Konstanten 1:1), CO2/Kosten, DST-Zeitzonen |
| `loader.py` | `data_loader.py`, `loaders.py` | Städte/Teams/Spielplan laden, Team→Spielorte |
| `travel.py` | `travel.py` | Reise je Team gegeben Basislager (Round-Trip + Chained) |
| `scoring.py` | `scoring.py`, `legacy/scoring.py` | 3 Zielgrößen (reise/markt/ops) + CO2 als KPI, statt 7 Score-Kategorien (CO2 als 4. Achse entfernt, s. u.) |
| `profiles.py` | `profiles.py` | Tradeoff-Profile + gewichtete Zielfunktion |
| `optimizer.py` | `generator_optimizer.py` (SA-Teil) | Simulated Annealing über Basislager |
| `main.py` | `main.py` | CLI (`--profile`, `--compare-all`, `--baseline`) |
| `data/host_cities.json` | `data/teams.json` (Stadion-Teil) | 16 Venues + Region + Kapazität |
| `data/teams.json` | `data/teams.json` | 48 Teams + Gruppen |
| `data/match_schedule.json` | `data/mlb_schedule_*.json` | 104 Spiele (Generator: `tools/build_wc_schedule.py`) |
| `tests/test_wc_core.py` | `tests/test_invariants.py` u.a. | 6 Tests (Daten/Geo/Optimierer/Determinismus) |

## 3. Modul-Landkarte für den Vollport (offen)

| MLB-Modul | WC-Analogon | Aufwand | Hinweis |
|---|---|---|---|
| `pareto.py` / `pareto_types.py` | Pareto-Front über die 4 WC-Dimensionen | M | SA-Schema steht bereits; Dirichlet-Sampling der Profilgewichte übernehmen |
| `whatif.py` → `whatif_core/` | Szenarien: Team-Camp erzwingen, Stadion-Blackout, Reisestörung | M | `force`/`blackout`/`compare` direkt übertragbar |
| `disruption.py`, `repair_*.py` | Re-Optimierung bei Ausfall (z.B. K.o.-Umzug) | M | lokale Repair-Moves auf Basislager statt Serien |
| `branch_and_price.py`, `greenfield_*`, `colgen/` | Exakte Basislager-Zuordnung mit Kapazitäten (MIP) | L | optional; Gurobi-Setup-Skripte sind bereits vorhanden |
| `ops_dossier.py`, `ops_*`, `dashboard/build_ops_dashboard.py` | Reise-/Hotel-/Security-Dossier je Team & Spielort | M | Ops-Suite-Design 1:1 nutzbar |
| `tv_slots.py`, `revenue.py` | Anstoßzeit-/TV-Markt-Modell (Fan/Broadcast vertiefen) | M | benötigt offizielle Anstoßzeiten |
| `chronobiology.py`, `player_fatigue.py` | FIFA-Erholung: ≥ Ruhetage zwischen Spielen, Jetlag-Last | S | Jetlag ist bereits in `geo`/`scoring` |
| `dashboard/*` | D3-Explorer für Basislager-Karte + Pareto | M | HTML-Gerüst vorhanden |
| `tools/api.py` | REST-API für WC-Optimierung | S | FastAPI-Gerüst vorhanden |
| `tools/fetch_*`, `update_external_data.py` | **Import der offiziellen FIFA-Fixture-Liste** (ersetzt Modell-Venues) | S | höchste Datenpriorität |
| CBA / `regulations/*`, `doubleheaders.py`, Retrosheet | **entfällt** (kein WC-Analogon) | — | als historischer Kontext belassen oder entfernen |

Aufwand: S ≈ <0,5 Tag, M ≈ 1–2 Tage, L ≈ mehrtägig.

## 4. Empfohlener Sprint-Plan

- **WC-1 (Grundlage)** ✅ erledigt: Daten, Kern, Scoring, Optimierer, Tests, CLI.
- **WC-2 (Echte Daten):** ERLEDIGT. `tools/import_fifa_fixtures.py` liest die offizielle Liste (`data/fifa_fixtures_official.json`, Slot-Format), löst Slots→Teams auf und schreibt `match_schedule.json`. **Alle 72 Gruppen-Spielorte sind jetzt offiziell** (Quelle: ESPN-Spielplan, Browser-gerendert, abgeglichen 2026-06; eingetragen via `tools/_apply_espn_venues.py`). K.o.-Slot-Struktur (M73–M104) offiziell inkl. HF/Platz3/Finale-Venues; übrige K.o.-Venues offen (für Reisemodell der Gruppenphase irrelevant). Der FIFA-Reisevergleich (`tools/compare_vs_fifa.py`) ist damit belastbar.
- **WC-3 (Pareto + What-if):** Pareto TEILWEISE ERLEDIGT — `src/wc/pareto.py` (Anker- + Dirichlet-Interior-Profile, Dominanzfilter, ≥7 nicht-dominiert) + CLI `--pareto`. OFFEN: `whatif_core/` (Szenarien) portieren.
- **WC-4 (Ops + Dashboard):** Dashboard ERLEDIGT — `dashboard/build_wc_dashboard.py` erzeugt eigenständiges `wc_dashboard.html` (Pareto-Scatter mit frei wählbaren Achsen + Basislager-Karte + Team-Tabelle). OFFEN: Team-Dossiers je Spielort (Reise/Hotel/Security).
- **WC-5 (Exakt + API):** Branch-and-Price-Basislagerzuordnung (Gurobi) + REST-API.

## 5. Bekannte Vereinfachungen (zu schließen)

- **Stadionzuordnung je Gruppenspiel ist OFFIZIELL** (72/72, 0 Fallback; Quelle ESPN-Spielplan, abgeglichen 2026-06; per Test gesichert). Der frühere Hinweis „regionales Clustering-Modell" ist seit dem Import **überholt**. Der Cluster-Fallback im Importer greift nur bei fehlenden Venues und ist im aktuellen Datensatz inaktiv.
- **Harte Constraint vorhanden: Kapazität ≤ `cap` Teams/Stadt** (Default cap=3, Annahme; hart durchgesetzt via Swap-Nachbarschaft + Verwerfung, nie verletzbar). Reisezeit-Machbarkeit/Ruhetage **bewusst weggelassen** (bei 4-Tage-Abständen ≫ ~10 h Reise nie bindend — Datenbeleg in REMEDIATION Teil 3). Bei cap=3 wird das Problem single-objective (markt/ops konstant); cap=4 erhält die Mehrziel-Struktur.
- Reisemodell nimmt **Round-Trips** Basislager↔Spielort an. Der frühere `chained=True`-Pfad wurde als toter, nicht kalibrierter Pfad **entfernt**.
- **Struktureller Vorteil im FIFA-Vergleich:** Basislager = Spielort (0 km) ist erlaubt, reale FIFA-Camps sind getrennt. Optional als Modelloption: Mindestabstand Camp↔Spielort.
- CO2 ist **keine eigene Achse** (= km × 10 kg/km, kollinear); nur KPI. „fan_broadcast" wurde zu **`markt`** umbenannt (reine Standort-Präferenz, kein Fan/Broadcast-Wert).
- **`markt`-Achse — ENTSCHIEDEN (REMEDIATION Teil 4):** Statt der früheren Stadionkapazität jetzt mit echten Daten hinterlegt — Metropolregion-Größe, US zusätzlich Nielsen-DMA-belegt (`data/host_market.json`). Bleibt ehrlich ein **Standort-Proxy** (kein Fan/Broadcast-Wert) und ist nur im cap=4-Modus wirksam (unter cap=3 konstant). Die frühere offene Frage „arbiträr motiviert" ist damit geschlossen.
- Normierungsfaktoren in `profiles.NORM` sind grob (alle 1.0); `reise` dominiert bewusst.
- Die in der Auslosung gelisteten Teams entsprechen dem Wikipedia-Stand 2026-06; etwaige Playoff-Nachrücker bitte gegen die finale FIFA-Liste prüfen.
