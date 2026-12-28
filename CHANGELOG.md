# Changelog

## 2026-12-28 — Neue Website, Repo aufgeräumt

- Neu: `site/` (Website auf Englisch, ohne Markenlogos) mit Eröffnungsfilm aus echten Daten
  (`film/`).
- Entfernt: altes Dashboard samt FIFA-Emblem und alle MLB-Reste. Sie bleiben in der
  Git-Historie, der MLB-Code lebt in TPakey/mlb. Die alte Adresse leitet auf die neue Seite.
- Gleich gute Lösungen der ersten Fassung werden nach fester Regel entschieden, damit jedes
  System dieselbe wählt (ganzes Turnier −8,3 % statt −8,4 %, Gruppenphase unverändert).
- CI prüft Tests, Prüfsummen, kanonische Zahlen und ob `site/data.json` zum Code passt.

## 2026-12-26 — Ganzes Turnier, geprüft am echten Verlauf

- Neu: `src/wc/tournament.py` (Elo-Simulation, erwartete Kosten, exakte Zuordnung ohne
  Gruppengegner am selben Ort) und `tools/compare_full_tournament.py`.
- Neu: `data/wc2026_knockout.json` (32 echte K.-o.-Spiele) und
  `data/elo_pre_tournament.json` (Stand vor dem Eröffnungsspiel).
- Befund: Die kanonische Lösung (−21,9 %, unverändert) setzt in 11 von 12 Gruppen Gegner in
  dieselbe Camp-Stadt und spart über das ganze echte Turnier 8,4 %. Der Tausch der realen
  Camps mit Blick auf das ganze Turnier spart 10,2 %, ohne geteilte Orte.
- `tests_wc/test_tournament.py`: 6 Tests. Kanonische Zahlen und Dashboard unverändert.

## 2026-07-11 (4) — Making-of-Sektion am Seitenende (nur UI)

Neue Abschluss-Kachel „Wie dieses Dashboard entsteht" (Farbblock-Band in der
Gastgeber-Triade Rot/Grün/Blau): drei kurze Absätze zu Problem (exakter
Min-Cost-Solver, cap-Kapazität), Zahlen-Disziplin (eine kanonische Berechnung,
Build-Skript + JSON-Payload, ESPN/FBref-Verifikation) und Look (Broadcast-Paket,
Gold nur Trophäe, reduced-motion). Keine Kennzahlen im Text hartkodiert
(nur Turnier-Konstanten 48/16/72); Audit + `pytest` 28/28 grün.

## 2026-07-11 (3) — Polish-Pass: Zentrierung, Labels, Bündigkeit (nur UI)

Browser-Audit (chrome-devtools, nachgemessen) und Fixes in `dashboard/build_wc_dashboard.py`:

- **Pokal exakt zentriert**: Score-Pill als Grid (1fr/auto/1fr, Seiten-Wrapper `.bside`) —
  Emblem unabhängig von den Textbreiten OPT/FIFA mittig (vorher 3 px versetzt); Uhr-Gruppe
  (−22 % + Δ-Baseline-Chip) absolut rechts statt im zentrierten Block (vorher schob sie den
  Pokal 99 px aus der Kachelmitte). Fallback < 1080 px: Uhr-Zeile zentriert unter der Pill.
- **Differenz-Chip gestapelt**: `.poss .c` auf `flex-direction:column` — „Δ12 %" über
  „Differenz" (das `display:block` der Cap wirkte im Flex-Row-Kontext nicht).
- **Karten-Labels kollisionsfrei**: `fixLabels()`-Resolver (links/oberhalb ausweichen,
  Label-Paar-Entzerrung); Audit-Befunde NYNJ×PHL, NYNJ→BOS, PHL→NYNJ, VAN→SEA behoben,
  Nachmessung leer.
- **Spalten bündig**: Tabellen-Box füllt die rechte Grid-Zelle absolut (`.tblbox`) —
  Unterkante exakt auf Höhe von KPIs+Karte+Legende (vorher 380 vs ~460 px).
- **Emblem-Ziffern sichtbar**: weißer Chip hinter dem Emblem in Vorhang + Topbar
  (Lineup-Lower-Third-Beleg); im Score-Bug bleibt es schwarz (ENG–CRO-Beleg).
- Favicon (Emblem-Data-URI), sticky `th` mit z-index, Momentum-Ticks 8→9 px.

**Verifiziert:** Emblem-Offset 0/0 px, Label-Kollisionen leer, Spalten-Unterkanten identisch
(nachgemessen); `pytest` 28/28; Payload == compare_vs_fifa (187.270/239.858/−21,9 %); kein Gold.

## 2026-07-11 (2) — Kachel-Rahmen: Farbblock-Bänder statt uniformem Gradient-Trim (nur UI)

Auf Auftraggeber-Referenz (Screenshot der früheren Dashboard-Version) die Umrandungen
der Kacheln umgestellt: gebogene, mehrfarbige **Titel-Bänder** (SVG-Kurvenschnitte, je
Kachel eigene Farbtriade — Basislager Gelb→Grün→Cyan, Reise-Anteil Lavendel→Blau→Lime,
Einsparung Cyan→Violett→Pink, Pareto Orange→Rot→Lavendel) plus 5-px-Farbkanten an
Seiten/unten; Hero-Modul (Score-Bug) mit dünner blauer Umrandung. Karten-Camps jetzt
mint (wie Referenz), Team-Highlight teal. Gold-Regel und Mint-Wertboxen unverändert;
`pytest` 28/28 grün, Headline weiter == compare_vs_fifa (187.270 / 239.858 / −21,9 %).
Doku: Nachtrag in `docs/DESIGN_FIFA2026_MOTION.md` §7.

