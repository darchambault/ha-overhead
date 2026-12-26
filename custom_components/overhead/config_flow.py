"""Setup and settings screens for Overhead."""

from __future__ import annotations

import re
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
)

from .const import (
    CONF_HOME_AIRPORT,
    CONF_RADIUS_KM,
    CONF_SOURCE,
    CONF_SWITCH_MARGIN_KM,
    DEFAULT_RADIUS_KM,
    DEFAULT_SWITCH_MARGIN_KM,
    DOMAIN,
    ENTITY_ID,
    SOURCE_DOMAIN,
)


def _find_sources(hass: HomeAssistant) -> list[str]:
    """Return the Flightradar24 sensors that list the flights in the area."""
    return [
        entity.entity_id
        for entity in er.async_get(hass).entities.values()
        if entity.platform == SOURCE_DOMAIN and entity.unique_id.endswith("_in_area")
    ]


def _km(minimum: float, maximum: float) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=minimum,
            max=maximum,
            step=0.1,
            unit_of_measurement="km",
            mode=NumberSelectorMode.BOX,
        )
    )


def _schema(sources: list[str]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_SOURCE): EntitySelector(
                EntitySelectorConfig(include_entities=sources)
            ),
            vol.Required(CONF_RADIUS_KM): _km(0.1, 100),
            vol.Optional(CONF_HOME_AIRPORT): TextSelector(),
            vol.Required(CONF_SWITCH_MARGIN_KM): _km(0, 10),
        }
    )


def _clean(user_input: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Return the settings to save, and the errors by field."""
    airport = user_input.get(CONF_HOME_AIRPORT, "").strip().upper()
    errors = {}
    if airport and not re.fullmatch("[A-Z]{3}", airport):
        errors[CONF_HOME_AIRPORT] = "invalid_airport"
    return {**user_input, CONF_HOME_AIRPORT: airport}, errors


class OverheadConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up Overhead."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the settings."""
        sources = _find_sources(self.hass)
        if not sources:
            return self.async_abort(reason="no_flightradar24")
        # Another entity would push ours to sensor.overhead_flight_2, which the display
        # doesn't read. This happens after using the overhead.yaml package.
        existing = er.async_get(self.hass).async_get(ENTITY_ID)
        if (existing and existing.platform != DOMAIN) or (
            not existing and self.hass.states.get(ENTITY_ID)
        ):
            return self.async_abort(
                reason="entity_id_taken", description_placeholders={"entity_id": ENTITY_ID}
            )

        errors: dict[str, str] = {}
        if user_input is not None:
            options, errors = _clean(user_input)
            if not errors:
                return self.async_create_entry(title="Overhead", data={}, options=options)
        suggested = user_input or {
            CONF_SOURCE: sources[0],
            CONF_RADIUS_KM: DEFAULT_RADIUS_KM,
            CONF_SWITCH_MARGIN_KM: DEFAULT_SWITCH_MARGIN_KM,
        }
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(_schema(sources), suggested),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the settings screen."""
        return OverheadOptionsFlow()


class OverheadOptionsFlow(OptionsFlowWithReload):
    """Change the settings."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the settings."""
        errors: dict[str, str] = {}
        if user_input is not None:
            options, errors = _clean(user_input)
            if not errors:
                return self.async_create_entry(data=options)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                _schema(_find_sources(self.hass)), user_input or self.config_entry.options
            ),
            errors=errors,
        )
