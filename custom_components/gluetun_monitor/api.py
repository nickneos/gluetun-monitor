"""REST API client for Gluetun Monitor."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp
import json

from .const import API_TIMEOUT


class GluetunApiError(Exception):
    """Base exception for API errors."""


class GluetunAuthError(GluetunApiError):
    """Exception for authentication errors."""


class GluetunConnectionError(GluetunApiError):
    """Exception for connection errors."""


class GluetunApiClient:
    """Async REST API client."""

    def __init__(self, host: str, api_key: str, session: aiohttp.ClientSession) -> None:
        """Initialize the API client."""
        self._host = host.rstrip("/")
        self._api_key = api_key
        self._session = session

    def _headers(self) -> dict[str, str]:
        """Return request headers."""
        return {
            "X-API-Key": self._api_key,
            # "Accept": "application/json",
        }

    async def _request(self, method: str, endpoint: str, json_data: dict[str, Any] | None = None) -> Any:
        """Make an HTTP request to the REST API."""
        url = f"{self._host}{endpoint}"
        try:
            async with asyncio.timeout(API_TIMEOUT):
                response = await self._session.request(method, url, headers=self._headers(), json=json_data)
        except (TimeoutError, aiohttp.ClientError) as err:
            raise GluetunConnectionError(f"Error communicating with API at {url}: {err}") from err

        if response.status in (401, 403):
            raise GluetunAuthError("Invalid API key")

        if response.status >= 400:
            text = await response.text()
            raise GluetunApiError(f"API request failed with status {response.status}: {text}")

        if response.content_type == "application/json":
            return await response.json()
        else:
            text_response = await response.text()
            try:
                return json.loads(text_response)
            except (TypeError, ValueError):
                return text_response

    async def async_validate_connection(self) -> None:
        """Validate that the host and API key are valid."""
        # Replace with a lightweight endpoint on your REST API
        status = await self._request("GET", "/v1/vpn/status")

        if not isinstance(status, dict) or "status" not in status:
            raise GluetunApiError("Invalid response from API during validation")

    async def async_get_data(self) -> dict[str, Any]:
        """Fetch current data from the REST API for sensors."""
        # Replace/combine endpoints as needed for your sensors
        vpn_status = await self._request("GET", "/v1/vpn/status")
        public_ip = await self._request("GET", "/v1/publicip/ip")
        return {
            "status": vpn_status.get("status") if isinstance(vpn_status, dict) else vpn_status,
            "public_ip": public_ip.get("public_ip") if isinstance(public_ip, dict) else public_ip,
            "region": public_ip.get("region") if isinstance(public_ip, dict) else None,
            "country": public_ip.get("country") if isinstance(public_ip, dict) else None,
            "city": public_ip.get("city") if isinstance(public_ip, dict) else None,
        }

    async def async_trigger_action(self) -> None:
        """Trigger a REST API action (used by the button entity)."""
        # Replace with the desired POST/PUT endpoint on your REST API
        await self._request("PUT", "/v1/vpn/status", json_data={"status": "restarted"})
