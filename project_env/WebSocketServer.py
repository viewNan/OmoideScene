import asyncio
import websockets

async def handler(websocket, path):
    try:
        async for message in websocket:
            print(f"Received message: {message}")
            await websocket.send(f"Echo: {message}")
    except websockets.ConnectionClosed:
        print("Connection closed")

async def main():
    async with websockets.serve(handler, 'localhost', 6789):
        print("WebSocket server is running at ws://localhost:6789")
        await asyncio.Future()  # 这会使服务器持续运行

if __name__ == '__main__':
    asyncio.run(main())
