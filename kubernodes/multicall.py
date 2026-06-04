"""Multicall3 support for the KuberNodes Python SDK.

Ports the JS MulticallNamespace, aggregate3 ABI encoder/decoder, and
convenience helpers (ERC-20 batch balance, native balance batch).

The Multicall3 contract is deployed at the same address on all EVM chains:
  0xcA11bde05977b3631167028862bE2a173976CA11
"""
from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any, TypedDict

if TYPE_CHECKING:
    from .client import KuberNodes

# ── Constants ────────────────────────────────────────────────────────────────

MULTICALL3_ADDRESS = "0xcA11bde05977b3631167028862bE2a173976CA11"

# aggregate3(Call3[] calls) selector
_AGGREGATE3_SELECTOR = "82ad56cb"


# ── Public types ─────────────────────────────────────────────────────────────

class MulticallCall(TypedDict):
    """One call in a Multicall3 batch."""
    target: str        # Contract address (0x-prefixed)
    allow_failure: bool  # If True, a revert won't abort the whole batch
    call_data: str     # ABI-encoded calldata (0x-prefixed)


class MulticallResult(TypedDict):
    """Result of one call in a Multicall3 batch."""
    success: bool      # Whether the call succeeded
    return_data: str   # ABI-encoded return bytes (0x-prefixed), "0x" on failure


# ── ABI helpers ───────────────────────────────────────────────────────────────

def _abi_uint(n: int) -> str:
    """Encode an unsigned integer as a 32-byte big-endian hex word."""
    return format(n, "064x")


def _abi_address(addr: str) -> str:
    """Encode an EVM address as a 32-byte ABI word (left-zero-padded)."""
    return addr.lower().removeprefix("0x").rjust(64, "0")


def _pad_bytes32(hex_str: str) -> str:
    """Pad hex bytes to the next 32-byte (64 hex chars) boundary."""
    padded_len = math.ceil(len(hex_str) / 64) * 64
    return hex_str.ljust(padded_len, "0")


