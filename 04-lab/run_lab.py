"""Helper script to run local MCP server, run verification, and start ADK Web UI.

Uses environment variables from mcp-client/.env.
"""

import os
import subprocess
import sys
import time

def load_env_values(env_path):
    """Simple parser for .env file since dotenv might not be in the global interpreter environment."""
    values = {}
    if not os.path.exists(env_path):
        return values
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, val = line.split("=", 1)
                values[key.strip()] = val.strip().strip('"').strip("'")
    return values

def main():
    # Detect folders
    if not os.path.exists("mcp-client") or not os.path.exists("mcp-server"):
        print("❌ Please run this script from the '04-lab' directory.")
        return 1

    client_env_path = os.path.join("mcp-client", ".env")
    env_vars = load_env_values(client_env_path)

    # Merge with current environment
    run_env = os.environ.copy()
    run_env.update(env_vars)

    # Handle key naming discrepancy dynamically
    if "WEATHER_API_KEY" in run_env and "WEATHERAPI_KEY" not in run_env:
        run_env["WEATHERAPI_KEY"] = run_env["WEATHER_API_KEY"]

    # Force local connection configurations
    run_env["MCP_SERVER_URL"] = "http://localhost:8085/mcp"
    run_env["PORT"] = "8085"
    run_env["PYTHONIOENCODING"] = "utf-8"

    print("🚀 Starting local MCP Server (port 8085) in the background...")
    server_cmd = [sys.executable, os.path.join("mcp-server", "weather.py")]
    
    server_proc = subprocess.Popen(
        server_cmd,
        env=run_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Wait for server startup
    time.sleep(3)

    # Check if server process failed immediately
    if server_proc.poll() is not None:
        print("❌ Local MCP Server failed to start:")
        stdout, stderr = server_proc.communicate()
        print(stderr or stdout)
        return 1

    try:
        print("\n🔍 Running verification script in mcp-client...")
        # Run verify_setup.py inside mcp-client
        verify_proc = subprocess.run(
            [sys.executable, "verify_setup.py"],
            cwd="mcp-client",
            env=run_env,
        )
        
        if verify_proc.returncode != 0:
            print("❌ Verification checks failed. Stopping.")
            return 1

        print("\n🎉 Verification Succeeded!")
        print("🚀 Starting Google ADK Web UI...")
        print("👉 Access the chat UI: http://localhost:8000")
        print("👉 Select 'weather_agent' in the top-right select box.")
        print("Press Ctrl+C in this terminal to stop both the agent and the server.")

        # Start ADK web
        subprocess.run(
            ["uv", "run", "adk", "web"],
            cwd="mcp-client",
            env=run_env,
        )

    except KeyboardInterrupt:
        print("\n🛑 Shutting down gracefully...")
    finally:
        print("🛑 Terminating local MCP server...")
        server_proc.terminate()
        try:
            server_proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server_proc.kill()
        print("👋 Done!")

if __name__ == "__main__":
    sys.exit(main())
