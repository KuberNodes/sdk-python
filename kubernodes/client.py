"""Main KuberNodes client — async-first, sync wrapper included."""
# pylint: disable=missing-function-docstring,protected-access,line-too-long
from __future__ import annotations

import asyncio
from typing import Any, Union

from ._http import HttpTransport
from .admin import AdminNamespace
from .exceptions import RpcError
from .types import (Block, Log, Transaction, TransactionReceipt,
                    chain_id_to_slug)


class KuberNodes:
    """
    Async-first KuberNodes client.

    Usage (async)::

        async with KuberNodes("pk_live_...") as kn:
            block = await kn.get_block_number()

    Usage (sync via ``run``)::

        kn = KuberNodes("pk_live_...")
        block = kn.run(kn.get_block_number())
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://rpc.kubernodes.com",
        chain_id: int = 11155111,
        timeout: float = 30.0,
        retries: int = 3,
        debug: bool = False,
        access_token: str | None = None,
        admin_token: str | None = None,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required. Get one at https://kubernodes.com")
        self._chain_id = chain_id
        self._access_token = access_token
        self._admin_token = admin_token
        self._transport = HttpTransport(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            retries=retries,
            debug=debug,
        )

    # ── Context manager ─────────────────────────────────────────────────────

    async def __aenter__(self) -> "KuberNodes":
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self._transport.aclose()

    # ── Utility ─────────────────────────────────────────────────────────────

    def run(self, coro: Any) -> Any:
        """Run a coroutine synchronously (convenience wrapper)."""
        return asyncio.get_event_loop().run_until_complete(coro)

    def _rpc_path(self, chain_id: int | None) -> str:
        cid = chain_id or self._chain_id
        return f"/api/rpc/{cid}"

    def chain(self, chain_id: int) -> "KuberNodes":
        """Return a new client scoped to a different chain."""
        clone = object.__new__(KuberNodes)
        clone._chain_id = chain_id
        clone._access_token = self._access_token
        clone._admin_token = self._admin_token
        clone._transport = self._transport
        return clone

    # ── Core RPC ────────────────────────────────────────────────────────────

    async def send(self, method: str, params: list[Any] | None = None, chain_id: int | None = None) -> Any:
        """Send a raw JSON-RPC request."""
        return await self._transport.rpc(self._rpc_path(chain_id), method, params or [])

    async def send_batch(
        self,
        requests: list[dict[str, Any]],
        chain_id: int | None = None,
    ) -> list[Any]:
        """Send a batch of JSON-RPC requests."""
        return await self._transport.rpc_batch(self._rpc_path(chain_id), requests)

    # ── Block methods ────────────────────────────────────────────────────────

    async def get_block_number(self, chain_id: int | None = None) -> int:
        hex_val = await self.send("eth_blockNumber", chain_id=chain_id)
        return int(hex_val, 16)

    async def get_chain_id(self, chain_id: int | None = None) -> int:
        hex_val = await self.send("eth_chainId", chain_id=chain_id)
        return int(hex_val, 16)

    async def get_block(
        self,
        block: Union[int, str] = "latest",
        full_transactions: bool = False,
        chain_id: int | None = None,
    ) -> Block:
        block_param = f"0x{block:x}" if isinstance(block, int) else block
        raw = await self.send("eth_getBlockByNumber", [block_param, full_transactions], chain_id)
        return Block.from_dict(raw)

    async def get_block_by_hash(
        self,
        block_hash: str,
        full_transactions: bool = False,
        chain_id: int | None = None,
    ) -> Block:
        raw = await self.send("eth_getBlockByHash", [block_hash, full_transactions], chain_id)
        return Block.from_dict(raw)

    # ── Account methods ──────────────────────────────────────────────────────

    async def get_balance(
        self,
        address: str,
        block: str = "latest",
        chain_id: int | None = None,
    ) -> int:
        """Return balance in wei."""
        hex_val = await self.send("eth_getBalance", [address, block], chain_id)
        return int(hex_val, 16)

    async def get_transaction_count(
        self,
        address: str,
        block: str = "latest",
        chain_id: int | None = None,
    ) -> int:
        hex_val = await self.send("eth_getTransactionCount", [address, block], chain_id)
        return int(hex_val, 16)

    async def get_code(
        self,
        address: str,
        block: str = "latest",
        chain_id: int | None = None,
    ) -> str:
        return await self.send("eth_getCode", [address, block], chain_id)

    async def get_storage_at(
        self,
        address: str,
        slot: str,
        block: str = "latest",
        chain_id: int | None = None,
    ) -> str:
        return await self.send("eth_getStorageAt", [address, slot, block], chain_id)

    # ── Gas methods ──────────────────────────────────────────────────────────

    async def get_gas_price(self, chain_id: int | None = None) -> int:
        """Return current gas price in wei."""
        hex_val = await self.send("eth_gasPrice", chain_id=chain_id)
        return int(hex_val, 16)

    async def get_fee_history(
        self,
        block_count: int,
        newest_block: str = "latest",
        reward_percentiles: list[int] | None = None,
        chain_id: int | None = None,
    ) -> dict[str, Any]:
        return await self.send(
            "eth_feeHistory",
            [hex(block_count), newest_block, reward_percentiles or []],
            chain_id,
        )

    async def estimate_gas(
        self,
        tx: dict[str, Any],
        chain_id: int | None = None,
    ) -> int:
        hex_val = await self.send("eth_estimateGas", [tx], chain_id)
        return int(hex_val, 16)

    # ── Transaction methods ───────────────────────────────────────────────────

    async def get_transaction(self, tx_hash: str, chain_id: int | None = None) -> Transaction | None:
        raw = await self.send("eth_getTransactionByHash", [tx_hash], chain_id)
        return Transaction.from_dict(raw) if raw else None

    async def get_transaction_receipt(
        self,
        tx_hash: str,
        chain_id: int | None = None,
    ) -> TransactionReceipt | None:
        raw = await self.send("eth_getTransactionReceipt", [tx_hash], chain_id)
        return TransactionReceipt.from_dict(raw) if raw else None

    async def send_raw_transaction(self, signed_tx: str, chain_id: int | None = None) -> str:
        """Broadcast a signed raw transaction. Returns the transaction hash."""
        return await self.send("eth_sendRawTransaction", [signed_tx], chain_id)

    async def wait_for_transaction(
        self,
        tx_hash: str,
        confirmations: int = 1,
        timeout_seconds: float = 120.0,
        poll_interval: float = 2.0,
        chain_id: int | None = None,
    ) -> TransactionReceipt:
        """Poll until the transaction is mined. Raises if reverted or timeout."""
        deadline = asyncio.get_event_loop().time() + timeout_seconds
        while asyncio.get_event_loop().time() < deadline:
            receipt = await self.get_transaction_receipt(tx_hash, chain_id)
            if receipt:
                if confirmations <= 1:
                    if not receipt.success:
                        raise RpcError(-32000, f"Transaction reverted: {tx_hash}")
                    return receipt
                current = await self.get_block_number(chain_id)
                mined = int(receipt.block_number, 16)
                if current - mined + 1 >= confirmations:
                    if not receipt.success:
                        raise RpcError(-32000, f"Transaction reverted: {tx_hash}")
                    return receipt
            await asyncio.sleep(poll_interval)
        raise TimeoutError(f"Transaction {tx_hash} not mined within {timeout_seconds}s")

    # ── Contract/log methods ─────────────────────────────────────────────────

    async def call(
        self,
        tx: dict[str, Any],
        block: str = "latest",
        chain_id: int | None = None,
    ) -> str:
        return await self.send("eth_call", [tx, block], chain_id)

    async def get_logs(
        self,
        log_filter: dict[str, Any],
        chain_id: int | None = None,
    ) -> list[Log]:
        raw_list = await self.send("eth_getLogs", [log_filter], chain_id)
        return [Log.from_dict(r) for r in (raw_list or [])]

    # ── Token helpers ─────────────────────────────────────────────────────────

    async def get_token_balances(
        self,
        owner: str,
        token_addresses: list[str],
        chain_id: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return ERC-20 balances for a list of token contracts."""
        padded = owner.lower().replace("0x", "").zfill(64)
        data = "0x70a08231" + padded
        results = await self.send_batch(
            [{"method": "eth_call", "params": [{"to": token, "data": data}, "latest"]}
             for token in token_addresses],
            chain_id,
        )
        return [
            {"token": token, "balance": int(r, 16) if r and r != "0x" else 0}
            for token, r in zip(token_addresses, results)
        ]

    # ── Namespaces ────────────────────────────────────────────────────────────

    @property
    def nft(self) -> "NftNamespace":
        return NftNamespace(self)

    @property
    def token(self) -> "TokenNamespace":
        return TokenNamespace(self)

    @property
    def transact(self) -> "TransactNamespace":
        return TransactNamespace(self)

    @property
    def platform(self) -> "PlatformNamespace":
        return PlatformNamespace(self)

    @property
    def admin(self) -> AdminNamespace:
        return AdminNamespace(self)


