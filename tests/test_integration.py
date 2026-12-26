import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

from .test_flight import ARRIVAL

SOURCE = "sensor.flightradar24_current_in_area"
SETTINGS = {
    "source": SOURCE,
    "radius_km": 3.0,
    "home_airport": "jfk",
    "switch_margin_km": 0.3,
}


@pytest.fixture
async def source(hass):
    """Pretend the Flightradar24 integration is set up."""
    await hass.config.async_update(internal_url="http://192.0.2.1:8123")
    entry = MockConfigEntry(domain="flightradar24")
    entry.add_to_hass(hass)
    er.async_get(hass).async_get_or_create(
        "sensor",
        "flightradar24",
        f"{entry.entry_id}_flightradar24_in_area",
        suggested_object_id="flightradar24_current_in_area",
        config_entry=entry,
    )
    hass.states.async_set(SOURCE, "0", {"flights": []})


async def start(hass):
    return await hass.config_entries.flow.async_init("overhead", context={"source": SOURCE_USER})


async def add(hass):
    form = await start(hass)
    assert form["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(form["flow_id"], SETTINGS)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    return result["result"]


async def test_follows_the_flights(hass, source):
    entry = await add(hass)
    assert entry.options["home_airport"] == "JFK"
    assert hass.states.get("sensor.overhead_flight").state == "none"

    hass.states.async_set(SOURCE, "1", {"flights": [ARRIVAL]})
    await hass.async_block_till_done()
    state = hass.states.get("sensor.overhead_flight")
    assert state.state == "PD2470"
    assert state.attributes["city"] == "Toronto"
    assert state.attributes["logo_url"] == "http://192.0.2.1:8123/local/overhead/POE.png"

    # The count stays the same when only the flight's position changes
    hass.states.async_set(SOURCE, "1", {"flights": [{**ARRIVAL, "distance": 4}]})
    await hass.async_block_till_done()
    state = hass.states.get("sensor.overhead_flight")
    assert (state.state, state.attributes["logo_url"]) == ("none", "")

    hass.states.async_set(SOURCE, "unavailable")
    await hass.async_block_till_done()
    assert hass.states.get("sensor.overhead_flight").state == "none"


async def test_new_settings_apply_at_once(hass, source):
    entry = await add(hass)
    hass.states.async_set(SOURCE, "1", {"flights": [ARRIVAL]})
    await hass.async_block_till_done()

    form = await hass.config_entries.options.async_init(entry.entry_id)
    wrong = await hass.config_entries.options.async_configure(
        form["flow_id"], {**SETTINGS, "home_airport": "KJFK"}
    )
    assert wrong["errors"] == {"home_airport": "invalid_airport"}
    await hass.config_entries.options.async_configure(
        form["flow_id"], {**SETTINGS, "radius_km": 1.0}
    )
    await hass.async_block_till_done()
    assert hass.states.get("sensor.overhead_flight").state == "none"


async def test_needs_flightradar24(hass):
    result = await start(hass)
    assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "no_flightradar24")


async def test_refuses_to_share_the_entity_name(hass, source):
    er.async_get(hass).async_get_or_create(
        "sensor", "template", "overhead_flight", suggested_object_id="overhead_flight"
    )
    result = await start(hass)
    assert (result["type"], result["reason"]) == (FlowResultType.ABORT, "entity_id_taken")
