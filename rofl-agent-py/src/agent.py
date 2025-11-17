"""Main ROFL Agent - Event listener and processor (AsyncWeb3 version)"""
import asyncio
import logging
import sys
from typing import Set
from web3 import AsyncWeb3
from eth_account import Account

from .config import Config
from .evaluator import fetch_weather, compute_sum, compute_score

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Set our agent logger to DEBUG, but silence noisy libraries
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Silence noisy web3 loggers
logging.getLogger('web3').setLevel(logging.WARNING)
logging.getLogger('web3.RequestManager').setLevel(logging.WARNING)
logging.getLogger('web3.providers').setLevel(logging.WARNING)
logging.getLogger('websockets').setLevel(logging.WARNING)

# Minimal ABI - only the functions and events we need
CONTRACT_ABI = [
    # Events
    {
        "anonymous": False,
        "inputs": [
            {"indexed": True, "name": "id", "type": "uint256"},
            {"indexed": True, "name": "submitter", "type": "address"},
            {"indexed": False, "name": "city", "type": "string"},
            {"indexed": False, "name": "a", "type": "int256"},
            {"indexed": False, "name": "b", "type": "int256"},
            {"indexed": False, "name": "timestamp", "type": "uint256"}
        ],
        "name": "RoflSubmissionRequested",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [
            {"indexed": True, "name": "id", "type": "uint256"},
            {"indexed": True, "name": "submitter", "type": "address"},
            {"indexed": False, "name": "message", "type": "string"},
            {"indexed": False, "name": "timestamp", "type": "uint256"}
        ],
        "name": "HelloRequestReceived",
        "type": "event"
    },
    # Functions
    {
        "inputs": [
            {"name": "id", "type": "uint256"},
            {"name": "score", "type": "int256"}
        ],
        "name": "recordRoflResult",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"name": "id", "type": "uint256"}
        ],
        "name": "helloResponse",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"name": "id", "type": "uint256"}
        ],
        "name": "getSubmission",
        "outputs": [
            {
                "components": [
                    {"name": "submitter", "type": "address"},
                    {"name": "city", "type": "string"},
                    {"name": "a", "type": "int256"},
                    {"name": "b", "type": "int256"},
                    {"name": "trx_type", "type": "uint8"},
                    {"name": "timestamp", "type": "uint256"},
                    {"name": "processed", "type": "bool"},
                    {"name": "score", "type": "int256"}
                ],
                "name": "",
                "type": "tuple"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [
            {"name": "id", "type": "uint256"}
        ],
        "name": "getHelloRequest",
        "outputs": [
            {
                "components": [
                    {"name": "submitter", "type": "address"},
                    {"name": "message", "type": "string"},
                    {"name": "timestamp", "type": "uint256"},
                    {"name": "responded", "type": "bool"}
                ],
                "name": "",
                "type": "tuple"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    }
]


class ROFLAgent:
    """ROFL Agent for processing submissions and hello requests (AsyncWeb3)"""

    def __init__(self):
        """Initialize the ROFL agent"""
        logger.info("=" * 80)
        logger.info("🚀 PYTHON ROFL AGENT STARTING (AsyncWeb3)")
        logger.info("=" * 80)

        # Validate configuration
        try:
            Config.validate()
            Config.log_config(logger)
        except ValueError as e:
            logger.error(f"❌ Configuration error: {e}")
            sys.exit(1)

        # Track processing submissions (deduplication)
        self.processing: Set[int] = set()

        # Setup wallet
        self.setup_wallet()

        # Web3 instances will be initialized in async context (main function)
        self.w3 = None
        self.contract = None
        self.contract_address = None

    def setup_wallet(self):
        """Setup wallet from private key"""
        logger.info("[Setup] Loading wallet...")

        try:
            # Remove 0x prefix if present
            private_key = Config.AGENT_PRIVATE_KEY
            if private_key.startswith('0x'):
                private_key = private_key[2:]

            self.account = Account.from_key(private_key)
            logger.info(f"[Setup] ✅ Wallet address: {self.account.address}")

        except Exception as e:
            logger.error(f"❌ Failed to load wallet: {e}")
            sys.exit(1)

    async def setup_contract(self):
        """Setup contract instance"""
        logger.info("[Setup] Initializing contract...")

        self.contract_address = AsyncWeb3.to_checksum_address(Config.CONTRACT_ADDRESS)

        # Contract instance
        self.contract = self.w3.eth.contract(
            address=self.contract_address,
            abi=CONTRACT_ABI
        )

        logger.info(f"[Setup] ✅ Contract address: {self.contract_address}")
        logger.debug(f"[Setup] Contract ABI loaded with {len(CONTRACT_ABI)} items")

    async def handle_rofl_submission(self, event):
        """
        Handle RoflSubmissionRequested event (Type 2)

        Args:
            event: Web3 event object
        """
        args = event['args']
        submission_id = args['id']
        submitter = args['submitter']
        city = args['city']
        a = args['a']
        b = args['b']

        logger.info("=" * 80)
        logger.info(f"📨 ROFL SUBMISSION EVENT RECEIVED")
        logger.info("=" * 80)
        logger.info(f"  Submission ID: {submission_id}")
        logger.info(f"  Submitter:     {submitter}")
        logger.info(f"  City:          {city}")
        logger.info(f"  a:             {a}")
        logger.info(f"  b:             {b}")
        logger.info(f"  Block:         {event['blockNumber']}")
        logger.info(f"  Tx Hash:       {event['transactionHash'].hex()}")
        logger.info("=" * 80)

        # Deduplication check
        if submission_id in self.processing:
            logger.debug(f"[Process] Submission {submission_id} already being processed, skipping")
            return

        self.processing.add(submission_id)

        try:
            import time
            start_time = time.time()

            # Step 1: Fetch weather (sync operation in async context)
            logger.info(f"[Process] Step 1/4: Fetching weather for {city}...")
            # Run sync fetch_weather in executor to avoid blocking
            loop = asyncio.get_event_loop()
            temperature = await loop.run_in_executor(
                None,
                fetch_weather,
                city,
                Config.WEATHER_API_KEY
            )

            if temperature is None:
                logger.error(f"❌ Failed to fetch weather for {city}")
                return

            # Step 2: Compute sum
            logger.info(f"[Process] Step 2/4: Computing sum...")
            sum_value = compute_sum(a, b)

            # Step 3: Compute score
            logger.info(f"[Process] Step 3/4: Computing final score...")
            score = compute_score(temperature, sum_value)

            # Step 4: Submit result to contract
            logger.info(f"[Process] Step 4/4: Submitting result to contract...")
            await self.submit_rofl_result(submission_id, score)

            duration = time.time() - start_time
            logger.info("=" * 80)
            logger.info(f"✅ SUBMISSION {submission_id} COMPLETED in {duration:.2f}s")
            logger.info("=" * 80)

        except Exception as e:
            logger.error(f"❌ Error processing submission {submission_id}: {str(e)}", exc_info=True)

        finally:
            # Remove from processing set after a short delay
            await asyncio.sleep(1)
            self.processing.discard(submission_id)

    async def submit_rofl_result(self, submission_id: int, score: int):
        """
        Submit ROFL evaluation result to contract

        Args:
            submission_id: Submission ID
            score: Computed score
        """
        logger.info(f"[Transaction] Preparing recordRoflResult({submission_id}, {score})")

        try:
            # Get nonce
            nonce = await self.w3.eth.get_transaction_count(self.account.address)
            gas_price = await self.w3.eth.gas_price

            # Build transaction
            transaction = await self.contract.functions.recordRoflResult(
                submission_id,
                score
            ).build_transaction({
                'from': self.account.address,
                'nonce': nonce,
                'gas': 200000,  # Estimate
                'gasPrice': gas_price,
            })

            logger.debug(f"[Transaction] Built transaction: nonce={transaction['nonce']}, gas={transaction['gas']}")

            # Sign transaction
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.account.key)
            logger.debug(f"[Transaction] Transaction signed")

            # Send transaction
            tx_hash = await self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            logger.info(f"[Transaction] ✅ Transaction sent: {tx_hash.hex()}")

            # Wait for receipt
            logger.info(f"[Transaction] Waiting for confirmation...")
            receipt = await self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            logger.info(f"[Transaction] ✅ Transaction confirmed!")
            logger.info(f"[Transaction]    Block:      {receipt['blockNumber']}")
            logger.info(f"[Transaction]    Gas used:   {receipt['gasUsed']}")
            logger.info(f"[Transaction]    Status:     {'SUCCESS' if receipt['status'] == 1 else 'FAILED'}")

            if receipt['status'] != 1:
                logger.error(f"❌ Transaction failed! Check explorer for details.")

        except Exception as e:
            logger.error(f"❌ Failed to submit result: {str(e)}", exc_info=True)
            raise

    async def handle_hello_request(self, event):
        """
        Handle HelloRequestReceived event (Type 3)

        Args:
            event: Web3 event object
        """
        args = event['args']
        request_id = args['id']
        submitter = args['submitter']
        message = args['message']

        logger.info("=" * 80)
        logger.info(f"👋 HELLO REQUEST EVENT RECEIVED")
        logger.info("=" * 80)
        logger.info(f"  Request ID:    {request_id}")
        logger.info(f"  Submitter:     {submitter}")
        logger.info(f"  Message:       {message}")
        logger.info(f"  Block:         {event['blockNumber']}")
        logger.info(f"  Tx Hash:       {event['transactionHash'].hex()}")
        logger.info("=" * 80)

        # Deduplication check
        if request_id in self.processing:
            logger.debug(f"[Process] Hello request {request_id} already being processed, skipping")
            return

        self.processing.add(request_id)

        try:
            import time
            start_time = time.time()

            # Send hello response
            logger.info(f"[Process] Sending hello response...")
            await self.send_hello_response(request_id)

            duration = time.time() - start_time
            logger.info("=" * 80)
            logger.info(f"✅ HELLO REQUEST {request_id} COMPLETED in {duration:.2f}s")
            logger.info("=" * 80)

        except Exception as e:
            logger.error(f"❌ Error processing hello request {request_id}: {str(e)}", exc_info=True)

        finally:
            # Remove from processing set after a short delay
            await asyncio.sleep(1)
            self.processing.discard(request_id)

    async def send_hello_response(self, request_id: int):
        """
        Send hello response to contract

        Args:
            request_id: Hello request ID
        """
        logger.info(f"[Transaction] Preparing helloResponse({request_id})")

        try:
            # Get nonce
            nonce = await self.w3.eth.get_transaction_count(self.account.address)
            gas_price = await self.w3.eth.gas_price

            # Build transaction
            transaction = await self.contract.functions.helloResponse(
                request_id
            ).build_transaction({
                'from': self.account.address,
                'nonce': nonce,
                'gas': 200000,  # Estimate
                'gasPrice': gas_price,
            })

            logger.debug(f"[Transaction] Built transaction: nonce={transaction['nonce']}, gas={transaction['gas']}")

            # Sign transaction
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.account.key)
            logger.debug(f"[Transaction] Transaction signed")

            # Send transaction
            tx_hash = await self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            logger.info(f"[Transaction] ✅ Transaction sent: {tx_hash.hex()}")

            # Wait for receipt
            logger.info(f"[Transaction] Waiting for confirmation...")
            receipt = await self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            logger.info(f"[Transaction] ✅ Transaction confirmed!")
            logger.info(f"[Transaction]    Block:      {receipt['blockNumber']}")
            logger.info(f"[Transaction]    Gas used:   {receipt['gasUsed']}")
            logger.info(f"[Transaction]    Status:     {'SUCCESS' if receipt['status'] == 1 else 'FAILED'}")
            logger.info(f"[Transaction] 🎉 ROFL App ID will be visible in HelloResponseReceived event on explorer")

            if receipt['status'] != 1:
                logger.error(f"❌ Transaction failed! Check explorer for details.")

        except Exception as e:
            logger.error(f"❌ Failed to send hello response: {str(e)}", exc_info=True)
            raise

    async def listen_for_events(self):
        """Start listening for contract events using polling"""
        logger.info("=" * 80)
        logger.info("🎧 STARTING EVENT LISTENERS (Block Polling)")
        logger.info("=" * 80)

        logger.info("✅ Listening for RoflSubmissionRequested events")
        logger.info("✅ Listening for HelloRequestReceived events")
        logger.info("=" * 80)
        logger.info("⏳ Waiting for events... (Press Ctrl+C to stop)")
        logger.info("=" * 80)

        last_processed_block = await self.w3.eth.block_number
        logger.info(f"[Polling] Starting from block: {last_processed_block}")

        try:
            while True:
                try:
                    # Get current block number
                    current_block = await self.w3.eth.block_number

                    # Check if there are new blocks to process
                    if current_block > last_processed_block:
                        # Process all new blocks
                        for block_num in range(last_processed_block + 1, current_block + 1):
                            # Only log every 10th block to reduce noise
                            if block_num % 10 == 0:
                                logger.info(f"[Block] Monitoring... Current block: {block_num}")

                            # Get events from this block
                            await self.process_block_events(block_num)

                        last_processed_block = current_block

                    # Wait before next poll (2 seconds - Sapphire has ~6 second blocks)
                    await asyncio.sleep(2)

                except asyncio.CancelledError:
                    raise

                except Exception as e:
                    logger.error(f"❌ Error in polling loop: {str(e)}", exc_info=True)
                    await asyncio.sleep(5)

        except asyncio.CancelledError:
            # Clean shutdown on Ctrl+C
            logger.info("\n" + "=" * 80)
            logger.info("🛑 Shutting down ROFL agent...")
            logger.info("=" * 80)
            return

        except Exception as e:
            logger.error(f"❌ Error in event listener: {str(e)}", exc_info=True)
            raise

    async def process_block_events(self, block_number: int):
        """
        Process events from a specific block

        Args:
            block_number: Block number to check for events
        """
        try:
            # Get RoflSubmissionRequested events (use snake_case for AsyncWeb3)
            rofl_events = await self.contract.events.RoflSubmissionRequested.get_logs(
                from_block=block_number,
                to_block=block_number
            )

            if rofl_events:
                logger.info(f"[Block {block_number}] Found {len(rofl_events)} ROFL submission event(s)")

            for event in rofl_events:
                # Process in background to not block event loop
                asyncio.create_task(self.handle_rofl_submission(event))

            # Get HelloRequestReceived events (use snake_case for AsyncWeb3)
            hello_events = await self.contract.events.HelloRequestReceived.get_logs(
                from_block=block_number,
                to_block=block_number
            )

            if hello_events:
                logger.info(f"[Block {block_number}] Found {len(hello_events)} Hello request event(s)")

            for event in hello_events:
                # Process in background to not block event loop
                asyncio.create_task(self.handle_hello_request(event))

        except Exception as e:
            logger.error(f"[Block] Error checking block {block_number} for events: {str(e)}", exc_info=True)


