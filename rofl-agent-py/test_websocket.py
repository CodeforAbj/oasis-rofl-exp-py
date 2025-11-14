"""Test WebSocket connectivity to Sapphire testnet"""
import asyncio
import websockets

async def test_websocket():
    """Test basic WebSocket connection"""
    url = "wss://testnet.sapphire.oasis.io/ws"

    print(f"Testing WebSocket connection to: {url}")
    print("=" * 60)

    try:
        print("Attempting to connect...")
        async with websockets.connect(url) as websocket:
            print("[OK] WebSocket connected successfully!")

            # Send a simple JSON-RPC request
            print("\nSending test request (eth_blockNumber)...")
            await websocket.send('{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}')

            # Receive response
            response = await websocket.recv()
            print(f"[OK] Received response: {response}")

        print("\n" + "=" * 60)
        print("[SUCCESS] WebSocket endpoint is accessible!")
        print("=" * 60)
        return True

    except websockets.exceptions.InvalidStatusCode as e:
        print(f"[ERROR] Invalid status code: {e}")
        print(f"   The server returned: {e.status_code}")
        return False

    except websockets.exceptions.WebSocketException as e:
        print(f"[ERROR] WebSocket error: {e}")
        return False

    except ConnectionRefusedError:
        print("[ERROR] Connection refused - server may be down")
        return False

    except Exception as e:
        print(f"[ERROR] Unexpected error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_websocket())
    exit(0 if result else 1)
