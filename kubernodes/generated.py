# AUTO-GENERATED — do not edit. Run `npm run generate:sdk` to rebuild.
from __future__ import annotations
from typing import Any, Optional, Union

class GeneratedMethods:
    async def _send(self, method: str, params: list, chain_id: Optional[int] = None) -> Any:
        raise NotImplementedError

    async def eth_block_number(self, chain_id: Optional[int] = None) -> Any:
        """Returns the number of the most recent block."""
        return await self._send("eth_blockNumber", [], chain_id=chain_id)

    async def eth_chain_id(self, chain_id: Optional[int] = None) -> Any:
        """Returns the EIP-155 chain ID used for transaction signing."""
        return await self._send("eth_chainId", [], chain_id=chain_id)

    async def eth_gas_price(self, chain_id: Optional[int] = None) -> Any:
        """Returns the current gas price in wei."""
        return await self._send("eth_gasPrice", [], chain_id=chain_id)

    async def eth_max_priority_fee_per_gas(self, chain_id: Optional[int] = None) -> Any:
        """Returns the current maxPriorityFeePerGas (miner tip) in wei as a hex string."""
        return await self._send("eth_maxPriorityFeePerGas", [], chain_id=chain_id)

    async def eth_syncing(self, chain_id: Optional[int] = None) -> Any:
        """Returns an object with the node sync status, or false if the node is fully synced."""
        return await self._send("eth_syncing", [], chain_id=chain_id)

    async def eth_fee_history(self, blockCount: Any, newestBlock: str, rewardPercentiles: list[int] = [25,75], chain_id: Optional[int] = None) -> Any:
        """Returns historical base fee, gas used ratio, and optional reward percentiles for a range of blocks."""
        return await self._send("eth_feeHistory", [blockCount, newestBlock, rewardPercentiles], chain_id=chain_id)

    async def eth_get_balance(self, address: str, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Returns the ether balance of an account at the given block."""
        return await self._send("eth_getBalance", [address, block], chain_id=chain_id)

    async def eth_get_transaction_count(self, address: str, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Returns the number of transactions sent from an address (nonce) at the given block."""
        return await self._send("eth_getTransactionCount", [address, block], chain_id=chain_id)

    async def eth_get_code(self, address: str, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Returns the contract bytecode deployed at the given address."""
        return await self._send("eth_getCode", [address, block], chain_id=chain_id)

    async def eth_get_storage_at(self, address: str, position: str, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Returns the value stored at a specific position in a contract's storage."""
        return await self._send("eth_getStorageAt", [address, position, block], chain_id=chain_id)

    async def eth_call(self, transaction: Any, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Executes a message call without creating a transaction on the blockchain. Useful for reading contract state."""
        return await self._send("eth_call", [transaction, block], chain_id=chain_id)

    async def eth_estimate_gas(self, transaction: Any, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Generates and returns an estimate of how much gas is necessary to execute the given transaction."""
        return await self._send("eth_estimateGas", [transaction, block], chain_id=chain_id)

    async def eth_create_access_list(self, transaction: Any, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Creates an EIP-2930 access list for the given transaction, reducing gas cost for subsequent calls."""
        return await self._send("eth_createAccessList", [transaction, block], chain_id=chain_id)

    async def eth_send_raw_transaction(self, signedTxData: str, chain_id: Optional[int] = None) -> Any:
        """Submits a pre-signed raw transaction for execution. Returns the transaction hash."""
        return await self._send("eth_sendRawTransaction", [signedTxData], chain_id=chain_id)

    async def eth_get_block_by_number(self, blockNumber: str, fullTransactions: bool, chain_id: Optional[int] = None) -> Any:
        """Returns information about a block identified by its number."""
        return await self._send("eth_getBlockByNumber", [blockNumber, fullTransactions], chain_id=chain_id)

    async def eth_get_block_by_hash(self, blockHash: str, fullTransactions: bool, chain_id: Optional[int] = None) -> Any:
        """Returns information about a block identified by its hash."""
        return await self._send("eth_getBlockByHash", [blockHash, fullTransactions], chain_id=chain_id)

    async def eth_get_block_receipts(self, blockNumber: str, chain_id: Optional[int] = None) -> Any:
        """Returns all transaction receipts for a given block (Alchemy/Erigon extension)."""
        return await self._send("eth_getBlockReceipts", [blockNumber], chain_id=chain_id)

    async def eth_get_block_transaction_count_by_number(self, blockNumber: str, chain_id: Optional[int] = None) -> Any:
        """Returns the number of transactions in a block matching the given block number."""
        return await self._send("eth_getBlockTransactionCountByNumber", [blockNumber], chain_id=chain_id)

    async def eth_get_block_transaction_count_by_hash(self, blockHash: str, chain_id: Optional[int] = None) -> Any:
        """Returns the number of transactions in a block matching the given block hash."""
        return await self._send("eth_getBlockTransactionCountByHash", [blockHash], chain_id=chain_id)

    async def eth_get_transaction_by_hash(self, txHash: str, chain_id: Optional[int] = None) -> Any:
        """Returns the information about a transaction requested by its hash."""
        return await self._send("eth_getTransactionByHash", [txHash], chain_id=chain_id)

    async def eth_get_transaction_receipt(self, txHash: str, chain_id: Optional[int] = None) -> Any:
        """Returns the receipt of a transaction by its hash. Available only after the transaction is mined."""
        return await self._send("eth_getTransactionReceipt", [txHash], chain_id=chain_id)

    async def eth_get_transaction_by_block_number_and_index(self, blockNumber: str, index: str, chain_id: Optional[int] = None) -> Any:
        """Returns information about a transaction by block number and transaction index position."""
        return await self._send("eth_getTransactionByBlockNumberAndIndex", [blockNumber, index], chain_id=chain_id)

    async def eth_get_transaction_by_block_hash_and_index(self, blockHash: str, index: str, chain_id: Optional[int] = None) -> Any:
        """Returns information about a transaction by block hash and transaction index position."""
        return await self._send("eth_getTransactionByBlockHashAndIndex", [blockHash, index], chain_id=chain_id)

    async def eth_get_logs(self, filter: Any, chain_id: Optional[int] = None) -> Any:
        """Returns an array of logs matching the given filter object."""
        return await self._send("eth_getLogs", [filter], chain_id=chain_id)

    async def eth_new_filter(self, filter: Any, chain_id: Optional[int] = None) -> Any:
        """Creates a filter object to notify when the state changes (logs). Returns a filter ID."""
        return await self._send("eth_newFilter", [filter], chain_id=chain_id)

    async def eth_new_block_filter(self, chain_id: Optional[int] = None) -> Any:
        """Creates a filter that fires each time a new block is added to the chain. Returns a filter ID."""
        return await self._send("eth_newBlockFilter", [], chain_id=chain_id)

    async def eth_new_pending_transaction_filter(self, chain_id: Optional[int] = None) -> Any:
        """Creates a filter that returns new pending transactions. Returns a filter ID."""
        return await self._send("eth_newPendingTransactionFilter", [], chain_id=chain_id)

    async def eth_get_filter_changes(self, filterId: str, chain_id: Optional[int] = None) -> Any:
        """Polling method for a filter. Returns an array of new logs, block hashes, or tx hashes since last poll."""
        return await self._send("eth_getFilterChanges", [filterId], chain_id=chain_id)

    async def eth_get_filter_logs(self, filterId: str, chain_id: Optional[int] = None) -> Any:
        """Returns an array of all logs matching the filter with the given ID."""
        return await self._send("eth_getFilterLogs", [filterId], chain_id=chain_id)

    async def eth_uninstall_filter(self, filterId: str, chain_id: Optional[int] = None) -> Any:
        """Uninstalls a filter with the given ID. Should always be called when the filter is no longer needed."""
        return await self._send("eth_uninstallFilter", [filterId], chain_id=chain_id)

    async def net_version(self, chain_id: Optional[int] = None) -> Any:
        """Returns the current network ID as a string (e.g. "1" for Ethereum mainnet)."""
        return await self._send("net_version", [], chain_id=chain_id)

    async def net_listening(self, chain_id: Optional[int] = None) -> Any:
        """Returns true if the client is actively listening for network connections."""
        return await self._send("net_listening", [], chain_id=chain_id)

    async def web3_client_version(self, chain_id: Optional[int] = None) -> Any:
        """Returns the current client version string (e.g. "Geth/v1.13.0/linux-amd64")."""
        return await self._send("web3_clientVersion", [], chain_id=chain_id)

    async def web3_sha3(self, data: str, chain_id: Optional[int] = None) -> Any:
        """Returns the Keccak-256 (not the standardised SHA3-256) of the given data."""
        return await self._send("web3_sha3", [data], chain_id=chain_id)

    async def debug_trace_transaction(self, txHash: str, options: Any = {"tracer":"callTracer"}, chain_id: Optional[int] = None) -> Any:
        """Replays a transaction and returns a full EVM execution trace with opcode-level detail."""
        return await self._send("debug_traceTransaction", [txHash, options], chain_id=chain_id)

    async def debug_trace_call(self, transaction: Any, block: str = "latest", options: Any = {"tracer":"callTracer"}, chain_id: Optional[int] = None) -> Any:
        """Traces an eth_call against a given block without creating a transaction. Useful for pre-deploying contracts."""
        return await self._send("debug_traceCall", [transaction, block, options], chain_id=chain_id)

    async def debug_trace_block_by_number(self, blockNumber: str, options: Any = {}, chain_id: Optional[int] = None) -> Any:
        """Replays a block and returns execution traces for all transactions in the block, identified by number."""
        return await self._send("debug_traceBlockByNumber", [blockNumber, options], chain_id=chain_id)

    async def debug_trace_block_by_hash(self, blockHash: str, options: Any = {}, chain_id: Optional[int] = None) -> Any:
        """Replays a block and returns execution traces for all transactions in the block, identified by hash."""
        return await self._send("debug_traceBlockByHash", [blockHash, options], chain_id=chain_id)

    async def trace_transaction(self, txHash: str, chain_id: Optional[int] = None) -> Any:
        """Returns all traces generated by a transaction (Parity/OpenEthereum-compatible trace API)."""
        return await self._send("trace_transaction", [txHash], chain_id=chain_id)

    async def trace_block(self, blockNumber: str, chain_id: Optional[int] = None) -> Any:
        """Returns traces created at the given block."""
        return await self._send("trace_block", [blockNumber], chain_id=chain_id)

    async def trace_call(self, transaction: Any, traceTypes: list[str], block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Executes a new message call and returns a number of traces."""
        return await self._send("trace_call", [transaction, traceTypes, block], chain_id=chain_id)

    async def trace_filter(self, filter: Any, chain_id: Optional[int] = None) -> Any:
        """Returns traces matching a given filter object."""
        return await self._send("trace_filter", [filter], chain_id=chain_id)

    async def trace_replay_transaction(self, txHash: str, traceTypes: list[str], chain_id: Optional[int] = None) -> Any:
        """Replays a transaction and returns the requested trace types."""
        return await self._send("trace_replayTransaction", [txHash, traceTypes], chain_id=chain_id)

    async def trace_replay_block_transactions(self, blockNumber: str, traceTypes: list[str], chain_id: Optional[int] = None) -> Any:
        """Replays all transactions in a block and returns the requested trace types for each."""
        return await self._send("trace_replayBlockTransactions", [blockNumber, traceTypes], chain_id=chain_id)

    async def trace_call_many(self, calls: Any, block: str = "latest", chain_id: Optional[int] = None) -> Any:
        """Executes a list of call traces on top of a block."""
        return await self._send("trace_callMany", [calls, block], chain_id=chain_id)

    async def eth_send_bundle(self, bundle: Any, chain_id: Optional[int] = None) -> Any:
        """Submits a bundle of transactions to an MEV relay. Bundles are included atomically."""
        return await self._send("eth_sendBundle", [bundle], chain_id=chain_id)

    async def eth_call_bundle(self, bundle: Any, chain_id: Optional[int] = None) -> Any:
        """Simulates a bundle of transactions without submitting them, returning execution results."""
        return await self._send("eth_callBundle", [bundle], chain_id=chain_id)

    async def eth_cancel_bundle(self, replacementUuid: str, chain_id: Optional[int] = None) -> Any:
        """Cancels a previously submitted bundle by its replacement UUID."""
        return await self._send("eth_cancelBundle", [replacementUuid], chain_id=chain_id)

    async def mev_get_bundle_stats(self, bundleHash: str, blockNumber: str, chain_id: Optional[int] = None) -> Any:
        """Returns stats for a submitted bundle including simulation success and relay timing."""
        return await self._send("mev_getBundleStats", [bundleHash, blockNumber], chain_id=chain_id)

    async def erigon_block_number(self, chain_id: Optional[int] = None) -> Any:
        """Returns the current block number (Erigon-specific alias for eth_blockNumber)."""
        return await self._send("erigon_blockNumber", [], chain_id=chain_id)

    async def erigon_get_block_by_timestamp(self, timestamp: str, fullTransactions: bool, chain_id: Optional[int] = None) -> Any:
        """Returns the block closest to the given Unix timestamp (Erigon extension)."""
        return await self._send("erigon_getBlockByTimestamp", [timestamp, fullTransactions], chain_id=chain_id)

    async def erigon_get_header_by_number(self, blockNumber: str, chain_id: Optional[int] = None) -> Any:
        """Returns the block header for a given block number without the full body (Erigon extension)."""
        return await self._send("erigon_getHeaderByNumber", [blockNumber], chain_id=chain_id)

    async def erigon_forks(self, chain_id: Optional[int] = None) -> Any:
        """Returns a list of known network forks and the block numbers at which they occurred (Erigon extension)."""
        return await self._send("erigon_forks", [], chain_id=chain_id)

    async def erigon_node_info(self, chain_id: Optional[int] = None) -> Any:
        """Returns information about the Erigon node (version, ports, protocols)."""
        return await self._send("erigon_nodeInfo", [], chain_id=chain_id)