# ── Namespace helpers ──────────────────────────────────────────────────────────

class NftNamespace:
    """ERC-721 / ERC-1155 helpers."""

    def __init__(self, client: KuberNodes) -> None:
        self._c = client

    async def get_nfts_for_owner(self, owner: str, chain_id: int | None = None) -> list[dict[str, Any]]:
        cid = chain_id or self._c._chain_id
        slug = chain_id_to_slug(cid)
        return await self._c._transport.rpc(
            f"/kn/{slug}", "kn_getNFTsForOwner", [owner]
        )

    async def get_nft_metadata(self, contract: str, token_id: str, chain_id: int | None = None) -> dict[str, Any]:
        cid = chain_id or self._c._chain_id
        slug = chain_id_to_slug(cid)
        return await self._c._transport.rpc(
            f"/kn/{slug}", "kn_getNFTMetadata", [contract, token_id]
        )

    async def get_nfts_for_contract(self, contract: str, chain_id: int | None = None) -> list[dict[str, Any]]:
        cid = chain_id or self._c._chain_id
        slug = chain_id_to_slug(cid)
        return await self._c._transport.rpc(
            f"/kn/{slug}", "kn_getNFTsForContract", [contract]
        )


class TokenNamespace:
    """ERC-20 token helpers."""

    def __init__(self, client: KuberNodes) -> None:
        self._c = client

    async def get_token_metadata(self, contract: str, chain_id: int | None = None) -> dict[str, Any]:
        cid = chain_id or self._c._chain_id
        slug = chain_id_to_slug(cid)
        return await self._c._transport.rpc(
            f"/kn/{slug}", "kn_getTokenMetadata", [contract]
        )

    async def get_token_balances(self, owner: str, token_addresses: list[str], chain_id: int | None = None) -> list[dict[str, Any]]:
        return await self._c.get_token_balances(owner, token_addresses, chain_id)


