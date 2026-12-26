"""Constants for the Overhead integration."""

DOMAIN = "overhead"
SOURCE_DOMAIN = "flightradar24"

# The display reads this entity by name, so it never changes
ENTITY_ID = "sensor.overhead_flight"

CONF_SOURCE = "source"
CONF_RADIUS_KM = "radius_km"
CONF_SWITCH_MARGIN_KM = "switch_margin_km"
CONF_HOME_AIRPORT = "home_airport"

DEFAULT_RADIUS_KM = 3.0
DEFAULT_SWITCH_MARGIN_KM = 0.3

# Flightradar24 uses another code than the ICAO one for these airlines
AIRLINE_CODES = {
    "PTR": "POE",  # Porter
}

# Colour of the band behind the flight number, by airline ICAO code, from each airline's
# brand or logo. Very dark ones are brightened to show on the panel.
DEFAULT_BAND_COLOR = "#3C3C46"
BAND_COLORS = {
    # Canada
    "ACA": "#F01428",  # Air Canada
    "ROU": "#A50032",  # Air Canada Rouge
    "JZA": "#E80008",  # Jazz
    "PVL": "#FFA400",  # PAL Airlines
    "TSC": "#1A3160",  # Air Transat
    "POE": "#003560",  # Porter
    "WJA": "#00AAA6",  # WestJet
    "WEN": "#00AAA6",  # WestJet Encore
    "FLE": "#7AB800",  # Flair
    "SWG": "#F37021",  # Sunwing
    "AIE": "#E64413",  # Air Inuit
    # United States
    "AAL": "#0078D2",  # American
    "ENY": "#260E62",  # Envoy
    "JIA": "#1271AE",  # PSA
    "PDT": "#1B67A7",  # Piedmont
    "RPA": "#405C6B",  # Republic
    "DAL": "#E31837",  # Delta
    "EDV": "#D11E2E",  # Endeavor
    "SKW": "#00529D",  # SkyWest
    "UAL": "#1414D2",  # United
    # Europe
    "AFR": "#081B60",  # Air France
    "AUA": "#D81E05",  # Austrian
    "BAW": "#2E5C99",  # British Airways
    "DLH": "#061B60",  # Lufthansa
    "EIN": "#006472",  # Aer Lingus
    "ICE": "#110360",  # Icelandair
    "KLM": "#00A1DE",  # KLM
    "LOT": "#252668",  # LOT
    "SWR": "#CF0A2C",  # Swiss
    "TAP": "#BFD730",  # TAP
    "THY": "#C90019",  # Turkish
    # Africa, Middle East, Latin America
    "AMX": "#031260",  # Aeromexico
    "CMP": "#0032A0",  # Copa
    "DAH": "#E2231A",  # Air Algerie
    "MSR": "#002D60",  # EgyptAir
    "QTR": "#662046",  # Qatar
    "RAM": "#C20831",  # Royal Air Maroc
    "RJA": "#B68B4E",  # Royal Jordanian
    "TAR": "#D40000",  # Tunisair
    "UAE": "#D71921",  # Emirates
    # Cargo
    "BCS": "#FFCB05",  # DHL
    "CJT": "#FF3127",  # Cargojet
    "DHK": "#FFCB05",  # DHL
    "FDX": "#4D148C",  # FedEx
    "UPS": "#60331E",  # UPS
}