async def main():
    """Main entry point (async)"""

    # Immediate startup banner with print (bypasses logging system for visibility)
    print("\n" + "=" * 80, flush=True)
    print("🚀 ROFL AGENT PYTHON CONTAINER STARTED!", flush=True)
    print("=" * 80 + "\n", flush=True)

    try:
        logger.info("=" * 80)
        logger.info("🚀 ROFL Agent Starting...")
        logger.info(f"📋 Contract: {Config.CONTRACT_ADDRESS}")
        logger.info(f"📋 Agent:    {Config.AGENT_ADDRESS}")
        logger.info(f"📋 RPC:      {Config.HTTP_RPC_URL}")
        logger.info("=" * 80)

        # Initialize agent (non-async setup)
        agent = ROFLAgent()

        # Use HTTP provider for polling (more stable than WebSocket)
        logger.info("[Setup] Initializing AsyncWeb3 with HTTP provider...")
        logger.debug(f"[Setup] Connecting to HTTP RPC: {Config.HTTP_RPC_URL}")

        from web3.providers import AsyncHTTPProvider
        # HTTP provider doesn't use async with, just instantiate directly
        agent.w3 = AsyncWeb3(AsyncHTTPProvider(Config.HTTP_RPC_URL))

        # Test connection
        logger.debug("[Setup] Testing connection with eth_blockNumber request...")
        block_number = await agent.w3.eth.block_number
        logger.info(f"[Setup] ✅ Connected successfully! Current block: {block_number}")

        # Log network info
        chain_id = await agent.w3.eth.chain_id
        gas_price = await agent.w3.eth.gas_price
        logger.info(f"[Setup] ✅ Connected to chain ID: {chain_id}")
        logger.info(f"[Setup] ✅ Current block number: {block_number}")
        logger.info(f"[Setup] ✅ Gas price: {AsyncWeb3.from_wei(gas_price, 'gwei')} gwei")

        # Check wallet balance
        balance_wei = await agent.w3.eth.get_balance(agent.account.address)
        balance_eth = AsyncWeb3.from_wei(balance_wei, 'ether')
        logger.info(f"[Setup] ✅ Wallet balance: {balance_eth} TEST")

        if balance_wei == 0:
            logger.warning("⚠️  WARNING: Wallet has zero balance! Get TEST tokens from faucet.")

        # Setup contract
        await agent.setup_contract()

        logger.info("=" * 80)
        logger.info("✅ ROFL AGENT FULLY INITIALIZED")
        logger.info("=" * 80)

        # Start listening for events
        await agent.listen_for_events()

    except KeyboardInterrupt:
        # KeyboardInterrupt handled gracefully by listen_for_events
        pass

    except Exception as e:
        logger.error(f"❌ Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)

    # Clean exit
    logger.info("👋 ROFL agent stopped")
    sys.exit(0)


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
