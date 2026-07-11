# FIFA World Cup 26 — Broadcast-Design & Motion-Vokabular

Recherche-Datum: **2026-07-10** (Turnier läuft, Viertelfinal-Phase). Alle Quellen
beziehen sich verifiziert auf die **Ausgabe 2026** (Kanada · Mexiko · USA, 48 Teams,
11. Juni – 19. Juli 2026; Brand-Launch „WE ARE 26" am 17. Mai 2023 in Los Angeles) —
nicht Katar 2022, nicht Russland 2018.

Dieses Dokument ist die Grundlage für das Redesign von `dashboard/wc_dashboard.html`
(Quelle: `dashboard/build_wc_dashboard.py`). Teil 1–4: Recherche. Teil 5: Übertragungs-
Konzept auf unsere Sektionen. Teil 6: konkret übernommene Palette/Typo/Assets.

---

## 1. Offizielle Brand-Identität („WE ARE 26")

### 1.1 Emblem
- Fotorealistische **Gold-Trophäe vor gestapelter Ziffer „26"** — erstes WM-Emblem
  überhaupt mit echtem Trophäen-Foto als Hauptmotiv, erstes seit 1990 ohne die Worte
  „World Cup". Quellen: footylogos.com/logos/fifa-world-cup-2026 ·
  underconsideration.com/brandnew/archives/fifa_world_cup_26_brand_manual.php ·
  transformmagazine.net „The Verdict: FIFA World Cup 2026 identity" (alle abgerufen 2026-07-10).
- Die „26" ist aus **48 modularen Quadraten und Viertelkreisen** konstruiert (48 Nationen,
  Pitch-Kanten, Ball-Kurve). Quellen: jukeboxprint.com/blog/design-identity-2026-fifa-world-cup ·
  graphixpyramids.substack.com/p/the-branding-elements-behind-fifa (2026-07-10).
