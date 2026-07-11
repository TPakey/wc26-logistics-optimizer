# Claude-Code-Auftrag: Dashboard-Redesign im FIFA-World-Cup-2026-Broadcast-Look

> **So benutzt du diese Datei:** Öffne das Projekt `FIFA World Cup Logistics Optimizer`
> in Claude Code und gib ihm diese Datei als Auftrag („Lies `CLAUDE_CODE_BRIEF_dashboard_redesign.md`
> und arbeite sie vollständig ab"). Sie ist bewusst ausführlich — sie enthält den Auftrag,
> die Recherche-Anweisung, die harten Leitplanken und die Abnahmekriterien.

---

## 0. Auftrag in einem Satz

Überarbeite das bestehende Dashboard (`dashboard/wc_dashboard.html`, erzeugt von
`dashboard/build_wc_dashboard.py`) zu einer **TV-tauglichen, animierten Broadcast-Oberfläche
im echten Look der FIFA World Cup 2026** — mit Reveal-/Öffnungs-Animationen (u. a. „aus der
Mitte auseinander"), sauberem Motion-Design und On-Brand-Typo/Farben — **ohne die inhaltlichen
Zahlen, die Datenpipeline oder die Ehrlichkeits-Prinzipien des Projekts anzutasten.**

---

## 1. Projektkontext (lies das zuerst, sonst brichst du etwas)

Dieses Repo optimiert die Basislager-Zuordnung der WM-2026-Gruppenphase. Das **eigentliche
Prinzip des Projekts ist Ehrlichkeit der Zahlen** — es gibt genau **eine kanonische Wahrheit**,
die überall konsistent auftaucht (Dashboard, `tools/compare_vs_fifa`, README, Tests):

- Headline: **187.270 km** optimiert vs. **239.858 km** reale FIFA-Camps → **−22 %** (exakt −21,9 %).
- Harte Kapazität **cap=3**, exakter Transport-Solver (`src/wc/exact.py`), deterministisch.
- 72/72 Spielorte gegen zwei unabhängige Quellen (ESPN + FBref) verifiziert.

Diese Zahlen kommen **datengetrieben** aus `src/wc/canonical.py` / `CANON` und den
JSON-Dateien in `data/` bzw. `output/wc/pareto.json` — sie sind **nirgends im HTML
hartkodiert** und dürfen es auch nach deinem Umbau nicht sein.

**Wichtige Docs vorab lesen:** `README.md` (Abschnitt *Status*), `docs/HANDOVER_WC_PORT.md`,
`docs/REMEDIATION_2026-06-26.md`. Sie erklären, warum die Zahlen so sind, wie sie sind.

**Aktueller Stack des Dashboards** (behalten, nur erweitern):
- Standalone-HTML, erzeugt von `dashboard/build_wc_dashboard.py` (Python injiziert die Daten als JSON-Payload).
- **Chart.js 4.4.1** (CDN) + **Google Fonts** (CDN): **Oswald** (kondensiert, Versal — Titel/Werte),
  **Fredoka** (nur fürs „26"-Badge), **Noto Sans** (Kleintext).
- Farbsystem **aktuell**: schwarzer Körper, schwarz/weiß + ein Mint-Akzent `#5FE3CC`.
  **Das ist NICHT sakrosankt** — siehe Leitprinzip unten: Mint ist keine Vorgabe, das
  Farbsystem soll dem echten 2026-Brand folgen (siehe Abschnitt 6).
- Aktuell ein CSS-„26"-Badge; das **offizielle Emblem darf jetzt verwendet werden** (siehe Leitplanke 3).

> **Leitprinzip (ausdrücklicher Wunsch des Auftraggebers): „Good artists copy, great
> artists steal."** Das Dashboard soll **so nah wie möglich am echten FIFA-World-Cup-2026-
> Original** sein — Farben, Typo-Charakter, Formsprache, Motion. Es gibt **keine** heilige
> Mint-Signatur und keine Verpflichtung, das alte flache Farbschema zu erhalten. Wenn das
> Original Verläufe, andere Akzentfarben, andere Formen nutzt, dann bilde **die** nach (im
> Rahmen der Marken-Leitplanke). Orientiere dich an der Wahrheit des Originals, nicht am
> bisherigen Stand.

---

## 2. Ablauf — in dieser Reihenfolge

### Phase A — Recherche: echtes FIFA-World-Cup-2026-Broadcast-/Motion-Design
Du hast Web-/Browser-Tools. Nutze sie aktiv. Ziel: **verstehen, wie das aktuelle Turnier
visuell und in Bewegung aussieht**, und daraus ein Motion-Vokabular ableiten.

1. **Verifiziere zuerst die Aktualität.** Es geht um die **FIFA World Cup 2026** (Gastgeber
   **Kanada · Mexiko · USA**, 48 Teams, 11. Juni – 19. Juli 2026). **Nicht** 2018/2022, nicht
   Katar, nicht Russland. Prüfe bei jeder Quelle Jahr/Ausgabe, bevor du sie als Referenz nimmst.
2. **Sammle die echte Brand-/Broadcast-Sprache 2026:** offizielle FIFA-Kanäle
   (fifa.com/…/canadamexicousa2026), das offizielle Turnier-Branding/„Brand Toolkit",
   Broadcast-Grafikpaket, Sender-Intros/Bumpers, Lower-Thirds, Score-Bug, Aufstellungsgrafiken,
   Übergänge/Wipes. Achte besonders auf **Bewegungsmuster**: Wie öffnen/schließen sich Elemente?
   Reveal aus der Mitte? Horizontale Wipes? Staggered Cards? Zahlen-Count-ups? Easing (eher
   snappy/ease-out, kurze Dauer)? Welche Timings/Rhythmen?
3. **Extrahiere konkret** und halte es fest in einer neuen Datei
   **`docs/DESIGN_FIFA2026_MOTION.md`** (mit Quellen-URLs + Abrufdatum):
   - Farbpalette (Hex), Typo-Charakter, Formsprache (Kanten, Radien, Chips/Ringe).
   - 6–10 benannte Motion-Patterns mit Dauer/Easing (z. B. „Center-Split-Reveal 450 ms ease-out",
     „Card-Stagger 60 ms Versatz", „Value-Count-up 800 ms").
   - Screenshots/Notizen, woher jedes Pattern stammt.
   - Notiere, welche **Original-Assets** (Emblem, Maskottchen, Wortmarke, Fonts) du direkt
     übernimmst und woher — ihre Verwendung ist hier erlaubt (siehe Leitplanke 3).

### Phase B — Design-Konzept ableiten
Aus der Recherche ein knappes Konzept (kann ans Ende von `docs/DESIGN_FIFA2026_MOTION.md`):
Wie übertrage ich die echten Patterns auf **unsere** Sektionen (Headline-Anchor, Städtekarte,
Basislager-Cards, Pareto/Alternativen, KPIs, Tabellen)? Ziel ist **maximale Treue zum Original** —
übernimm Palette, Formsprache und Motion des echten 2026-Brands. Mint ist optional, nicht Pflicht.

### Phase C — Umsetzung
Bau die Animationen und das UI-Refinement in `dashboard/build_wc_dashboard.py` ein (das ist
die Quelle — **nicht** die generierte HTML direkt editieren; die wird überschrieben). Danach neu
generieren. Details siehe Abschnitt 4 (Wunschliste) und 5 (Technik).

### Phase D — Verifikation
Selbstcheck nach Abschnitt 7 durchlaufen, Screenshots ziehen, Zahlen gegen `compare_vs_fifa`
und `pytest` gegenprüfen. Erst dann „fertig" melden.

---

## 3. Harte Leitplanken (nicht verhandelbar)

1. **Zahlen sind tabu.** Du machst **UI/Motion**, nicht Inhalt. Keine Kennzahl im HTML
   hartkodieren, keine Werte „schöner" machen. Alle Zahlen müssen weiterhin aus
   `canonical_solution`/`CANON` und den `data/`-/`output/`-JSONs stammen. Nach dem Umbau muss
   gelten: **Dashboard-Headline == `python -m tools.compare_vs_fifa`** (187.270 / 239.858 / −21,9 %).
2. **Datengetrieben bleiben.** Der Build-Weg `build_wc_dashboard.py → wc_dashboard.html` bleibt.
   Wenn du refaktorierst, injiziere Daten weiter als JSON-Payload; keine statische Kopie mit
   eingefrorenen Zahlen.
3. **Original-Assets: erlaubt (Entscheidung des Auftraggebers).** Dies ist ein **privates
   Portfolio-Projekt**; der Auftraggeber gestattet ausdrücklich die Verwendung der echten
   FIFA-World-Cup-2026-Assets — offizielles „26"-Emblem, Maskottchen, Wortmarke und die
   Original-Fonts — für **maximale Nähe zum Original**. Praktische Hinweise (keine Einschränkung):
   - Setze einen **dezenten Footer-Hinweis**: inoffizielles, nicht mit der FIFA affiliiertes
     Fan-/Portfolio-Projekt, alle Marken gehören ihren Inhabern.
   - Falls ein **Original-Font technisch nicht frei beschaffbar** ist (Lizenz/Embedding), nimm
     die **nächstliegende freie Entsprechung** statt zu blockieren — das Ergebnis darf nicht an
     einem nicht ladbaren Font scheitern.
4. **Performance & Zugänglichkeit.** Animationen 60 fps, nur GPU-freundlich (`transform`,
   `opacity`), kein Layout-Thrashing. **`prefers-reduced-motion: reduce` respektieren** (dann
   Animationen aus/stark reduziert). Dashboard muss ohne Netz (außer den zwei bestehenden CDNs)
   in Chrome/Safari/Firefox laufen.
5. **Kein Framework-Wildwuchs.** Vanilla JS + CSS-Animationen / Web Animations API bevorzugt.
   Chart.js darf für Chart-Draw-on-Animationen genutzt werden. Eine kleine, klar begründete
   Motion-Hilfsbibliothek ist erlaubt, wenn sie per CDN kommt und den 60-fps-/Reduced-Motion-
   Anspruch nicht bricht — aber im Zweifel ohne.
6. **Nichts anderes zerschießen.** `pytest` muss danach weiter **grün** sein (28 Tests). Andere
   Dashboards im `dashboard/`-Ordner nicht kaputtmachen.

---

## 4. Animations-/UI-Wunschliste (das ist der „Vollgas"-Teil)

Setze so viel davon um, wie sauber möglich — orientiert an den echten 2026-Patterns aus Phase A:

- **Intro-Reveal beim Laden:** die Kern-Headline (−22 %, 187.270 km) fährt broadcast-mäßig auf;
  das Layout „öffnet sich **aus der Mitte auseinander**" (Center-Split), Sektionen staffeln nach.
- **Cards/Panels** öffnen mit kurzem Scale/Clip-Reveal + Stagger; beim Filtern (Profil-Wechsel)
  eleganter Re-Layout-Übergang statt hartem Neuzeichnen.
- **Zahlen-Count-up** für KPIs/Headline (respektiert reduced-motion → dann Endwert direkt).
- **Charts zeichnen sich ein** (Chart.js-Animationen an, sinnvolle Dauer/Easing).
- **Städtekarte (NA-Silhouette):** Camps „poppen" nacheinander rein; Hover/Fokus mit weichem
  Broadcast-Highlight; ausgewähltes Team hebt seine 3 Spielorte hervor.
- **Transitions** im FIFA-Stil (kurze Wipes/Reveals) zwischen Ansichten/Tabs.
- **Micro-Interactions:** Hover-States, Fokus-Ringe, aktive Selektionen — snappy, nicht verspielt.
- **Sound: nein** (kein Audio).

Motion-Prinzipien: kurz & snappy (meist 200–500 ms), ease-out-lastig, konsistente Timing-Skala,
ein gemeinsames Easing-Set. Lieber wenige, exzellent getimte Animationen als viele hektische.

---

## 5. Technische Rahmenbedingungen

- **Quelle bearbeiten:** `dashboard/build_wc_dashboard.py` (≈414 Zeilen; enthält HTML/CSS/JS als
  Strings + JSON-Payload-Injection). **Neu generieren** mit den Startbefehlen unten.
- **Beibehalten:** Chart.js 4.4.1, den Footer-Hinweis, die datengetriebene Payload-Injection.
  **NICHT beibehalten müssen:** Farbpalette, Fonts, das CSS-„26"-Badge — richte Farben, Schriften
  und Emblem am echten 2026-Brand aus (Original-Assets erlaubt, siehe Leitplanke 3; freie
  Entsprechung nur als Fallback, wenn ein Original-Font nicht ladbar ist). Mint ist kein Muss.
- **CSS sauber halten:** Timing/Easing/Farben als CSS-Custom-Properties zentralisieren, damit die
  Motion-Sprache konsistent und wartbar ist.
- **Keine `localStorage`-Abhängigkeit** für Korrektheit (nur optional für Merken von Filter-Auswahl).

---

## 6. Farb-/Stil-Vorgabe: so nah am Original wie möglich

Es gibt **keine** Design-Entscheidung mehr offen zu halten — die Vorgabe ist eindeutig:
**maximale Treue zum echten FIFA-World-Cup-2026-Brand.** Die frühere „keine Verläufe"-Regel
und der Mint-Akzent sind **aufgehoben**. Nutze die echten Verläufe, Akzentfarben, Formen und
Fonts (bzw. die nächstliegenden freien Entsprechungen) des Originals. „Good artists copy, great
artists steal" — kopiere die Broadcast-Sprache so präzise wie möglich. Original-Assets (Emblem,
Wortmarke, Fonts) dürfen direkt verwendet werden (Leitplanke 3), inkl. dezentem Footer-Hinweis
„inoffizielles Fan-/Portfolio-Projekt". Halte in `docs/DESIGN_FIFA2026_MOTION.md` die konkrete
Palette/Typo fest, die du aus dem Original übernommen hast.

---

## 7. Selbst-Check vor „fertig" (Definition of Done)

- [ ] `docs/DESIGN_FIFA2026_MOTION.md` existiert, mit Quellen (URLs + Datum) und dem Nachweis,
      dass die Referenzen die **2026er**-Ausgabe sind (nicht 2018/2022).
- [ ] `python -m src.wc.main --pareto` **und** `python dashboard/build_wc_dashboard.py` laufen
      fehlerfrei; `dashboard/wc_dashboard.html` ist neu erzeugt.
- [ ] **Zahlen-Konsistenz:** Dashboard-Headline == `python -m tools.compare_vs_fifa`
      (187.270 km / 239.858 km / −21,9 %). Keine hartkodierten Werte im HTML/Payload.
- [ ] `pytest` ist grün (28 Tests).
- [ ] Screenshots des neuen Dashboards gezogen und angesehen (Intro-Reveal, Cards, Karte, Charts);
      visuell gegen die 2026-Referenzen plausibel.
- [ ] `prefers-reduced-motion: reduce` getestet → Animationen reduziert/aus, Inhalt vollständig.
- [ ] 60-fps-Check (keine ruckelnden Layout-Animationen; nur transform/opacity).
- [ ] In Chrome + einem zweiten Browser (Safari/Firefox) geöffnet, kein Layout-Bruch.
- [ ] Footer-Hinweis „inoffizielles Fan-/Portfolio-Projekt, nicht mit der FIFA affiliiert" vorhanden
      (Original-Assets sind laut Auftraggeber erlaubt); kein Font bricht das Laden.
- [ ] Kurze `CHANGELOG`-Notiz/Commit-Message, was am UI geändert wurde (Inhalt unverändert).

---

## 8. Startbefehle

```bash
# Daten frisch erzeugen (Pareto-Input fürs Dashboard):
python -m src.wc.main --pareto --iterations 8000 --n-interior 8

# Dashboard neu bauen:
python dashboard/build_wc_dashboard.py     # -> dashboard/wc_dashboard.html

# Zahlen-Gegenprobe (muss zur Dashboard-Headline passen):
python -m tools.compare_vs_fifa

# Regression:
pytest -q
```

---

**Kurzfassung für dich, Claude Code:** Erst die echte FIFA-2026-Broadcast-Sprache recherchieren und
dokumentieren, dann das Dashboard zu einer animierten TV-Oberfläche ausbauen — mutig beim Motion/
Design, kompromisslos vorsichtig bei den Zahlen und der datengetriebenen Pipeline. Gib beim Look
Vollgas, fass die Wahrheit nicht an.

---

## 9. Revision 1 — Feedback nach dem ersten Durchlauf (Jonas)

**Gesamtrichtung stimmt, behalten.** Ein konkreter Punkt muss neu: **die goldgefüllten
Section-Header-Kacheln und die Gold-Panel-Rahmen** (aktuell z. B. „REISE-ANTEIL",
„EINSPARUNG JE TEAM", „PARETO-FRONT" als vollflächig goldene Balken, plus goldene Card-Rahmen).
Das ist **nicht** die Broadcast-Sprache und gefällt nicht. Die frühere Lösung (schwarze Flächen
+ Teal-Akzent, kein Gold) war hier besser — dahin zurück, **aber** aufgewertet mit dem echten
TV-Stat-Look.

**Regel Gold:** Wie im echten FIFA-Broadcast ist **Gold nur für Trophäe/Emblem** reserviert —
**nie** als Füllfarbe für Section-Header, Stat-Kacheln oder Panel-Rahmen. Entferne die Gold-Fills
und Gold-Frames.

**Auftrag:** Sieh dir die **Stat-Darstellung im echten WC-2026-Broadcast noch einmal an**
(Web/Browser) und bau die Section-Header und Stat-Kacheln danach neu. Jonas hat als Referenz
Broadcast-Stills geliefert; recherchiere diese Modul-Typen und bilde ihr visuelles Vokabular nach:

- **Score-Bug / Scoreboard** (z. B. UZB–COL, ENG–CRO): schwarzer abgerundeter Balken, weiße
  Team-Kürzel in Versalien, **Score-Ziffern in Teal/Mint-Boxen**, „26"-Emblem mittig, Timer in
  weißer abgerundeter Box rechts.
- **„POSSESSION CONTROL"**: schwarzer Balken mit **dünnem mehrfarbigem Gradient-Rand**
  (Orange→Lime→Teal→Blau→Violett), außen weiße %-Pills, **mittig eine Teal-Box für den
  Schlüsselwert** („IN CONTEST").
- **„MATCH MOMENTUM"**: Titelbalken mit demselben Gradient-Trim, schwarze Chartfläche darunter.
- **„ONSIDE"-Banner**: schwarze Pille mit **dünnem mehrfarbigem Gradient-Outline**, weißer
  Versaltext, zentriert.
- **Lineup-Lower-Third** (England): schwarzer Header mit Gradient-Trim, **Teal-Akzente für die
  Rückennummern**, Formations-Pitch links.

**Das visuelle Vokabular, das du übernimmst (statt Gold-Kacheln):**
- Grundfläche der Module/Kacheln: **schwarz**.
- Dekor: der **bunte Broadcast-Gradient nur als dünne Kante/Leiste/Outline**, nicht als Vollfläche.
- Titel/Header: **weiß, fett, Versal**.
- Schlüsselzahlen/aktive Werte: **Teal/Mint-Akzentbox** (genau wie die Score- und „IN CONTEST"-
  Boxen im TV). → Hinweis: Teal/Mint ist hier **korrekt und authentisch**; die frühere
  „Mint kein Muss"-Notiz galt der willkürlichen Signatur, nicht diesem echten Broadcast-Element.
- **Gold: nur Emblem/Trophäe.**

**Konkret auf unsere Sektionen anwenden:** „REISE-ANTEIL · OPTIMIERT VS FIFA", „EINSPARUNG JE
TEAM", „PARETO-FRONT" → schwarze Header-Balken mit dünnem Gradient-Trim + weißem Versaltext
(kein Gold-Fill). Panel-Rahmen: kein Gold — dünner dunkler Rahmen bzw. dezenter Gradient-Trim wie
die TV-Module. Der große Headline-Block (OPT 187 / FIFA 240 / −22 %) darf kräftig bleiben, aber
ebenfalls ohne goldene Kachel-Optik.

Dokumentiere die überarbeiteten Kachel-/Header-Styles in `docs/DESIGN_FIFA2026_MOTION.md`.
Leitplanken aus Abschnitt 3 gelten unverändert (Zahlen/Pipeline unangetastet, `pytest` grün,
danach neu generieren und Screenshots prüfen).
