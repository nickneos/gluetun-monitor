"""REST API client for Gluetun Monitor."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import aiohttp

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

        headers = self._headers()

        if json_data is not None:
            headers["Content-Type"] = "application/json"
        
        try:
            async with asyncio.timeout(API_TIMEOUT):
                response = await self._session.request(method, url, headers=headers, json=json_data)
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

    async def async_get_status(self) -> dict[str, Any]:
        """Fetch VPN status from the REST API."""
        vpn_status = await self._request("GET", "/v1/vpn/status")
        return {
            "status": vpn_status.get("status") if isinstance(vpn_status, dict) else vpn_status,
        }

    async def async_get_details(self) -> dict[str, Any]:
        """Fetch public IP and location details from the REST API."""
        public_ip = await self._request("GET", "/v1/publicip/ip")
        is_dict = isinstance(public_ip, dict)
        return {
            "public_ip": public_ip.get("public_ip") if is_dict else public_ip,
            "region": public_ip.get("region") if is_dict else None,
            "country": public_ip.get("country") if is_dict else None,
            "city": public_ip.get("city") if is_dict else None,
        }

    async def async_stop_server(self, current_status: str = "") -> None:
        """Stop the VPN server."""

        if current_status.lower() != "stopped":
            await self._request("PUT", "/v1/vpn/status", json_data={"status": "stopped"})
            
    async def async_start_server(self, current_status: str = "") -> None:
        """Start the VPN server."""

        if current_status.lower() != "running":
            await self._request("PUT", "/v1/vpn/status", json_data={"status": "running"})

