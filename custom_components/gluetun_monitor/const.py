"""Constants for the Gluetun Monitor integration."""

from datetime import timedelta

DOMAIN = "gluetun_monitor"

CONF_HOST = "host"
CONF_API_KEY = "api_key"

DEFAULT_SCAN_INTERVAL = timedelta(seconds=30)
API_TIMEOUT = 10
