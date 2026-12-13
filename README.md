# Gluetun Monitor

A Home Assistant custom integration (HACS) for monitoring and controlling a Gluetun VPN instance via its REST API.

## Features

### Sensors
- **VPN Status** (`status`): Current VPN connection status (polled every 60 seconds).
- **Public IP** (`public_ip`): Current public IP address (polled every 300 seconds).
- **Region** (`region`): VPN exit region (polled every 300 seconds).
- **Country** (`country`): VPN exit country (polled every 300 seconds).
- **City** (`city`): VPN exit city (polled every 300 seconds).

### Buttons
Pressing any button triggers the corresponding API action and refreshes all sensors:
- **Stop Server** (`stop_server`): Stops the Gluetun server.
- **Start Server** (`start_server`): Starts the Gluetun server.

## Structure

- `custom_components/gluetun_monitor/`: Integration source files
  - `__init__.py`: Integration setup and unload
  - `api.py`: Async REST API client
  - `button.py`: Button platform (Restart VPN, Stop Server, Start Server)
  - `config_flow.py`: UI configuration flow (Host URL with port + API Key)
  - `const.py`: Constants and polling intervals
  - `coordinator.py`: `DataUpdateCoordinator` classes for status and details polling
  - `manifest.json`: Integration metadata
  - `sensor.py`: Sensor platform (VPN Status, Public IP, Region, Country, City)
  - `strings.json` & `translations/en.json`: UI strings and translations

## Installation (HACS)

1. Add this repository as a custom repository in HACS (Category: **Integration**).
2. Install **Gluetun Monitor**.
3. Restart Home Assistant.
4. Go to **Settings -> Devices & Services -> Add Integration** and search for **Gluetun Monitor**.
5. Enter your Gluetun host URL (including port, e.g. `http://192.168.1.10:8000`) and API key.
