"""Tests for the KuberNodes Python SDK."""
import pytest
import respx
import httpx
from kubernodes import KuberNodes
from kubernodes.exceptions import RpcError, HttpError


BASE = "https://rpc.kubernodes.com"
API_KEY = "pk_test_sdk_python"


@pytest.fixture
def kn() -> KuberNodes:
    return KuberNodes(API_KEY, base_url=BASE)


# ── Happy-path tests ──────────────────────────────────────────────────────────

@respx.mock
@pytest.mark.asyncio
async def test_get_block_number(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": "0x12d687"})
    )
    n = await kn.get_block_number()
    assert n == 0x12D687


@respx.mock
@pytest.mark.asyncio
async def test_get_balance(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": "0xde0b6b3a7640000"})
    )
    bal = await kn.get_balance("0xdeadbeef")
    assert bal == 10 ** 18


@respx.mock
@pytest.mark.asyncio
async def test_get_transaction_receipt_none(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": None})
    )
    receipt = await kn.get_transaction_receipt("0x" + "aa" * 32)
    assert receipt is None


@respx.mock
@pytest.mark.asyncio
async def test_get_block(kn: KuberNodes) -> None:
    block_data = {
        "hash": "0x" + "bb" * 32,
        "parentHash": "0x" + "cc" * 32,
        "number": "0x100",
        "timestamp": "0x65f0a000",
        "nonce": "0x0",
        "difficulty": "0x0",
        "gasLimit": "0x1c9c380",
        "gasUsed": "0x0",
        "miner": "0x" + "dd" * 20,
        "extraData": "0x",
        "transactions": [],
        "uncles": [],
    }
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": block_data})
    )
    block = await kn.get_block(256)
    assert block.number_int == 256


# ── Error-path tests ──────────────────────────────────────────────────────────

@respx.mock
@pytest.mark.asyncio
async def test_rpc_error_raises(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(200, json={
            "jsonrpc": "2.0", "id": 1,
            "error": {"code": -32601, "message": "Method not found"}
        })
    )
    with pytest.raises(RpcError) as exc_info:
        await kn.send("eth_fakeMethod")
    assert exc_info.value.code == -32601


@respx.mock
@pytest.mark.asyncio
async def test_http_error_raises(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(429, text="Too Many Requests")
    )
    kn_no_retry = KuberNodes(API_KEY, base_url=BASE, retries=0)
    with pytest.raises(HttpError) as exc_info:
        await kn_no_retry.send("eth_blockNumber")
    assert exc_info.value.status == 429


def test_api_key_required() -> None:
    with pytest.raises(ValueError):
        KuberNodes("")


@respx.mock
@pytest.mark.asyncio
async def test_chain_scoping(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/1").mock(
        return_value=httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": "0x1"})
    )
    kn_eth = kn.chain(1)
    assert kn_eth._chain_id == 1
    cid = await kn_eth.get_chain_id()
    assert cid == 1


@respx.mock
@pytest.mark.asyncio
async def test_token_balances(kn: KuberNodes) -> None:
    respx.post(f"{BASE}/api/rpc/11155111").mock(
        return_value=httpx.Response(200, json=[
            {"jsonrpc": "2.0", "id": 1, "result": "0x0de0b6b3a7640000"},
            {"jsonrpc": "2.0", "id": 2, "result": "0x0"},
        ])
    )
    results = await kn.get_token_balances(
        "0xdeadbeef",
        ["0x" + "aa" * 20, "0x" + "bb" * 20],
    )
    assert results[0]["balance"] == 10 ** 18
    assert results[1]["balance"] == 0
