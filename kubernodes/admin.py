"""Super-admin namespace — settings, environments, and bulk operations."""
# pylint: disable=missing-function-docstring,protected-access
from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import quote

if TYPE_CHECKING:
    from .client import KuberNodes


async def _admin_call(
    client: "KuberNodes",
    path: str,
    *,
    method: str = "GET",
    json: Any = None,
) -> Any:
    """Make an authenticated admin API call."""
    token = client._admin_token or client._access_token
    if not token:
        raise ValueError(
            "admin_token or access_token is required for admin operations. "
            "Pass admin_token= to the KuberNodes constructor."
        )
    headers = {"Authorization": f"Bearer {token}"}
    kwargs: dict[str, Any] = {"headers": headers}
    if json is not None:
        kwargs["json"] = json
    return await client._transport.api(method, f"/sa/{path}", **kwargs)


class AdminSettingsNamespace:
    """Manage a single settings domain (smtp, storage, domains, etc.)."""

    def __init__(self, client: "KuberNodes", key: str) -> None:
        self._client = client
        self._key = key

    async def get(self) -> Any:
        """Get current settings for this domain."""
        return await _admin_call(self._client, f"settings/{self._key}")

    async def update(self, data: dict[str, Any]) -> Any:
        """Update settings for this domain."""
        return await _admin_call(
            self._client, f"settings/{self._key}", method="PUT", json=data
        )

    async def test(self, data: dict[str, Any] | None = None) -> Any:
        """Test connectivity for this settings domain."""
        return await _admin_call(
            self._client, f"settings/{self._key}/test", method="POST", json=data or {}
        )


class AdminEnvironmentsNamespace:
    """Manage deployment environments."""

    def __init__(self, client: "KuberNodes") -> None:
        self._client = client

    async def list(self) -> Any:
        """List all environments."""
        return await _admin_call(self._client, "environments")

    async def get(self, env_id: str) -> Any:
        """Get a single environment by ID."""
        return await _admin_call(self._client, f"environments/{quote(env_id)}")

    async def create(self, data: dict[str, Any]) -> Any:
        """Create a new environment."""
        return await _admin_call(self._client, "environments", method="POST", json=data)

    async def update(self, env_id: str, data: dict[str, Any]) -> Any:
        """Update an environment."""
        return await _admin_call(
            self._client, f"environments/{quote(env_id)}", method="PUT", json=data
        )

    async def delete(self, env_id: str) -> Any:
        """Delete an environment."""
        return await _admin_call(
            self._client, f"environments/{quote(env_id)}", method="DELETE"
        )

    async def activate(self, env_id: str) -> Any:
        """Activate an environment."""
        return await _admin_call(
            self._client, f"environments/{quote(env_id)}/activate", method="POST"
        )

    async def deactivate(self, env_id: str) -> Any:
        """Deactivate an environment."""
        return await _admin_call(
            self._client, f"environments/{quote(env_id)}/deactivate", method="POST"
        )

    async def promote(self, source_id: str, target_id: str) -> Any:
        """Promote configuration from one environment to another."""
        return await _admin_call(
            self._client,
            "environments/promote",
            method="POST",
            json={"sourceId": source_id, "targetId": target_id},
        )

    async def clone(self, source_id: str, name: str) -> Any:
        """Clone an environment."""
        return await _admin_call(
            self._client,
            "environments/clone",
            method="POST",
            json={"sourceId": source_id, "name": name},
        )

    async def compare(self, env_a: str, env_b: str) -> Any:
        """Compare two environments."""
        return await _admin_call(
            self._client,
            "environments/compare",
            method="POST",
            json={"envA": env_a, "envB": env_b},
        )


class AdminBulkNamespace:
    """Bulk resource operations."""

    def __init__(self, client: "KuberNodes") -> None:
        self._client = client

    async def list_resources(self) -> Any:
        """List available bulk-manageable resource types."""
        return await _admin_call(self._client, "bulk/resources")

    async def export_resources(self, resource_type: str, fmt: str = "json") -> Any:
        """Export resources of a given type."""
        return await _admin_call(
            self._client,
            f"bulk/{quote(resource_type)}/export",
            method="POST",
            json={"format": fmt},
        )

    async def import_resources(self, resource_type: str, data: list[dict[str, Any]]) -> Any:
        """Import resources of a given type."""
        return await _admin_call(
            self._client,
            f"bulk/{quote(resource_type)}/import",
            method="POST",
            json={"data": data},
        )

    async def transfer(self, resource_type: str, ids: list[str], target_org_id: str) -> Any:
        """Transfer resources to another organization."""
        return await _admin_call(
            self._client,
            f"bulk/{quote(resource_type)}/transfer",
            method="POST",
            json={"ids": ids, "targetOrgId": target_org_id},
        )


class AdminNamespace:
    """
    Super-admin namespace providing access to platform settings,
    environments, and bulk operations.

    Usage::

        async with KuberNodes("pk_...", admin_token="sa_...") as kn:
            smtp = await kn.admin.smtp.get()
            envs = await kn.admin.environments.list()
    """

    def __init__(self, client: "KuberNodes") -> None:
        self._client = client

    # ── Settings domains ───────────────────────────────────────

    @property
    def smtp(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "smtp")

    @property
    def payment_gateways(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "payment_gateways")

    @property
    def storage(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "storage")

    @property
    def domains(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "domains")

    @property
    def rate_limits(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "rate_limits")

    @property
    def webhooks(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "webhooks")

    @property
    def email_templates(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "email_templates")

    @property
    def ip_rules(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "ip_rules")

    @property
    def feature_flags(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "feature_flags")

    @property
    def audit(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "audit")

    @property
    def health(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "health")

    @property
    def maintenance(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "maintenance")

    @property
    def sso(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "sso")

    @property
    def backups(self) -> AdminSettingsNamespace:
        return AdminSettingsNamespace(self._client, "backups")

    # ── Sub-namespaces ─────────────────────────────────────────

    @property
    def environments(self) -> AdminEnvironmentsNamespace:
        return AdminEnvironmentsNamespace(self._client)

    @property
    def bulk(self) -> AdminBulkNamespace:
        return AdminBulkNamespace(self._client)
