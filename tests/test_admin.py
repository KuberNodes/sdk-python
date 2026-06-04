"""Tests for the admin namespace in the KuberNodes Python SDK."""
# pylint: disable=import-error,missing-function-docstring,redefined-outer-name,line-too-long
import httpx
import pytest
import respx
from kubernodes import KuberNodes

BASE = "https://rpc.kubernodes.com"
API_KEY = "pk_test_sdk_python"
ADMIN_TOKEN = "sa_test_admin_token"


@pytest.fixture
def kn() -> KuberNodes:
    return KuberNodes(API_KEY, base_url=BASE, admin_token=ADMIN_TOKEN)


# ── Settings ──────────────────────────────────────────────────────────────────

@respx.mock
@pytest.mark.asyncio
async def test_admin_settings_get(kn: KuberNodes) -> None:
    route = respx.get(f"{BASE}/sa/settings/smtp").mock(
        return_value=httpx.Response(200, json={"host": "smtp.example.com", "port": 587})
    )
    result = await kn.admin.smtp.get()
    assert result == {"host": "smtp.example.com", "port": 587}
    assert route.called
    assert route.calls[0].request.headers["authorization"] == f"Bearer {ADMIN_TOKEN}"


@respx.mock
@pytest.mark.asyncio
async def test_admin_settings_update(kn: KuberNodes) -> None:
    route = respx.put(f"{BASE}/sa/settings/storage").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    result = await kn.admin.storage.update({"provider": "s3", "bucket": "my-bucket"})
    assert result == {"ok": True}
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_admin_settings_test(kn: KuberNodes) -> None:
    route = respx.post(f"{BASE}/sa/settings/smtp/test").mock(
        return_value=httpx.Response(200, json={"success": True})
    )
    result = await kn.admin.smtp.test({"recipient": "test@example.com"})
    assert result == {"success": True}
    assert route.called


# ── Environments ──────────────────────────────────────────────────────────────

@respx.mock
@pytest.mark.asyncio
async def test_admin_environments_list(kn: KuberNodes) -> None:
    route = respx.get(f"{BASE}/sa/environments").mock(
        return_value=httpx.Response(200, json={"environments": [{"id": "prod", "name": "Production"}]})
    )
    result = await kn.admin.environments.list()
    assert result["environments"][0]["id"] == "prod"
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_admin_environments_create(kn: KuberNodes) -> None:
    route = respx.post(f"{BASE}/sa/environments").mock(
        return_value=httpx.Response(201, json={"id": "staging", "name": "Staging"})
    )
    result = await kn.admin.environments.create({"name": "Staging"})
    assert result["id"] == "staging"
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_admin_environments_delete(kn: KuberNodes) -> None:
    route = respx.delete(f"{BASE}/sa/environments/staging").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    result = await kn.admin.environments.delete("staging")
    assert result == {"ok": True}
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_admin_environments_promote(kn: KuberNodes) -> None:
    route = respx.post(f"{BASE}/sa/environments/promote").mock(
        return_value=httpx.Response(200, json={"promoted": True})
    )
    result = await kn.admin.environments.promote("staging", "prod")
    assert result == {"promoted": True}
    assert route.called


# ── Bulk ──────────────────────────────────────────────────────────────────────

@respx.mock
@pytest.mark.asyncio
async def test_admin_bulk_list(kn: KuberNodes) -> None:
    route = respx.get(f"{BASE}/sa/bulk/resources").mock(
        return_value=httpx.Response(200, json={"resources": ["projects", "api_keys"]})
    )
    result = await kn.admin.bulk.list_resources()
    assert "projects" in result["resources"]
    assert route.called


@respx.mock
@pytest.mark.asyncio
async def test_admin_bulk_export(kn: KuberNodes) -> None:
    route = respx.post(f"{BASE}/sa/bulk/projects/export").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "p1"}]})
    )
    result = await kn.admin.bulk.export_resources("projects")
    assert result["data"][0]["id"] == "p1"
    assert route.called


# ── Error cases ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_admin_requires_token() -> None:
    """Accessing admin without a token raises ValueError."""
    kn = KuberNodes(API_KEY, base_url=BASE)
    with pytest.raises(ValueError, match="admin_token or access_token"):
        await kn.admin.smtp.get()
