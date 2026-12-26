"""The sensor that the display reads."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.network import NoURLAvailableError, get_url

from .const import (
    CONF_HOME_AIRPORT,
    CONF_RADIUS_KM,
    CONF_SOURCE,
    CONF_SWITCH_MARGIN_KM,
    DOMAIN,
    ENTITY_ID,
)
from .flight import airline_code, describe_flight, flight_label, select_flight


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensor."""
    async_add_entities([OverheadFlightSensor(entry)])


class OverheadFlightSensor(SensorEntity):
    """The flight to show, or "none"."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "flight"
    _unrecorded_attributes = frozenset({"band_color", "distance_km", "logo_url"})

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the sensor."""
        self.entity_id = ENTITY_ID
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Overhead",
            entry_type=DeviceEntryType.SERVICE,
        )
        self._options = entry.options
        self._shown_id: str | None = None

    async def async_added_to_hass(self) -> None:
        """Follow the Flightradar24 sensor."""
        self.async_on_remove(
            async_track_state_change_event(
                self.hass, self._options[CONF_SOURCE], self._source_changed
            )
        )
        self._update()

    @callback
    def _source_changed(self, event: Event[EventStateChangedData]) -> None:
        self._update()
        self.async_write_ha_state()

    @callback
    def _update(self) -> None:
        source = self.hass.states.get(self._options[CONF_SOURCE])
        flight = select_flight(
            (source.attributes.get("flights") if source else None) or [],
            self._shown_id,
            self._options[CONF_RADIUS_KM],
            self._options[CONF_SWITCH_MARGIN_KM],
        )
        self._shown_id = flight.get("id") if flight else None
        self._attr_native_value = flight_label(flight) if flight else "none"
        # Without a flight, the details are sent empty so the display forgets the last ones
        self._attr_extra_state_attributes = {
            **describe_flight(flight or {}, self._options.get(CONF_HOME_AIRPORT, "")),
            "logo_url": self._logo_url(airline_code(flight or {})),
        }

    def _logo_url(self, code: str) -> str:
        """Return where the display downloads the logo. The file may not exist."""
        if len(code) != 3:
            return ""
        try:
            return f"{get_url(self.hass)}/local/overhead/{code}.png"
        except NoURLAvailableError:
            return ""
