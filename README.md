# Overhead

A Home Assistant integration that picks the flight passing over your home and prepares its details for a small LED display.

It creates `sensor.overhead_flight`. Its state is the flight number, or `none` when nothing is overhead. Its attributes hold the cities, airport codes, local times, aircraft model, airline, band colour and logo address. An ESPHome display can read them directly, and so can a dashboard or an automation.

The ESPHome configuration for the display isn't here yet. It will be added once it has run on the real hardware.

## Install

1. Install the [Flightradar24 integration](https://github.com/AlexandrErohin/home-assistant-flightradar24) and set it up with your location. Its radius is in metres, and must be at least as big as the distance you choose for Overhead.
2. Under **Settings > Marketplace**, choose **Add from link** and enter `https://github.com/darchambault/ha-overhead`. Before Home Assistant 2026.11, add it in HACS instead, under **Custom repositories**, as an **Integration**.
3. Install **Overhead** from its page there, and restart Home Assistant if it asks.
4. Under **Settings > Devices & services**, choose **Add integration**, then **Overhead**.

It needs Home Assistant 2026.3 or later.

## Settings

| Setting | Meaning |
| --- | --- |
| Flights in the area | The Flightradar24 sensor to read |
| Distance | How close a flight must be to count as overhead |
| Home airport | The code of the airport nearby. The city line then shows only the other end of the flight. |
| Switching margin | How much closer another flight must be before it replaces the one shown |

You can change them later from the integration's page.

## Airline logos

Airline logos are trademarks, so this repository doesn't include any. To show them, put PNG files named by airline ICAO code, such as `ACA.png`, in `/config/www/overhead/`. They should be 16 pixels high and at most 21 wide, including their background and margin. If you had to create the `www` folder, restart Home Assistant once.

The display downloads them from the address set under **Settings > System > Network**, so that address must be reachable from the display.

## Moving from the overhead.yaml package

Both use the same entity name, so the package has to go first. Remove `overhead.yaml` from your packages, restart Home Assistant, and delete the old `sensor.overhead_flight` under **Settings > Devices & services > Entities**. Then add the integration.

## Tests

Run `pytest`. The commands that install what it needs are in `.github/workflows/check.yml`.

## Credits

Flight data comes from Flightradar24 through the integration above. This project isn't affiliated with Flightradar24 or any airline. The icon is based on `airplane-takeoff` from Material Design Icons (Apache 2.0).