## 2026-07-11 — Gold-Korrektur: Modul-/Header-Stil nach echten Broadcast-Screenshots (nur UI, Inhalt unverändert)

Anhand von 7 Original-Screenshots aus dem laufenden 2026-World-Feed („boardcast wm.zip":
Score-Bugs, POSSESSION/MATCH-MOMENTUM-Module, ONSIDE-Banner, Lineup-Lower-Third) wurde
der Kachel-Stil in `dashboard/build_wc_dashboard.py` korrigiert — Befund: Gold ist im
echten Broadcast keine Dekorfarbe, nur die Trophäe trägt Gold.

- **Regel umgesetzt: Gold ausschließlich Emblem/Trophäe.** Alle Gold-Füllungen entfernt
  (Sektions-Banner, Panel-Kanten, Uhr-Ribbon, KPI-Kanten, Donut-Segment, Scatter-Auswahl,
  Karten-Highlight, Wipe-Band); Audit: kein `#C9A24B`/`--gold` mehr im Template.
- Module jetzt wie im TV: **schwarze Grundfläche + dünner Broadcast-Gradient-Trim**
  (Orange→Lime→Teal→Blau→Violett) als Outline; die Offset-Hartschatten entfielen
  (im On-Air-Paket nicht belegt).
- Sektions-Header: schwarze Balken, **weiße** Anton-Versalien, zentriert; Lösungs-Label mint.
- Schlüsselzahlen (OPT/FIFA-Scores, Δ-Differenz-Chip): **Mint-Boxen mit schwarzem Text**
  wie die TV-Score-/„IN CONTEST"-Boxen; Donut auf Teal/Hellblau (TV-Possession-Donut).
- Wipe beim Lösungswechsel: schwarzes Band mit Gradient-Kanten + weißem Text (ONSIDE-Zitat).
- Doku: `docs/DESIGN_FIFA2026_MOTION.md` §7 (Revision mit Screenshot-Belegen).

**Verifiziert:** keine hartkodierten Kennzahlen; Payload == `tools/compare_vs_fifa`
(187.270 / 239.858 / −21,9 %); `pytest` 28/28 grün; Screenshots aller Zustände geprüft.

## 2026-07-10 — Dashboard-Redesign im FIFA-World-Cup-26-Broadcast-Look (nur UI/Motion, Inhalt unverändert)

`dashboard/build_wc_dashboard.py` (Template-Teil) komplett überarbeitet; Datenlogik,
Pipeline und alle Kennzahlen unangetastet. Grundlage: Recherche des echten
2026er-Broadcast-Pakets in `docs/DESIGN_FIFA2026_MOTION.md` (neu, mit Quellen).

**Look (nach dem echten 2026-World-Feed):**
- Score-Bug in 3 Ebenen wie on-air: Kontext-Strip → dunkle Pill mit Teal-Rahmen um die
  Werte, Kit-Dots und offiziellem „26"-Emblem als Mittelstück → weiße Uhr-Pill am
  Gold-Ribbon; Δ-Baseline als roter Dock-Chip (Nachspielzeit-Zitat).
- Sektionstitel als Gold-Banner; Cards flach mit bunten Offset-Hartschatten
  (Coral/Teal/Lila/Lime/Gold — Signatur des 26er-Looks); keine Verläufe (Original ist flach).
- Typo: Anton (freie Entsprechung des proprietären FWC-26-Fonts) + Oswald + Noto Sans
  (FIFAs echtes On-Air-Pairing); Fredoka und Mint-Akzent entfernt.
- Offizielles Emblem (dashboard/assets/fifa26_emblem.png, neu) wird beim Build als
  Data-URI eingebettet; CSS-„26" nur noch als Fallback. Footer-Disclaimer erweitert
  (inoffizielles Fan-/Portfolio-Projekt, Marken bei der FIFA).

**Motion (nur transform/opacity, prefers-reduced-motion → statisch, Timing-Skala als
CSS-Custom-Properties):**
- Intro: Center-Split-Vorhang mit Emblem, Sektionen staffeln danach (IntersectionObserver).
- Gold-Wipe beim Lösungswechsel (Replay-Wipe-Zitat), Re-Render unter voller Abdeckung.
- Count-ups für Headline/KPIs/Prozente (mit Timeout-Fallback für Hintergrund-Tabs),
  Chart.js-Draw-in mit per-Balken-Stagger, Karten-Camps poppen gestaffelt.
- Neu: Klick auf eine Team-Zeile hebt Camp + dessen 3 Spielorte auf der Karte hervor
  (Gold-Linien/-Ringe; dafür `team_venues` als zusätzliches Payload-Feld — abgeleitet
  aus dem bestehenden Spielplan-Loader, keine neue Kennzahl).

**Verifiziert:** Template enthält keine hartkodierten Kennzahlen; Payload-Headline ==
`tools/compare_vs_fifa` (187.270 / 239.858 / −21,9 %); `pytest` 28/28 grün;
reduced-motion geprüft; Performance-Trace CLS 0,01, keine Layout-Animationen.