class TransactNamespace:
    """Transaction helpers — simulation, broadcast, wait."""

    def __init__(self, client: KuberNodes) -> None:
        self._c = client

    async def simulate(self, tx: dict[str, Any], block: str = "latest", chain_id: int | None = None) -> dict[str, Any]:
        result = await self._c.call(tx, block, chain_id)
        gas = await self._c.estimate_gas(tx, chain_id)
        return {"success": True, "result": result, "gas_estimate": gas}

    async def send_raw(self, signed_tx: str, chain_id: int | None = None) -> str:
        return await self._c.send_raw_transaction(signed_tx, chain_id)

    async def wait(self, tx_hash: str, confirmations: int = 1, chain_id: int | None = None) -> TransactionReceipt:
        return await self._c.wait_for_transaction(tx_hash, confirmations, chain_id=chain_id)


class PlatformNamespace:
    """Platform management — projects, API keys, usage."""

    def __init__(self, client: KuberNodes) -> None:
        self._c = client

    def _auth_headers(self) -> dict[str, str]:
        tok = self._c._access_token
        if not tok:
            raise ValueError("access_token is required for platform API calls")
        return {"Authorization": f"Bearer {tok}"}

    async def get_projects(self) -> list[dict[str, Any]]:
        return await self._c._transport.api("GET", "/api/projects", headers=self._auth_headers())

    async def get_api_keys(self, project_id: str) -> list[dict[str, Any]]:
        return await self._c._transport.api("GET", f"/api/projects/{project_id}/keys", headers=self._auth_headers())

    async def get_usage(self) -> dict[str, Any]:
        return await self._c._transport.api("GET", "/api/usage", headers=self._auth_headers())