- **Ziffern als Fenster („window device")**: In Motion höhlen sich die flachen Ziffern aus
  und werden zu Masken, in denen Stadt-/Crowd-Footage läuft; Mastermarke = „quiet canvas",
  16 Host-City-„Child"-Toolkits. Quelle: studio-thirtyfour.com/insights/how-fifas-2026-world-cup-branding-strategy-pulled-off-the-impossible (2026-07-10).
- Agentur: laut Fachpresse **Public Address** (FIFA-Bestätigung fehlt; Konfidenz: mittel).

### 1.2 Farben
**Es existiert keine öffentlich publizierte offizielle Hex-Palette** (Brand-Manual hinter
Brand-New-Paywall, Stand 2026-07-07). Dokumentierte Struktur:

| Ebene | Farben | Quelle (2026-07-10) |
|---|---|---|
| Kern-Emblem | Schwarz, Weiß, Trophäen-Gold — bewusst „placeless" | jukeboxprint.com · panamericanworld.com/en/magazine/sports/branding-2026-fifa-world-cup/ |
| Gastgeber | Kanada = 3 Rottöne · Mexiko = 3 Grüntöne · USA = 3 Blautöne | graphixpyramids.substack.com · panamericanworld.com |
| 16 Host-Cities | je eigene „26"-Einfärbung (LA Wellen, SEA Pazifik-Grün/Blau, VAN Orca …) | news.sportslogos.net/2023/05/19/fifa-host-cities-roll-out-specific-branding-for-2026-world-cup/soccer/ |
| Broadcast-Akzente (on-air 2026) | Coral, Türkis, Lila, Lime als **Offset-Schlagschatten**; Teal-Rahmen um Score-Ziffern; Gold-Ribbon/Banner; roter Nachspielzeit-Chip | footyheadlines.com/2026/04/new-2026-world-cup-tv-scoreboard.html · colorwaysports.com/stories/world-cup-2026-scorebug-review |

**Verläufe werden als Grafik-Device praktisch nicht genutzt** — das System ist flach/modular
(flat UI-Scorebug, harte Offset-Schatten statt weicher Verläufe); „Verlauf" gibt es nur als
fotografisch-metallisches Gold der Trophäe (Replay-Wipes). Quellen: footyheadlines.com (Scorebug
+ Replay-Animationen) · transformmagazine.net.

Abgeleitete Hex-Werte (**inferred** aus On-Air-Beschreibungen/Screens — nicht offiziell):
Gold `#C9A24B` · Near-Black `#101014` · Teal `#00B2A9` · Coral `#FF6355` · Lila `#7B4FE0` ·
Lime `#B5E655` · Rot-Chip `#E5352B` · Kanada-Rot `#E5352B` · Mexiko-Grün `#006847` ·
USA-Blau `#0A3161`.

### 1.3 Typografie
- Custom-Font **„FWC 26"** (Pangram Pangram, Montreal; bestätigt via Mat Desjardins) —
  ultra-kondensierte geometrische Black-Sans, von FIFA fast ausschließlich in VERSALIEN
  genutzt. Proprietär, nicht frei beschaffbar (FIFA-Schutzrechte). Quellen:
  pimpmytype.com/fifa-2026-font/ · whatfontis.com/blog/fwc-2026-the-font-behind-the-biggest-world-cup-ever/ ·
  dafont.com/forum/read/594638 (2026-07-10).
- **Sekundär-/Datenschrift on-air: Noto Sans** — FIFA selbst paart FWC 26 mit Noto Sans für
  Uhr/Statistiken (pimpmytype.com). Noto Sans ist frei (Google Fonts).
- Freie Entsprechung für FWC 26 (**inferred**, keine Quelle benennt eine): **Anton**
  (einschnittige Ultra-Condensed-Black — nächstliegend), Ergänzung **Oswald** für kondensierte
  Zwischengewichte (Anton hat nur ein Gewicht).

## 2. Broadcast-Grafikpaket 2026 (World Feed)

- Produktion: FIFA + **HBS**, zentral aus dem IBC Dallas (sportsvideo.org 2026-06-12 ·
  redsharknews.com · tvbeurope.com).
- **Offizielles Packaging (Opens, Replay-Wipes, Stings, City-Locators): Ramon + Pedro,
  Lausanne** — Konzept „Unifying Globe"; Replay-Wipes aus FIFA-Wortmarke + Trophäe.
  Quelle: ramonandpedro.com/works/fifa-world-cup-2026 (verifiziert 2026er-Case, 2026-07-10).
- **Scorebug** (Debüt 12. Juni 2026, Estadio Azteca; Motion laut Fachpresse Nervakez Motion,
  Konfidenz mittel), per colorwaysports.com · footyheadlines.com · stadiounited.com:
  - **Drei Ebenen**: (1) Kontext-Strip „FIFA WORLD CUP 2026™ – GROUP A", (2) dunkle Pill:
    Flagge + 3-Letter-Code + Score je Seite, **Trophäen-„26"-Emblem als Mittelstück**,
    (3) Uhr auf **separater weißer Pill, verbunden über ein Gold-Ribbon**.
  - Farben: Near-Black-Pill, weiße Typo, **dünne Teal-Rahmen um die Score-Ziffern**,
    Gold-Akzente; flat UI, kein Gloss/3D.
  - **Kit-Dots** neben den Flaggen (Trikotfarben-Indikator) — vielbeachtetes Detail.
  - State-Varianten: roter „+4"-Chip dockt an die Uhr-Pill; goldenes Banner
    „DOWN TO 10 PLAYERS" klappt unter dem Bug aus.
- Replay/VAR: **goldene 3D-Wipes** (FIFA-Lettern + Trophäe fegen durchs Bild), goldene
  „VAR"-Monitor-Animation (footyheadlines.com/8027658726/2026-world-cup-replay-animations-revealed.html).
- Offizielle Lineup-Animation: youtube.com/watch?v=pApQ5LSgJ7U (kaskadierende Reihen).
- US-Pakete als Kontext: FOX „Fanthem" (Drive Studio, Chant-Typo-Wände, Schal-Wipes;
  stashmedia.tv · newscaststudio.com 2026-06-23) · Telemundo (GameDay Creative; sportsvideo.org 2026-07-07).

## 3. Motion-Patterns (benannt; Timings **inferred**, keine Quelle publiziert Spezifikationen)

