"""Geo-, Distanz- und Reisemodell für die WC 2026.

Konstanten 1:1 aus dem MLB-Optimizer übernommen (kalibriertes Charter-Modell),
ergänzt um CO2- und Kostenfaktoren (zuvor in src/metrics bzw. revenue).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict, Optional, Tuple
from zoneinfo import ZoneInfo

EARTH_RADIUS_KM = 6371.0

# --- Charter-Modell (portiert aus src/distance.py) ---
CHARTER_CRUISE_KMH = 700.0        # inkl. Steig-/Sinkflug effektiv
GROUND_OVERHEAD_HOURS = 3.0       # Bus/Boarding/Gepäck/Hotel-Transfer
TIMEZONE_PENALTY_HOURS_PER_ZONE = 0.5  # Jetlag-Aufschlag pro Zeitzonen-Hop

# --- Nachhaltigkeit & Kosten (KPI, keine Optimierungsachse) ---
# CO2: ~10 kg/km für einen Team-Charter der Narrowbody-Klasse (737/A320, Gesamt-
# emission je Flug-km). Vorher 5,5 (zu niedrig, Audit P1.4 korrigiert). Wirkt auf
# alle Varianten gleich -> relativer Vergleich unverändert, absolute Zahl realistischer.
CO2_KG_PER_KM = 10.0
TRAVEL_COST_USD_PER_KM = 30.0     # Reisekosten je km (Charter-Proxy)

# Local-Transfer-Sockel (Audit-Nachbesserung #5): selbst wenn Basislager = Spielort-
# Stadt, gibt es Bodenwege Trainingsbasis<->Stadion (Round-Trip je Spiel). Beseitigt
# den 0-km-Vorteil von Camp=Spielort. ANNAHME ~50 km Round-Trip/Spiel (keine harte Quelle).
LOCAL_TRANSFER_KM = 50.0


@dataclass(frozen=True)
class City:
    id: str
    city: str
    country: str
    region: str
    stadium: str
    capacity: int
    lat: float
    lon: float
    timezone: str
    roof: str


@dataclass(frozen=True)
class Leg:
    from_id: str
    to_id: str
    km: float
    flight_hours: float
    total_hours: float
    timezone_hops: int


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Großkreis-Distanz in km."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dl / 2) ** 2
    return EARTH_RADIUS_KM * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def tz_offset_hours(tz: str, on_date: Optional[date] = None) -> float:
    """UTC-Offset einer Zeitzone (DST-korrekt, wenn Datum gegeben)."""
    when = datetime(on_date.year, on_date.month, on_date.day, 12) if on_date \
        else datetime(2026, 6, 15, 12)
    return ZoneInfo(tz).utcoffset(when).total_seconds() / 3600.0


def leg(a: City, b: City, on_date: Optional[date] = None) -> Leg:
    """Reisesegment zwischen zwei Städten (Charter-Modell, DST-korrekte Hops)."""
    if a.id == b.id:
        return Leg(a.id, b.id, 0.0, 0.0, 0.0, 0)
    km = haversine_km(a.lat, a.lon, b.lat, b.lon)
    flight_h = km / CHARTER_CRUISE_KMH
    hops = int(round(abs(tz_offset_hours(a.timezone, on_date)
                         - tz_offset_hours(b.timezone, on_date))))
    total_h = flight_h + GROUND_OVERHEAD_HOURS + hops * TIMEZONE_PENALTY_HOURS_PER_ZONE
    return Leg(a.id, b.id, km, flight_h, total_h, hops)


def distance_matrix(cities: Dict[str, City], on_date: Optional[date] = None
                    ) -> Dict[Tuple[str, str], Leg]:
    """Vollständige Reisesegment-Matrix über alle Stadt-Paare."""
    return {(a.id, b.id): leg(a, b, on_date)
            for a in cities.values() for b in cities.values()}


def co2_kg(km: float) -> float:
    return km * CO2_KG_PER_KM


def travel_cost_usd(km: float) -> float:
    return km * TRAVEL_COST_USD_PER_KM
