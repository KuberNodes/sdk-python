"""Shared types for the KuberNodes SDK."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, List, Optional, Union


@dataclass
class ChainInfo:
    chain_id: int
    name: str
    slug: str
    network: str
    native_currency: str


# Chain registry — mirrors JS SDK CHAINS constant
CHAINS: dict[str, ChainInfo] = {
    # Mainnets
    "ETHEREUM":    ChainInfo(1,        "Ethereum",          "eth-mainnet",  "mainnet", "ETH"),
    "ARB_ONE":     ChainInfo(42161,    "Arbitrum One",      "arb-one",      "mainnet", "ETH"),
    "BASE":        ChainInfo(8453,     "Base",              "base",         "mainnet", "ETH"),
    "OPTIMISM":    ChainInfo(10,       "Optimism",          "optimism",     "mainnet", "ETH"),
    "POLYGON":     ChainInfo(137,      "Polygon",           "polygon",      "mainnet", "MATIC"),
    "BSC":         ChainInfo(56,       "BNB Smart Chain",   "bsc",          "mainnet", "BNB"),
    "AVAX_C":      ChainInfo(43114,    "Avalanche C-Chain", "avax-c",       "mainnet", "AVAX"),
    "SCROLL":      ChainInfo(534352,   "Scroll",            "scroll",       "mainnet", "ETH"),
    "ZKSYNC_ERA":  ChainInfo(324,      "zkSync Era",        "zksync-era",   "mainnet", "ETH"),
    "LINEA":       ChainInfo(59144,    "Linea",             "linea",        "mainnet", "ETH"),
    # Testnets
    "SEPOLIA":     ChainInfo(11155111, "Ethereum Sepolia",  "sepolia",      "testnet", "ETH"),
    "ARB_SEPOLIA": ChainInfo(421614,   "Arbitrum Sepolia",  "arb-sepolia",  "testnet", "ETH"),
    "BASE_SEPOLIA":ChainInfo(84532,    "Base Sepolia",      "base-sepolia", "testnet", "ETH"),
    "OP_SEPOLIA":  ChainInfo(11155420, "Optimism Sepolia",  "op-sepolia",   "testnet", "ETH"),
    "POLYGON_AMOY":ChainInfo(80002,    "Polygon Amoy",      "polygon-amoy", "testnet", "MATIC"),
}

_CHAIN_SLUG_MAP: dict[int, str] = {c.chain_id: c.slug for c in CHAINS.values()}


def chain_id_to_slug(chain_id: int) -> str:
    return _CHAIN_SLUG_MAP.get(chain_id, str(chain_id))


@dataclass
class Block:
    hash: str
    parent_hash: str
    number: str
    timestamp: str
    nonce: str
    difficulty: str
    gas_limit: str
    gas_used: str
    miner: str
    extra_data: str
    transactions: List[Union[str, "Transaction"]]
    uncles: List[str]
    base_fee_per_gas: Optional[str] = None

    @property
    def number_int(self) -> int:
        return int(self.number, 16)

    @property
    def timestamp_int(self) -> int:
        return int(self.timestamp, 16)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Block":
        return cls(
            hash=d.get("hash", ""),
            parent_hash=d.get("parentHash", ""),
            number=d.get("number", "0x0"),
            timestamp=d.get("timestamp", "0x0"),
            nonce=d.get("nonce", ""),
            difficulty=d.get("difficulty", "0x0"),
            gas_limit=d.get("gasLimit", "0x0"),
            gas_used=d.get("gasUsed", "0x0"),
            miner=d.get("miner", ""),
            extra_data=d.get("extraData", ""),
            transactions=d.get("transactions", []),
            uncles=d.get("uncles", []),
            base_fee_per_gas=d.get("baseFeePerGas"),
        )


@dataclass
class Transaction:
    hash: str
    block_hash: Optional[str]
    block_number: Optional[str]
    from_address: str
    to: Optional[str]
    value: str
    gas: str
    gas_price: str
    input: str
    nonce: str
    transaction_index: Optional[str]
    type: str
    chain_id: Optional[str] = None
    max_fee_per_gas: Optional[str] = None
    max_priority_fee_per_gas: Optional[str] = None

    @property
    def value_wei(self) -> int:
        return int(self.value, 16)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Transaction":
        return cls(
            hash=d.get("hash", ""),
            block_hash=d.get("blockHash"),
            block_number=d.get("blockNumber"),
            from_address=d.get("from", ""),
            to=d.get("to"),
            value=d.get("value", "0x0"),
            gas=d.get("gas", "0x0"),
            gas_price=d.get("gasPrice", "0x0"),
            input=d.get("input", "0x"),
            nonce=d.get("nonce", "0x0"),
            transaction_index=d.get("transactionIndex"),
            type=d.get("type", "0x0"),
            chain_id=d.get("chainId"),
            max_fee_per_gas=d.get("maxFeePerGas"),
            max_priority_fee_per_gas=d.get("maxPriorityFeePerGas"),
        )


@dataclass
class Log:
    address: str
    topics: List[str]
    data: str
    block_number: str
    block_hash: str
    transaction_hash: str
    transaction_index: str
    log_index: str
    removed: bool

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Log":
        return cls(
            address=d.get("address", ""),
            topics=d.get("topics", []),
            data=d.get("data", "0x"),
            block_number=d.get("blockNumber", "0x0"),
            block_hash=d.get("blockHash", ""),
            transaction_hash=d.get("transactionHash", ""),
            transaction_index=d.get("transactionIndex", "0x0"),
            log_index=d.get("logIndex", "0x0"),
            removed=d.get("removed", False),
        )


@dataclass
class TransactionReceipt:
    transaction_hash: str
    transaction_index: str
    block_hash: str
    block_number: str
    from_address: str
    to: Optional[str]
    contract_address: Optional[str]
    cumulative_gas_used: str
    effective_gas_price: str
    gas_used: str
    logs: List[Log]
    logs_bloom: str
    status: str
    type: str

    @property
    def success(self) -> bool:
        return self.status == "0x1"

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "TransactionReceipt":
        return cls(
            transaction_hash=d.get("transactionHash", ""),
            transaction_index=d.get("transactionIndex", "0x0"),
            block_hash=d.get("blockHash", ""),
            block_number=d.get("blockNumber", "0x0"),
            from_address=d.get("from", ""),
            to=d.get("to"),
            contract_address=d.get("contractAddress"),
            cumulative_gas_used=d.get("cumulativeGasUsed", "0x0"),
            effective_gas_price=d.get("effectiveGasPrice", "0x0"),
            gas_used=d.get("gasUsed", "0x0"),
            logs=[Log.from_dict(lg) for lg in d.get("logs", [])],
            logs_bloom=d.get("logsBloom", "0x"),
            status=d.get("status", "0x0"),
            type=d.get("type", "0x0"),
        )
