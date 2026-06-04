"""Exceptions raised by the KuberNodes SDK."""


class KuberNodesError(Exception):
    """Base exception for all SDK errors."""


class HttpError(KuberNodesError):
    """Raised when the gateway returns a non-2xx HTTP status."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(f"HTTP {status}: {message}")
        self.status = status


class RpcError(KuberNodesError):
    """Raised when the JSON-RPC response contains an error object."""

    def __init__(self, code: int, message: str, data: object = None) -> None:
        super().__init__(f"RPC error {code}: {message}")
        self.code = code
        self.data = data
