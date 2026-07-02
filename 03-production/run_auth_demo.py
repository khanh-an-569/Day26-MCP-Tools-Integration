"""Helper script to run both auth_server.py and auth_client.py together.

Starts auth_server.py as a subprocess, runs the client logic, and cleans up.
"""

import asyncio
import subprocess
import sys
import time
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://127.0.0.1:8000/mcp"
TOKEN = "dev-token-abc123"

async def run_client() -> None:
    print("⏳ Connecting to secure MCP server...")
    http_client = httpx.AsyncClient(
        headers={"Authorization": f"Bearer {TOKEN}"},
    )

    async with http_client:
        async with streamable_http_client(SERVER_URL, http_client=http_client) as (
            read,
            write,
            _get_session_id,
        ):
            async with ClientSession(read, write) as session:
                await session.initialize()

                tools = await session.list_tools()
                print("\n✅ Tools (authenticated successfully):")
                for t in tools.tools:
                    print(f"  - {t.name}: {t.description}")

                result = await session.call_tool("get_weather", {"city": "Hanoi"})
                print(f"\n📞 call_tool get_weather(city='Hanoi'):")
                print(f"  -> {result.content[0].text}\n")

def main():
    print("🚀 Starting auth_server.py in the background...")
    # Start the server as a background subprocess
    server_process = subprocess.Popen(
        [sys.executable, "auth_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    
    # Wait for the server to initialize
    time.sleep(2)
    
    try:
        asyncio.run(run_client())
    except Exception as e:
        print(f"❌ Client error: {e}")
    finally:
        print("🛑 Terminating auth_server.py...")
        server_process.terminate()
        server_process.wait()
        print("👋 Done!")

if __name__ == "__main__":
    main()
