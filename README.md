# KuberNodes Python SDK

Official Python SDK for [KuberNodes](https://kubernodes.com) — multi-chain RPC infrastructure.

## Installation

```bash
pip install kubernodes
```

## Quick Start

```python
import asyncio
from kubernodes import KuberNodes

async def main():
    async with KuberNodes("pk_live_your_key") as kn:
        # Latest block on Sepolia (default chain)
        block = await kn.get_block_number()
        print(f"Block: {block}")

        # Switch to Ethereum mainnet
        eth = kn.chain(1)
        balance = await kn.get_balance("0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045")
        print(f"Balance: {balance} wei")

asyncio.run(main())
```

### Sync usage

```python
from kubernodes import KuberNodes

kn = KuberNodes("pk_live_your_key")
block = kn.run(kn.get_block_number())
```

## Supported Chains

| Constant | Chain ID | Network |
|---|---|---|
| `CHAINS["ETHEREUM"]` | 1 | Ethereum Mainnet |
| `CHAINS["ARB_ONE"]` | 42161 | Arbitrum One |
| `CHAINS["BASE"]` | 8453 | Base |
| `CHAINS["OPTIMISM"]` | 10 | Optimism |
| `CHAINS["POLYGON"]` | 137 | Polygon |
| `CHAINS["BSC"]` | 56 | BNB Smart Chain |
| `CHAINS["AVAX_C"]` | 43114 | Avalanche C-Chain |
| `CHAINS["SCROLL"]` | 534352 | Scroll |
| `CHAINS["ZKSYNC_ERA"]` | 324 | zkSync Era |
| `CHAINS["LINEA"]` | 59144 | Linea |
| `CHAINS["SEPOLIA"]` | 11155111 | Ethereum Sepolia (default) |

## API Reference

### Core methods
- `get_block_number(chain_id?)` → `int`
- `get_balance(address, block?, chain_id?)` → `int` (wei)
- `get_block(block, full_transactions?, chain_id?)` → `Block`
- `get_transaction(tx_hash, chain_id?)` → `Transaction | None`
- `get_transaction_receipt(tx_hash, chain_id?)` → `TransactionReceipt | None`
- `send_raw_transaction(signed_tx, chain_id?)` → `str` (hash)
- `wait_for_transaction(tx_hash, confirmations?, timeout_seconds?, chain_id?)` → `TransactionReceipt`
- `call(tx, block?, chain_id?)` → `str`
- `estimate_gas(tx, chain_id?)` → `int`
- `get_logs(filter, chain_id?)` → `list[Log]`
- `get_token_balances(owner, token_addresses, chain_id?)` → `list[dict]`
- `send(method, params?, chain_id?)` — raw JSON-RPC

### Namespaces
- `kn.nft.get_nfts_for_owner(owner)`
- `kn.token.get_token_metadata(contract)`
- `kn.transact.simulate(tx)`
- `kn.platform.get_projects()`

## Requirements

- Python ≥ 3.9
- `httpx ≥ 0.25`
- `anyio ≥ 3.7`
