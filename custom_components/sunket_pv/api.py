
"""PV Pro API authentication for the Sunket PV integration."""

import asyncio
import base64
import hashlib
import logging
import re
import time
from urllib.parse import quote

import aiohttp
from cryptography.hazmat.primitives.asymmetric.padding import PKCS1v15
from cryptography.hazmat.primitives.serialization import load_pem_public_key

from .const import API_BASE_URL

_LOGGER = logging.getLogger(__name__)


class SunketApiError(Exception):
    """General PV Pro API error."""


class SunketAuthError(SunketApiError):
    """PV Pro authentication error."""


class SunketConnectionError(SunketApiError):
    """PV Pro connection error."""


class SunketApi:
    """Read-only client for the PV Pro cloud API."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        username: str,
        password: str,
    ) -> None:
        """Initialize the API client."""

        self._session = session
        self._username = username
        self._password = password
        self._token: str | None = None
        self._token_expires_at = 0.0
        self._auth_lock = asyncio.Lock()

    async def async_login(self) -> None:
        """Authenticate with PV Pro and store the access token."""

        async with self._auth_lock:
            # Reuse a valid token if another request has already logged in.
            if (
                self._token
                and time.monotonic() < self._token_expires_at - 300
            ):
                return

            source = "elinter"
            nonce = int(time.time() * 1000)

            sign = hashlib.md5(
                f"nonce={nonce}&source={source}POWER_VIEW".encode(),
                usedforsecurity=False,
            ).hexdigest()

            try:
                async with self._session.get(
                    f"{API_BASE_URL}/anonymous/publicKey",
                    params={
                        "source": source,
                        "nonce": nonce,
                        "sign": sign,
                    },
                    allow_redirects=False,
                ) as response:
                    if 300 <= response.status < 400:
                        raise SunketApiError(
                            "Public-key request redirected."
                        )

                    if response.status >= 500:
                        raise SunketConnectionError(
                            "PV Pro server error."
                        )

                    if response.status >= 400:
                        raise SunketApiError(
                            "Public-key request failed."
                        )

                    result = await response.json()

                if not isinstance(result, dict):
                    raise SunketApiError(
                        "Invalid public-key response."
                    )

                public_key_string = result.get("data", "")

                if not public_key_string:
                    raise SunketApiError("Public key missing.")

                pem = (
                    "-----BEGIN PUBLIC KEY-----\n"
                    + public_key_string
                    + "\n-----END PUBLIC KEY-----\n"
                )

                public_key = load_pem_public_key(
                    pem.encode("utf-8")
                )

                encrypted_password = public_key.encrypt(
                    self._password.encode("utf-8"),
                    PKCS1v15(),
                )

                encrypted_password = base64.b64encode(
                    encrypted_password
                ).decode("utf-8")

                token_nonce = int(time.time() * 1000)

                token_sign = hashlib.md5(
                    (
                        f"nonce={token_nonce}&source=sunsynk"
                        f"{public_key_string[:10]}"
                    ).encode(),
                    usedforsecurity=False,
                ).hexdigest()

                payload = {
                    "client_id": "csp-web",
                    "grant_type": "password",
                    "password": encrypted_password,
                    "source": source,
                    "username": self._username,
                    "nonce": token_nonce,
                    "sign": token_sign,
                }

                async with self._session.post(
                    f"{API_BASE_URL}/oauth/token/new",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    allow_redirects=False,
                ) as response:

                    if 300 <= response.status < 400:
                        raise SunketApiError(
                            "Login request redirected."
                        )

                    if response.status in (401, 403):
                        raise SunketAuthError(
                            "PV Pro rejected login."
                        )

                    if response.status >= 500:
                        raise SunketConnectionError(
                            "PV Pro server error."
                        )

                    if response.status >= 400:
                        raise SunketApiError(
                            "PV Pro login request failed."
                        )

                    result = await response.json()

                if not isinstance(result, dict):
                    raise SunketApiError(
                        "Invalid login response."
                    )

                if result.get("msg") != "Success":
                    raise SunketAuthError(
                        "PV Pro rejected login."
                    )

                token_data = result.get("data") or {}

                if not isinstance(token_data, dict):
                    raise SunketApiError(
                        "Invalid token response."
                    )

                token = token_data.get("access_token")

                if not token:
                    raise SunketApiError(
                        "No access token returned."
                    )

                expires_in = token_data.get("expires_in", 3600)

                self._token = token
                self._token_expires_at = (
                    time.monotonic() + int(expires_in)
                )

            except SunketApiError:
                self._token = None
                self._token_expires_at = 0.0
                raise

            except (
                aiohttp.ClientError,
                TimeoutError,
            ) as err:
                self._token = None
                self._token_expires_at = 0.0

                raise SunketConnectionError(
                    "Could not connect to PV Pro."
                ) from err

            except (
                ValueError,
                TypeError,
                KeyError,
            ) as err:
                self._token = None
                self._token_expires_at = 0.0

                raise SunketApiError(
                    "Invalid PV Pro authentication response."
                ) from err

    async def async_ensure_token(self) -> str:
        """Return a valid token, renewing it five minutes before expiry."""

        if (
            self._token
            and time.monotonic() < self._token_expires_at - 300
        ):
            return self._token

        await self.async_login()

        if not self._token:
            raise SunketAuthError("No valid access token.")

        return self._token

    @staticmethod
    def _api_success(message: str) -> bool:
        """Check recognized PV Pro success messages."""

        if not isinstance(message, str):
            return False

        return re.fullmatch(
            r"(?:success|send\s+command\s+success(?:\s*:\s*\{\s*\})?)",
            message.strip(),
            flags=re.IGNORECASE,
        ) is not None

    async def async_get_data(
        self,
        path: str,
        params: dict | None = None,
    ) -> dict:
        """Read data from a PV Pro endpoint."""

        for attempt in range(2):
            token = await self.async_ensure_token()

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            }

            try:
                async with self._session.get(
                    f"{API_BASE_URL}{path}",
                    headers=headers,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=15),
                    allow_redirects=False,
                ) as response:

                    if 300 <= response.status < 400:
                        raise SunketApiError(
                            "API request redirected."
                        )

                    if response.status in (401, 403):
                        raise SunketAuthError(
                            "PV Pro rejected authentication."
                        )

                    if response.status >= 500:
                        raise SunketConnectionError(
                            "PV Pro server error."
                        )

                    if response.status >= 400:
                        raise SunketApiError(
                            "PV Pro API request failed."
                        )

                    result = await response.json()

                if not isinstance(result, dict):
                    raise SunketApiError(
                        "Invalid API response."
                    )

                if not self._api_success(result.get("msg")):
                    raise SunketApiError(
                        "PV Pro returned an unsuccessful response."
                    )

                data = result.get("data")

                if not isinstance(data, dict):
                    raise SunketApiError(
                        "Unexpected API data format."
                    )

                return data

            except SunketAuthError:
                self._token = None
                self._token_expires_at = 0.0

                if attempt == 0:
                    continue

                raise

            except SunketApiError:
                raise

            except (
                aiohttp.ClientError,
                TimeoutError,
            ) as err:
                raise SunketConnectionError(
                    "Could not connect to PV Pro."
                ) from err

            except ValueError as err:
                raise SunketApiError(
                    "Invalid response from PV Pro."
                ) from err

        raise SunketAuthError(
            "Authentication failed after retry."
        )

    async def async_get_all_data(self, serial: str) -> dict:
        """Read all five measurement areas independently."""

        encoded_serial = quote(serial, safe="")

        endpoints = {
            "flow": (
                f"/api/v1/inverter/{encoded_serial}/flow",
                None,
            ),
            "pv": (
                f"/api/v1/inverter/{encoded_serial}/realtime/input",
                None,
            ),
            "battery": (
                f"/api/v1/inverter/battery/{encoded_serial}/realtime",
                {"sn": serial, "lan": "en"},
            ),
            "grid": (
                f"/api/v1/inverter/grid/{encoded_serial}/realtime",
                {"sn": serial},
            ),
            "home": (
                f"/api/v1/inverter/load/{encoded_serial}/realtime",
                {"sn": serial},
            ),
        }

        data = {}
        errors = {}

        for name, (path, params) in endpoints.items():
            try:
                data[name] = await self.async_get_data(
                    path,
                    params,
                )

            except SunketAuthError:
                raise

            except SunketConnectionError as err:
                data[name] = None
                errors[name] = type(err).__name__
                _LOGGER.warning(
                    "Sunket %s connection failed: %s",
                    name,
                    type(err).__name__,
                )

            except SunketApiError as err:
                data[name] = None
                errors[name] = type(err).__name__
                _LOGGER.warning(
                    "Sunket %s API request failed: %s",
                    name,
                    type(err).__name__,
                )

        return {
            "data": data,
            "errors": errors,
        }

    def clear_authentication(self) -> None:
        """Clear temporary authentication data."""

        self._token = None
        self._token_expires_at = 0.0
        self._password = ""
        self._username = ""
