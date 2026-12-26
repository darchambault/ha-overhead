"""Pick the flight to show and prepare its details for the display."""

from __future__ import annotations

from datetime import UTC, datetime
import re
from typing import Any

from .const import AIRLINE_CODES, BAND_COLORS, DEFAULT_BAND_COLOR

type Flight = dict[str, Any]

# What fits on the panel
MAX_CITY_LENGTH = 15
MAX_MODEL_LENGTH = 12

MANUFACTURER = re.compile(
    r"^(Airbus|Boeing|Embraer|Bombardier|ATR|Cessna|Beechcraft|Gulfstream|Dassault"
    r"|Pilatus|Piper|Mitsubishi|De Havilland Canada|De Havilland)\s+"
)


def select_flight(
    flights: list[Flight],
    shown_id: str | None,
    radius_km: float,
    switch_margin_km: float,
) -> Flight | None:
    """Return the closest airborne flight, or None.

    The flight already shown is kept until another one is clearly closer.
    """
    nearby = [
        flight
        for flight in flights
        if flight.get("on_ground") != 1
        and isinstance(flight.get("distance"), (int, float))
        and flight["distance"] <= radius_km
    ]
    if not nearby:
        return None
    closest = min(nearby, key=lambda flight: flight["distance"])
    for flight in nearby:
        if (
            flight.get("id") == shown_id
            and closest["distance"] > flight["distance"] - switch_margin_km
        ):
            return flight
    return closest


def flight_label(flight: Flight) -> str:
    """Return the best name known for a flight."""
    return (
        flight.get("flight_number")
        or flight.get("aircraft_registration")
        or flight.get("callsign")
        or "unknown aircraft"
    )


def airline_code(flight: Flight) -> str:
    """Return the airline's ICAO code, or an empty string."""
    code = flight.get("airline_icao") or ""
    return AIRLINE_CODES.get(code, code)


def describe_flight(flight: Flight, home_airport: str) -> dict[str, Any]:
    """Return the details the display draws. They are all empty for an empty flight."""
    airline = airline_code(flight)
    return {
        "id": flight.get("id") or "",
        "city": _city(flight, home_airport),
        "from_code": flight.get("airport_origin_code_iata") or "",
        "to_code": flight.get("airport_destination_code_iata") or "",
        "from_time": _local_time(flight, "departure", "origin"),
        "to_time": _local_time(flight, "arrival", "destination"),
        "model": _model(flight),
        "airline": flight.get("airline_short") or flight.get("airline") or "",
        "airline_icao": airline,
        "band_color": BAND_COLORS.get(airline, DEFAULT_BAND_COLOR),
        "distance_km": flight.get("distance", ""),
    }


def _city(flight: Flight, home_airport: str) -> str:
    """Return the city at the other end, or both when neither end is the home airport."""
    origin = flight.get("airport_origin_city") or ""
    destination = flight.get("airport_destination_city") or ""
    both = f"{origin}-{destination}"
    if home_airport and flight.get("airport_origin_code_iata") == home_airport:
        city = destination
    elif not destination or (
        home_airport and flight.get("airport_destination_code_iata") == home_airport
    ):
        city = origin
    elif origin and len(both) <= MAX_CITY_LENGTH:
        city = both
    else:
        city = destination
    return city[:MAX_CITY_LENGTH].strip()


def _local_time(flight: Flight, event: str, airport: str) -> str:
    """Return the time at the airport: the real one if known, else estimated or scheduled."""
    timestamp = (
        flight.get(f"time_real_{event}")
        or flight.get(f"time_estimated_{event}")
        or flight.get(f"time_scheduled_{event}")
    )
    offset = flight.get(f"airport_{airport}_timezone_offset")
    if not timestamp or not isinstance(offset, (int, float)):
        return ""
    return datetime.fromtimestamp(timestamp + offset, UTC).strftime("%H:%M")


def _model(flight: Flight) -> str:
    """Return the aircraft model without its maker, or its type code when that is too long."""
    name = MANUFACTURER.sub("", flight.get("aircraft_model") or "")
    if name and len(name) <= MAX_MODEL_LENGTH:
        return name
    return flight.get("aircraft_code") or name[:MAX_MODEL_LENGTH]
