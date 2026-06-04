"""Low-level async HTTP transport using httpx."""
# pylint: disable=missing-function-docstring,broad-exception-caught,line-too-long
from __future__ import annotations

import asyncio
import importlib.util
from typing import Any

import httpx

from .exceptions import HttpError, RpcError

_DEFAULT_BASE_URL = "https://rpc.kubernodes.com"
_DEFAULT_TIMEOUT = 30.0
_DEFAULT_RETRIES = 3
_HTTP2_AVAILABLE = importlib.util.find_spec("h2") is not None


class HttpTransport:
    """Manages a shared httpx.AsyncClient with connection pooling."""

    def __init__(
        self,
        api_key: str,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: float = _DEFAULT_TIMEOUT,
        retries: int = _DEFAULT_RETRIES,
        debug: bool = False,
    ) -> None:
        self._api_key = api_key
        if not base_url.startswith(("https://", "http://localhost", "http://127.0.0.1")):
            raise ValueError("base_url must use https:// (or http://localhost for dev)")
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._retries = retries
        self._debug = debug
        self._request_id = 0
        self._client: httpx.AsyncClient | None = None

    def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self._timeout),
                headers={"X-API-Key": self._api_key, "Content-Type": "application/json"},
                http2=_HTTP2_AVAILABLE,
            )
        return self._client

    def next_id(self) -> int:
        self._request_id += 1
        return self._request_id

    async def rpc(self, path: str, method: str, params: list[Any]) -> Any:
        """Send a single JSON-RPC request with exponential-backoff retries."""
        payload = {
            "jsonrpc": "2.0",
            "id": self.next_id(),
            "method": method,
            "params": params,
        }
        url = f"{self._base_url}{path}"
        last_err: Exception | None = None

        for attempt in range(self._retries + 1):
            try:
                if self._debug:
                    print(f"[kubernodes] → {method} {params!r} (attempt {attempt + 1})")
                resp = await self._get_client().post(url, json=payload)
                if resp.status_code >= 400:
                    raise HttpError(resp.status_code, resp.text)
                data: dict[str, Any] = resp.json()
                if "error" in data and data["error"]:
                    err = data["error"]
                    raise RpcError(err.get("code", -1), err.get("message", "unknown"), err.get("data"))
                if self._debug:
                    print(f"[kubernodes] ← {method} {data.get('result')!r}")
                return data.get("result")
            except RpcError:
                raise  # deterministic — don't retry
            except Exception as exc:
                last_err = exc
                if attempt < self._retries:
                    delay = min(1.0 * (2 ** attempt), 10.0)
                    await asyncio.sleep(delay)

        raise last_err or RuntimeError("Request failed")

    async def rpc_batch(self, path: str, requests: list[dict[str, Any]]) -> list[Any]:
        """Send a batch of JSON-RPC requests."""
        payload = [
            {"jsonrpc": "2.0", "id": self.next_id(), "method": r["method"], "params": r.get("params", [])}
            for r in requests
        ]
        url = f"{self._base_url}{path}"
        resp = await self._get_client().post(url, json=payload)
        if resp.status_code >= 400:
            raise HttpError(resp.status_code, resp.text)
        results: list[dict[str, Any]] = resp.json()
        out: list[Any] = []
        for r in results:
            if "error" in r and r["error"]:
                err = r["error"]
                raise RpcError(err.get("code", -1), err.get("message", "unknown"), err.get("data"))
            out.append(r.get("result"))
        return out

    async def api(self, method: str, path: str, **kwargs: Any) -> Any:
        """Make a platform REST API call (requires accessToken in headers)."""
        url = f"{self._base_url}{path}"
        resp = await self._get_client().request(method, url, **kwargs)
        if resp.status_code >= 400:
            raise HttpError(resp.status_code, resp.text)
        return resp.json()

    async def aclose(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    def __del__(self) -> None:
        if self._client and not self._client.is_closed:
            # best-effort cleanup; fire-and-forget
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(self._client.aclose())
            except Exception:
                pass