def encode_aggregate3(calls: list[MulticallCall]) -> str:
    """ABI-encode a call to ``Multicall3.aggregate3(Call3[])``.

    Returns a 0x-prefixed hex string suitable for use as ``data`` in
    an ``eth_call`` request body.
    """
    n = len(calls)
    if n == 0:
        raise ValueError("calls must not be empty")

    hexes = [
        c["call_data"][2:] if c["call_data"].startswith("0x") else c["call_data"]
        for c in calls
    ]
    lens = [len(h) // 2 for h in hexes]
    pads = [math.ceil(l / 32) * 32 for l in lens]

    def tuple_size(i: int) -> int:
        # address(32) + bool(32) + bytes_ptr(32) + bytes_len(32) + bytes_data
        return 32 * 4 + pads[i]

    # Calculate pointer for each tuple.
    # Layout after selector: outer_ptr(32) + N-word(32) + N ptr-words(N*32) + tuples
    ptrs: list[int] = []
    offset = 32 + n * 32          # starts after the N-word and all N pointer-words
    for i in range(n):
        ptrs.append(offset)
        offset += tuple_size(i)

    enc = _AGGREGATE3_SELECTOR
    enc += _abi_uint(0x20)         # outer pointer → Call3[] array starts at word 1
    enc += _abi_uint(n)            # array length
    for p in ptrs:
        enc += _abi_uint(p)
    for i, c in enumerate(calls):
        enc += _abi_address(c["target"])
        enc += _abi_uint(1 if c["allow_failure"] else 0)
        enc += _abi_uint(0x60)     # bytes offset within tuple (3 * 32 = 96 bytes)
        enc += _abi_uint(lens[i])  # callData byte length
        enc += _pad_bytes32(hexes[i])

    return "0x" + enc


def decode_aggregate3(hex_data: str) -> list[MulticallResult]:
    """ABI-decode the return value of ``Multicall3.aggregate3``.

    *hex_data* is the raw ``eth_call`` result (0x-prefixed).
    Returns a list of :class:`MulticallResult` in call order.
    """
    data = hex_data[2:] if hex_data.startswith("0x") else hex_data
    if not data:
        return []

    def uint(byte_pos: int) -> int:
        start = byte_pos * 2
        chunk = data[start: start + 64] or "0"
        return int(chunk, 16)

    arr_start = uint(0)          # outer pointer in bytes
    n = uint(arr_start)

    results: list[MulticallResult] = []
    for i in range(n):
        ptr = uint(arr_start + 32 + i * 32)    # tuple offset from arr_start
        tuple_start = arr_start + 32 + ptr

        success = uint(tuple_start) != 0
        bytes_ptr = uint(tuple_start + 32)     # should be 0x40
        bytes_len = uint(tuple_start + bytes_ptr)
        b_start = (tuple_start + bytes_ptr + 32) * 2
        if bytes_len > 0:
            return_data = "0x" + data[b_start: b_start + bytes_len * 2]
        else:
            return_data = "0x"

        results.append(MulticallResult(success=success, return_data=return_data))
    return results


# ── Namespace class ───────────────────────────────────────────────────────────

class MulticallNamespace:
    """Multicall3 helpers attached to the KuberNodes client as ``kn.multicall``.

    Example::

        BALANCE_OF = "0x70a08231"
        pad = lambda addr: addr[2:].rjust(64, "0")

        results = await kn.multicall.aggregate3([
            {"target": WETH, "allow_failure": True, "call_data": BALANCE_OF + pad(wallet)},
            {"target": USDC, "allow_failure": True, "call_data": BALANCE_OF + pad(wallet)},
        ])
        weth_balance = int(results[0]["return_data"], 16) if results[0]["success"] else 0
    """

    def __init__(self, client: "KuberNodes") -> None:
        self._client = client

    # ── Core ──────────────────────────────────────────────────────────────────

    async def aggregate3(
        self,
        calls: list[MulticallCall],
        *,
        block: str = "latest",
        chain_id: int | None = None,
    ) -> list[MulticallResult]:
        """Batch multiple read-only calls via Multicall3's ``aggregate3`` method.

        Each call in *calls* can fail independently when ``allow_failure`` is True.

        :param calls: List of :class:`MulticallCall` dicts.
        :param block: Block tag — ``"latest"``, ``"pending"``, or a hex number.
        :param chain_id: Override the client's default chain.
        :returns: :class:`MulticallResult` list in the same order as *calls*.
        """
        if not calls:
            return []
        encoded = encode_aggregate3(calls)
        raw: str = await self._client.send(
            "eth_call",
            [{"to": MULTICALL3_ADDRESS, "data": encoded}, block],
            chain_id,
        )
        return decode_aggregate3(raw)

    async def aggregate3_strict(
        self,
        calls: list[dict[str, Any]],
        *,
        chain_id: int | None = None,
    ) -> list[MulticallResult]:
        """Like :meth:`aggregate3` but every call *must* succeed.

        A single failure reverts the entire batch. Pass call dicts with keys
        ``target`` and ``call_data`` (``allow_failure`` is forced to ``False``).
        """
        coerced: list[MulticallCall] = [
            MulticallCall(target=c["target"], allow_failure=False, call_data=c["call_data"])
            for c in calls
        ]
        return await self.aggregate3(coerced, chain_id=chain_id)

    # ── Convenience ───────────────────────────────────────────────────────────

    async def get_erc20_balances(
        self,
        owner: str,
        tokens: list[str],
        *,
        chain_id: int | None = None,
    ) -> list[dict[str, Any]]:
        """Batch ``balanceOf(owner)`` reads across multiple ERC-20 tokens.

        :param owner: Wallet address whose balances to query.
        :param tokens: ERC-20 contract addresses.
        :param chain_id: Override the client's default chain.
        :returns: ``[{"token": addr, "balance": int_wei}, ...]`` in *tokens* order.
                  Balance is 0 for failed calls.
        """
        if not tokens:
            return []

        padded_owner = owner.lower().removeprefix("0x").rjust(64, "0")
        call_data = "0x70a08231" + padded_owner  # balanceOf(address)

        calls = [
            MulticallCall(target=t, allow_failure=True, call_data=call_data)
            for t in tokens
        ]
        results = await self.aggregate3(calls, chain_id=chain_id)

        return [
            {
                "token": tokens[i],
                "balance": int(r["return_data"], 16)
                if r["success"] and len(r["return_data"]) > 2
                else 0,
            }
            for i, r in enumerate(results)
        ]

    async def get_native_balances(
        self,
        addresses: list[str],
        *,
        block: str = "latest",
        chain_id: int | None = None,
    ) -> list[int]:
        """Batch ``eth_getBalance`` reads for multiple addresses.

        Native balance reads bypasses Multicall3 and uses JSON-RPC batch requests.

        :param addresses: List of EVM addresses.
        :param block: Block tag — ``"latest"``, ``"pending"``, or a hex number.
        :param chain_id: Override the client's default chain.
        :returns: List of integer balances in wei, in *addresses* order (0 on error).
        """
        if not addresses:
            return []

        requests = [
            {"method": "eth_getBalance", "params": [addr, block]}
            for addr in addresses
        ]
        raw_results: list[Any] = await self._client.send_batch(requests, chain_id)

        balances: list[int] = []
        for raw in raw_results:
            try:
                balances.append(int(raw, 16))
            except (TypeError, ValueError):
                balances.append(0)
        return balances

    # ── Address helper ────────────────────────────────────────────────────────

    @staticmethod
    def contract_address() -> str:
        """Return the canonical Multicall3 contract address."""
        return MULTICALL3_ADDRESS
