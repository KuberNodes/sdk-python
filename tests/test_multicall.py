"""Tests for kubernodes/multicall.py — ABI helpers and MulticallNamespace."""
from unittest.mock import AsyncMock, MagicMock

import pytest
from kubernodes.multicall import (MULTICALL3_ADDRESS, MulticallCall,
                                  MulticallNamespace, MulticallResult,
                                  decode_aggregate3, encode_aggregate3)

# ── encode_aggregate3 ─────────────────────────────────────────────────────────

class TestEncodeAggregate3:
    def test_returns_0x_prefixed_string(self):
        calls = [
            MulticallCall(
                target="0xcA11bde05977b3631167028862bE2a173976CA11",
                allow_failure=True,
                call_data="0x70a08231" + "0" * 64,
            )
        ]
        result = encode_aggregate3(calls)
        assert result.startswith("0x")

    def test_contains_aggregate3_selector(self):
        calls = [
            MulticallCall(
                target="0xcA11bde05977b3631167028862bE2a173976CA11",
                allow_failure=True,
                call_data="0xdeadbeef",
            )
        ]
        result = encode_aggregate3(calls)
        # Selector 82ad56cb appears at the start (after 0x)
        assert result[2:10] == "82ad56cb"

    def test_raises_on_empty_calls(self):
        with pytest.raises(ValueError, match="empty"):
            encode_aggregate3([])

    def test_multiple_calls_produce_longer_output(self):
        single = encode_aggregate3([
            MulticallCall(
                target="0xcA11bde05977b3631167028862bE2a173976CA11",
                allow_failure=True,
                call_data="0x70a08231",
            )
        ])
        double = encode_aggregate3([
            MulticallCall(
                target="0xcA11bde05977b3631167028862bE2a173976CA11",
                allow_failure=True,
                call_data="0x70a08231",
            ),
            MulticallCall(
                target="0x6B175474E89094C44Da98b954EedeAC495271d0F",
                allow_failure=False,
                call_data="0x06fdde03",
            ),
        ])
        assert len(double) > len(single)

    def test_call_data_without_0x_prefix(self):
        calls = [
            MulticallCall(
                target="0xcA11bde05977b3631167028862bE2a173976CA11",
                allow_failure=True,
                call_data="70a08231",  # no 0x prefix
            )
        ]
        result = encode_aggregate3(calls)
        assert result.startswith("0x")


# ── decode_aggregate3 ─────────────────────────────────────────────────────────

class TestDecodeAggregate3:
    def test_empty_hex_returns_empty_list(self):
        assert decode_aggregate3("0x") == []
        assert decode_aggregate3("") == []

    def test_roundtrip_single_call(self):
        """Encode then decode should preserve success=True and return_data."""
        # We cannot easily roundtrip without executing on a node,
        # so we test with a known valid ABI response.
        # This is the Multicall3 aggregate3 return for one successful call
        # returning the 32-byte value 0x0000...0001.
        # Structure: ptr(0x20) + N(1) + tuple_ptr(0x20) +
        #            success(1) + bytes_ptr(0x40) + bytes_len(0x20) + data(0x01 padded)
        one = "0000000000000000000000000000000000000000000000000000000000000020"  # arr_start = 32
        one += "0000000000000000000000000000000000000000000000000000000000000001"  # N = 1
        one += "0000000000000000000000000000000000000000000000000000000000000020"  # tuple_ptr = 32
        one += "0000000000000000000000000000000000000000000000000000000000000001"  # success = true
        one += "0000000000000000000000000000000000000000000000000000000000000040"  # bytes_ptr = 64
        one += "0000000000000000000000000000000000000000000000000000000000000020"  # bytes_len = 32
        one += "0000000000000000000000000000000000000000000000000000000000000001"  # data = 1 padded

        results = decode_aggregate3("0x" + one)
        assert len(results) == 1
        assert results[0]["success"] is True
        assert results[0]["return_data"].startswith("0x")

    def test_failed_call_has_empty_return_data(self):
        # success=0, bytes_len=0
        one = "0000000000000000000000000000000000000000000000000000000000000020"  # arr_start
        one += "0000000000000000000000000000000000000000000000000000000000000001"  # N=1
        one += "0000000000000000000000000000000000000000000000000000000000000020"  # tuple_ptr
        one += "0000000000000000000000000000000000000000000000000000000000000000"  # success=false
        one += "0000000000000000000000000000000000000000000000000000000000000040"  # bytes_ptr
        one += "0000000000000000000000000000000000000000000000000000000000000000"  # bytes_len=0

        results = decode_aggregate3("0x" + one)
        assert len(results) == 1
        assert results[0]["success"] is False
        assert results[0]["return_data"] == "0x"


# ── MulticallNamespace ────────────────────────────────────────────────────────

class TestMulticallNamespace:
    def _make_ns(self, send_return_value: str) -> MulticallNamespace:
        """Create a MulticallNamespace with a mocked client."""
        client = MagicMock()
        client.send = AsyncMock(return_value=send_return_value)
        client.send_batch = AsyncMock(return_value=[])
        return MulticallNamespace(client)

    @pytest.mark.asyncio
    async def test_aggregate3_returns_empty_for_empty_calls(self):
        ns = self._make_ns("0x")
        result = await ns.aggregate3([])
        assert result == []
        ns._client.send.assert_not_called()

    @pytest.mark.asyncio
    async def test_aggregate3_calls_eth_call_with_multicall3_address(self):
        # A minimal valid return for 1 call (success=True, return_data=0x01...padded)
        one = "0000000000000000000000000000000000000000000000000000000000000020"
        one += "0000000000000000000000000000000000000000000000000000000000000001"
        one += "0000000000000000000000000000000000000000000000000000000000000020"
        one += "0000000000000000000000000000000000000000000000000000000000000001"
        one += "0000000000000000000000000000000000000000000000000000000000000040"
        one += "0000000000000000000000000000000000000000000000000000000000000020"
        one += "0000000000000000000000000000000000000000000000000000000000000001"

        ns = self._make_ns("0x" + one)
        calls = [MulticallCall(
            target="0xcA11bde05977b3631167028862bE2a173976CA11",
            allow_failure=True,
            call_data="0x70a08231" + "0" * 64,
        )]
        results = await ns.aggregate3(calls)
        assert len(results) == 1

        # Verify the eth_call targeted Multicall3
        call_args = ns._client.send.call_args
        params = call_args[0][1]  # positional second arg = params list
        assert params[0]["to"] == MULTICALL3_ADDRESS

    @pytest.mark.asyncio
    async def test_get_erc20_balances_returns_zero_for_empty_tokens(self):
        ns = self._make_ns("0x")
        result = await ns.get_erc20_balances("0xdeadbeef", [])
        assert result == []

    @pytest.mark.asyncio
    async def test_get_native_balances_empty(self):
        ns = self._make_ns("0x")
        result = await ns.get_native_balances([])
        assert result == []

    @pytest.mark.asyncio
    async def test_get_native_balances_parses_hex(self):
        ns = self._make_ns("0x")
        ns._client.send_batch = AsyncMock(return_value=["0xde0b6b3a7640000"])  # 1 ETH in wei
        result = await ns.get_native_balances(["0x1234"])
        assert result == [10**18]

    def test_contract_address_is_canonical(self):
        assert MulticallNamespace.contract_address() == MULTICALL3_ADDRESS
        assert MULTICALL3_ADDRESS == "0xcA11bde05977b3631167028862bE2a173976CA11"
