"""Constants for the Gluetun Monitor integration."""

from datetime import timedelta

DOMAIN = "gluetun_monitor"

CONF_HOST = "host"
CONF_API_KEY = "api_key"

STATUS_SCAN_INTERVAL = timedelta(seconds=60)
DETAILS_SCAN_INTERVAL = timedelta(seconds=300)
API_TIMEOUT = 10
