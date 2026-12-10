# Gluetun Monitor

A Home Assistant custom integration (HACS) boilerplate for monitoring and controlling a REST API service.

## Structure

- `custom_components/gluetun_monitor/`: Integration source files
  - `__init__.py`: Integration setup and unload
  - `api.py`: Async REST API client
  - `button.py`: Button platform (1 example button)
  - `config_flow.py`: UI configuration flow (Host URL with port + API Key)
  - `const.py`: Constants and defaults
  - `coordinator.py`: `DataUpdateCoordinator` for polling the REST API
  - `manifest.json`: Integration metadata
  - `sensor.py`: Sensor platform (2 example sensors)
  - `strings.json` & `translations/en.json`: UI strings and translations

## Installation (HACS)

1. Add this repository as a custom repository in HACS (Category: **Integration**).
2. Install **Gluetun Monitor**.
3. Restart Home Assistant.
4. Go to **Settings -> Devices & Services -> Add Integration** and search for **Gluetun Monitor**.
