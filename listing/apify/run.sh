#!/bin/sh
# Apify Actor 启动脚本：从 INPUT 读取 transport/port，启动 MCP Server
set -e
TRANSPORT="${APIFY_INPUT_TRANSPORT:-sse}"
PORT="${APIFY_INPUT_PORT:-8000}"
if [ "$TRANSPORT" = "sse" ]; then
  exec python /app/a-share-mcp/server.py --transport sse --port "$PORT"
else
  exec python /app/a-share-mcp/server.py
fi
