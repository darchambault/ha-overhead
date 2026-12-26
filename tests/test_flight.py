import pytest

from custom_components.overhead.flight import describe_flight, flight_label, select_flight

ARRIVAL = {
    "id": "abc",
    "flight_number": "PD2470",
    "callsign": "POE2470",
    "aircraft_registration": "C-GKQA",
    "aircraft_model": "Embraer E195-E2",
    "aircraft_code": "E295",
    "airline_short": "Porter",
    "airline_icao": "PTR",
    "airport_origin_code_iata": "YYZ",
    "airport_origin_city": "Toronto",
    "airport_origin_timezone_offset": -18000,
    "airport_destination_code_iata": "JFK",
    "airport_destination_city": "New York",
    "airport_destination_timezone_offset": -18000,
    "time_scheduled_departure": 1767268800,
    "time_real_departure": 1767269400,
    "time_scheduled_arrival": 1767273600,
    "time_estimated_arrival": 1767273000,
    "distance": 1.5,
    "on_ground": 0,
}


def flight(id, distance, **extra):
    return {"id": id, "distance": distance, "on_ground": 0, **extra}


@pytest.mark.parametrize(
    ("flights", "shown", "expected"),
    [
        ([], None, None),
        ([flight("far", 2), flight("near", 1)], None, "near"),
        ([flight("a", 3.1)], None, None),
        ([flight("a", 1, on_ground=1)], None, None),
        ([flight("a", None)], None, None),
        ([flight("shown", 1), flight("other", 0.8)], "shown", "shown"),
        ([flight("shown", 1), flight("other", 0.6)], "shown", "other"),
        ([flight("shown", 3.5), flight("other", 2.9)], "shown", "other"),
    ],
)
def test_selection(flights, shown, expected):
    chosen = select_flight(flights, shown, 3, 0.3)
    assert (chosen and chosen["id"]) == expected


def test_details():
    assert describe_flight(ARRIVAL, "JFK") == {
        "id": "abc",
        "city": "Toronto",
        "from_code": "YYZ",
        "to_code": "JFK",
        "from_time": "07:10",
        "to_time": "08:10",
        "model": "E195-E2",
        "airline": "Porter",
        "airline_icao": "POE",
        "band_color": "#003560",
        "distance_km": 1.5,
    }


@pytest.mark.parametrize(
    ("origin", "destination", "home", "expected"),
    [
        ("New York", "Paris", "AAA", "Paris"),
        ("Paris", "New York", "BBB", "Paris"),
        ("Rome", "Paris", "JFK", "Rome-Paris"),
        ("Rome", "Paris", "", "Rome-Paris"),
        ("Philadelphia", "Reykjavik", "", "Reykjavik"),
        ("Paris", None, "", "Paris"),
        (None, None, "", ""),
        ("Paris", "Saint-Pierre-et-Miquelon", "", "Saint-Pierre-et"),
    ],
)
def test_city(origin, destination, home, expected):
    details = {
        "airport_origin_code_iata": "AAA",
        "airport_destination_code_iata": "BBB",
        "airport_origin_city": origin,
        "airport_destination_city": destination,
    }
    assert describe_flight(details, home)["city"] == expected


def test_label_uses_the_best_name():
    assert flight_label(ARRIVAL) == "PD2470"
    assert flight_label({"callsign": "X", "aircraft_registration": "C-FABC"}) == "C-FABC"
    assert flight_label({"callsign": "X"}) == "X"
    assert flight_label({}) == "unknown aircraft"


def test_long_model_becomes_its_code():
    long = {"aircraft_model": "Boeing 737 MAX 8 Special", "aircraft_code": "B38M"}
    assert describe_flight(long, "")["model"] == "B38M"
