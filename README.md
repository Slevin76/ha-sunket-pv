[English](README.md) | [Deutsch](README.de.md)
# Sunket PV – Home Assistant Integration

* Tested with Home Assistant Core 2026.12.2

An unofficial Home Assistant integration for Sunket hybrid solar inverters using the PV Pro cloud portal.

## Features

- Live inverter data from the PV Pro cloud API
- PV production and individual PV input measurements
- Battery state of charge, power, voltage, current and temperature
- Battery charging and discharging energy counters
- Grid import and export measurements
- Three-phase grid measurements
- Household power consumption and three-phase measurements
- Energy flow status sensors
- API connection and diagnostic sensors
- Configurable through the Home Assistant user interface
- Read-only API access

## Supported hardware

Currently tested with:

- Sunket EPH10000TL hybrid inverter

Other Sunket inverter models have not yet been verified.

## Requirements

- Home Assistant 2026.3 or newer
- A Sunket inverter connected to the PV Pro cloud portal
- Valid PV Pro account credentials
- Internet connection

## Installation

### Manual installation

1. Download or clone this repository.
2. Copy the `custom_components/sunket_pv` directory into your Home Assistant `config/custom_components/` directory.
3. Restart Home Assistant.
4. Open **Settings → Devices & Services**.
5. Select **Add Integration**.
6. Search for **Sunket PV**.
7. Enter your PV Pro username, password and inverter serial number.

## Configuration

The integration uses the PV Pro cloud API.

The default data update interval is 30 seconds.

All API operations used by this integration are read-only. No inverter settings or operating parameters are modified.

## Privacy and security

- PV Pro credentials are stored in the Home Assistant config entry.
- Credentials and inverter serial numbers must never be published in logs, screenshots or public repositories.
- API communication uses HTTPS.
- This integration is not affiliated with or endorsed by Sunket.

## Development status

This project is under active development.

It has been tested with a Sunket EPH10000TL inverter and a PV Pro account. Other models and configurations require further testing.

Feedback, bug reports and contributions are welcome.

## Disclaimer

This is an independent community project. Use it at your own risk. The authors are not responsible for damages or data loss resulting from its use.

## License

See the LICENSE file for license information.