"""FIFA World Cup 2026 Logistics Optimizer — Kernpaket.

Portiert aus dem MLB Logistics Optimizer. Die übertragbare Infrastruktur
(Charter-/Distanzmodell, CO2-/Kostenkonstanten, Simulated-Annealing-Schema,
Multi-Objective-Scoring) wurde domänengetreu übernommen; MLB-spezifische
Regeln (CBA, Serienstruktur, Doubleheader) wurden durch WC-Analoga ersetzt
(Basislager-Zuordnung, fester FIFA-Spielplan, FIFA-Erholungsregeln).

Siehe docs/HANDOVER_WC_PORT.md für die vollständige Modul-Landkarte
(MLB -> WC) und den Sprint-Plan zum verbleibenden 1:1-Port.
"""