| # | Pattern | Verhalten (dokumentiert) | Timing/Easing (inferred) | Herkunft |
|---|---|---|---|---|
| 1 | **26-Window-Fill** | Emblem-Ziffern werden Masken für Footage | Cuts ~250–350 ms, Hold am Ende | studio-thirtyfour.com |
| 2 | **Offset-Shadow-Pop** | Element landet, bunter Offset-Schatten staffelt dahinter aus | ~60–80 ms/Ebene, ease-out | footyheadlines.com (Scorebug) |
| 3 | **Chip-Dock** | „+4"-Nachspielzeit-Chip dockt an die Uhr-Pill | ~300 ms ease-out | colorwaysports.com |
| 4 | **Banner-Drop** | Gold-Banner klappt unter dem Bug aus | ~450 ms ease-out | colorwaysports.com |
| 5 | **Score-Digit-Swap** | Ziffernwechsel im Teal-Rahmen | ~250 ms ease-in-out | colorwaysports.com |
| 6 | **Gold-Replay-Wipe** | Gold-Lettern/Trophäe fegen als Übergang durchs Bild | ~800–1000 ms, gespiegelt raus | footyheadlines.com · ramonandpedro.com |
| 7 | **VAR-Sting** | goldener Rahmen skaliert center-screen auf („Monitor an") | ~600 ms mit Overshoot | footyheadlines.com |
| 8 | **Lineup-Stagger** | Reihen/Cards kaskadieren ein | ~60 ms Versatz, je ~350 ms ease-out | YouTube-Lineup-Animation |
| 9 | **Kit-Dot-Change** | Indikator-Dot crossfaded | ~150 ms linear | stadiounited.com |
| 10 | **Value-Count-up** | Zahlen zählen hoch (Standard-Broadcast-Konvention) | ~800 ms ease-out | Konvention, inferred |

Hinweis: **Center-Splits sind für den World Feed nicht dokumentiert** — das verifizierte
Übergangs-Vokabular sind Gold-Wipes, andockende Chips und Banner-Drops. Der gewünschte
„aus der Mitte auseinander"-Intro-Reveal (Auftrag) wird daher als Adaption umgesetzt:
Center-Split-Vorhang in Brand-Schwarz mit Emblem, der den Blick auf das Dashboard freigibt —
formal konsistent mit dem „Fenster"-Gedanken der Marke (Pattern 1).

## 4. Assets (Provenienz)

- **Offizielles „26"-Emblem** (mit Trophäe): Wikipedia/Wikimedia,
  `upload.wikimedia.org/wikipedia/en/1/17/2026_FIFA_World_Cup_emblem.svg` (SVG 1,5 MB, enthält
  eingebettete Raster → fürs Dashboard als 250-px-PNG-Render derselben Datei eingebettet,
  Base64-Data-URI, ~57 KB; abgerufen 2026-07-10). Datei liegt in `dashboard/assets/fifa26_emblem.png`,
  wird beim Build eingebettet (kein Netz-Fetch zur Laufzeit).
- Wortmarke/Varianten (Commons): „2026 FIFA World Cup logo.svg", „… emblem (without trophy).svg",
  „FIFA World Cup 2026 (Wordmark).svg" — nicht eingebettet, Titelzeile wird typografisch gesetzt.
- Maskottchen **Maple (Elch/CAN), Zayu (Jaguar/MEX), Clutch (Adler/USA)** —
  fifa.com/…/mascots · en.wikipedia.org/wiki/Maple,_Zayu_and_Clutch. Bewusst **nicht** eingebettet
  (nur als schwere Fotos/JPEGs verfügbar, kein grafischer Mehrwert fürs Daten-Dashboard).
- Fonts: FWC 26 nicht frei beschaffbar → per Leitplanke 3 freie Entsprechung:
  **Anton + Oswald + Noto Sans** (Google Fonts CDN, wie bisher ein Font-CDN).

## 5. Übertragungs-Konzept auf unsere Sektionen (Phase B)

Gemeinsame Sprache: Near-Black-Panels mit **einem bunten Offset-Hartschatten** je Card
(Rotation durch Coral/Teal/Lila/Lime — Pattern 2), **Gold-Banner als Sektionstitel**
(Pattern 4), Teal-Rahmen um Kernwerte (Pattern 5), Anton-Versalien, Noto-Sans-Daten.
Keine Verläufe (Original ist flach); Gold nur als Ribbon/Banner/Wipe.

| Sektion | Umsetzung |
|---|---|
| **Headline / Score-Bug** | Exakte Nachbildung des 3-Ebenen-Bugs: Kontext-Strip → dunkle Pill mit OPT-km ∣ **offizielles Emblem** ∣ FIFA-km (Teal-Rahmen, Count-up Pattern 10, Kit-Dots in Chart-Farben) → weiße Uhr-Pill mit −22 % am **Gold-Ribbon**; Δ-Baseline als roter Dock-Chip (Pattern 3). Breakdown (Donut) als Banner-Drop darunter (Pattern 4). |
| **Intro-Reveal** | Center-Split-Vorhang (Adaption, s. o.): Brand-Schwarz + Emblem, öffnet sich nach ±x, Sektionen staffeln danach (Pattern 8). Bei `prefers-reduced-motion`: kein Vorhang, Endzustand sofort. |
| **Reise-Anteil (Possession)** | Weiße Segment-Chips wie gehabt, aber als Scorebug-Pill-Familie; Reveal per Clip/Scale, Prozente zählen hoch. |
| **Einsparung je Team (Bars)** | Chart.js Draw-in mit per-Bar-Delay (Lineup-Stagger, Pattern 8), Teal = Ersparnis, USA-Blau = FIFA günstiger. |
| **Pareto-Front** | Punkte poppen gestaffelt (Pattern 8); Auswahl-Punkt mit Gold-Ring (VAR-Sting-Zitat, Pattern 7). |
| **Basislager (Karte + Tabelle)** | Camps poppen nacheinander (Pattern 8); Hover = weiches Broadcast-Highlight; **Team-Klick in der Tabelle hebt Camp + seine 3 Spielorte hervor** (Linien ziehen sich, Teal-Ringe — Kit-Dot-Logik Pattern 9). KPIs mit Count-up (Pattern 10). |
| **Lösungswechsel (Profil-Filter)** | **Gold-Wipe** über die Card-Fläche (Pattern 6, ~700 ms), Re-Render am Umkehrpunkt; Charts zeichnen sich neu ein. Reduced-motion: direkter Austausch. |
| **Micro-Interactions** | Hover: Offset-Schatten wächst 2 px (transform), Fokus: Teal-Ring; aktive Zeile: Gold-Kante. Snappy: 150–250 ms. |

**Timing-Skala** (CSS-Custom-Properties): `--t-fast 150ms · --t-snap 250ms · --t-med 350ms ·
--t-reveal 450ms · --t-wipe 700ms · --t-count 800ms`; Easing-Set: `--ease-out
cubic-bezier(.16,1,.3,1)` (Standard), `--ease-swift cubic-bezier(.4,0,.2,1)` (Wipes),
Stagger-Versatz 60 ms. Nur `transform`/`opacity` (+ Chart.js-interne Canvas-Animation).

## 6. Konkret übernommene Palette/Typo (Implementierungs-Referenz)

```css
--black:#101014; --white:#FFFFFF; --gold:#C9A24B;        /* Kern (inferred) */
--teal:#00B2A9; --coral:#FF6355; --purple:#7B4FE0; --lime:#B5E655;  /* Broadcast-Akzente */
--red:#E5352B;                                            /* Nachspielzeit-Chip */
--can1:#E5352B; --mex1:#006847; --usa1:#0A3161;           /* Gastgeber-Triaden (je 1. Ton) */
```

Typo: `Anton` (Titel/Codes/Werte, VERSAL) · `Oswald 500–700` (Sub-Labels, kondensiert) ·
`Noto Sans` (Daten/Fließtext — FIFAs echtes On-Air-Pairing). Chart-Duo: Teal (#00B2A9,
Optimiert) vs USA-Blau/Coral (FIFA) — „Trikot-Logik" bleibt.

Rechtliches: privates, inoffizielles Fan-/Portfolio-Projekt, nicht mit der FIFA affiliiert;
Original-Assets per ausdrücklicher Auftraggeber-Entscheidung verwendet (Leitplanke 3),
Footer-Hinweis im Dashboard; alle Marken gehören ihren Inhabern.

## 7. Revision 2026-07-11: Modul-/Header-Stil nach echten Broadcast-Screenshots

Referenzmaterial: 7 Original-Screenshots aus dem laufenden 2026-World-Feed
(Auftraggeber-Archiv „boardcast wm.zip", Aufnahmen 2026-06-26/29): England-Lineup-
Lower-Third, Score-Bugs ENG–CRO / UZB–COL / GER–PAR, POSSESSION-Stat-Panel,
„POSSESSION CONTROL"-Leiste, „MATCH MOMENTUM"-Modul, „ONSIDE"-Banner.
Sie korrigieren zwei Annahmen aus §5:

1. **Gold ist im echten Broadcast KEINE Dekorfarbe.** In allen Referenzen trägt
   ausschließlich die Trophäe im Emblem Gold — Header, Kacheln, Rahmen, Ribbons sind
   nie goldgefüllt. Die frühere Text-Recherche (§2: „Gold-Ribbon/-Banner") hält der
   Bildprüfung nicht stand. **Regel: Gold NUR für Trophäe/Emblem** — nie als Füllfarbe
   für Header, Stat-Kacheln oder Panel-Rahmen.
2. **Module = Schwarz + dünner Gradient-Trim.** Score-Bug, ONSIDE-Banner, POSSESSION
   CONTROL und MATCH MOMENTUM sind schwarze Flächen mit einer ~3-px-Kante im bunten
   Broadcast-Gradient (Orange→Lime→Teal→Blau→Violett) als Outline/Leiste — der
   Gradient erscheint nie als Vollfläche.

Daraus abgeleitetes Kachel-/Header-Vokabular (implementiert):

| Element | Umsetzung (Screenshot-Beleg) |
|---|---|
| Modul/Kachel | Schwarz `#101014`, Radius ~18 px, **Farbblock-Rahmen** (Auftraggeber-Referenz, s. u.): gebogenes mehrfarbiges Titel-Band oben + 5-px-Farbkanten an Seiten/unten; Hero ohne Band mit dünner blauer Umrandung |
| Sektions-Header | Gebogenes Farbblock-Band (SVG, je Kachel eigene Farbtriade + Kurvenschnitte, z. B. Gelb→Grün→Cyan) mit **weißen** Anton-Versalien zentriert darauf; Zusatz-Label (Lösung) in Mint |
| Schlüsselzahlen | **Mint-Box `#8FE8D9` mit schwarzem Text** — wie die Score-Boxen (ENG 3-2 CRO, UZB 0-1 COL) und „9 % IN CONTEST" |
| Stat-Titel im Panel | Mint-Versalien auf Schwarz („POSSESSION") |
| Donut-Segmente | Teal + Hellblau `#6FB7E8` + Weiß (TV-Possession-Donut) |
| Uhr-Pill | Weiß mit schwarzem Text, dockt ohne Gold-Ribbon an (UZB-Bug: weiße Pill direkt neben der schwarzen Leiste) |
| Nachspielzeit-Chip | Rot `#E5352B` — bleibt (belegt) |
| Wipe (Lösungswechsel) | Schwarzes Band mit Gradient-Vorder-/Hinterkante + weißem Versaltext (ONSIDE-Zitat) statt Gold-Band |
| Team-Highlight Karte | Mint-Linien/-Puls + weiße Ringe (statt Gold) |

Die Offset-Hartschatten aus §5 (aus „We Are 26"-Print-Material abgeleitet) sind im
On-Air-Paket nicht belegt und entfielen.

**Nachtrag Kachel-Rahmen (Auftraggeber-Entscheidung, 2026-07-11):** Statt des zunächst
umgesetzten uniformen 3-px-Gradient-Trims wünscht der Auftraggeber ausdrücklich die
**Farbblock-Rahmen** in der Art der „We Are 26"-Host-City-Sprache (Referenz-Screenshot
der früheren Dashboard-Version): oben ein ~44 px hohes Titel-Band aus zwei bis drei
organisch gebogenen Farbflächen (SVG-Kurvenschnitte, je Kachel eigene Triade und
Schnittführung — z. B. Basislager Gelb→Grün→Cyan, Reise-Anteil Lavendel→Blau→Lime),
Seiten/Unterkante als 5-px-Farbkanten, Korpus schwarz. Titel weiß/Versal mit leichtem
Text-Schatten, Label mint. Die Gold-Regel und die Mint-Wertboxen aus dieser Revision
bleiben unverändert; der lineare `--bcgrad`-Trim bleibt nur als dünne Leiste an Topbar
(unten) und Wipe-Bandkanten in Gebrauch. Band-Palette:
Lavendel `#8E7BE8` · Cyan `#33C9D6` · Pink `#F2538A` · Violett `#5B2BD6` ·
Gelb `#F2E84B` · Grün `#36A83B` (+ Blau/Lime/Orange/Rot aus §6).
