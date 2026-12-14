# MCP Server Portfolio (Dual-Track Monetization · Software Deliverables)

[中文版](../../README.md)

This directory contains the **software deliverables** for the "MCP Server customization + self-owned Server listing revenue share" plan.
Each subdirectory is a standalone runnable MCP Server, with a README conversion page, dependency list, and unit tests.

> Non-software actions such as marketing outreach, account registration, and payment/contracts are outside this delivery and must be performed by the owner.

## Portfolio Index

| Project | Scenario | Capabilities | Status |
|---|---|---|---|
| [a-share-mcp](../../a-share-mcp/) | A-share quotes (flagship) | 4 tools + 1 resource + 1 prompt | Runnable / tested |
| [enterprise-readonly-mcp](../../enterprise-readonly-mcp/) | Enterprise read-only queries (delivery template) | Read-only by default + write confirmation | Runnable / tested |
| [portfolio-utils-mcp](../../portfolio-utils-mcp/) | JSON / text toolbox (practice) | Multiple tools | Runnable / tested |
| [portfolio-currency-mcp](../../portfolio-currency-mcp/) | Currency conversion (practice, free public API) | Multiple tools + resource | Runnable / tested |

## Tech Stack

- Python 3.10+, `fastmcp` + `requests`
- Free public data sources, zero API keys, direct access from mainland China
- Local debugging via `stdio`, remote deployment via `sse`

## Quick Start

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
pytest -q                      # run all tests (no internet needed)
```

To try one Server (flagship as example):

```bash
npx @modelcontextprotocol/inspector python a-share-mcp/server.py
```

## Run Verification

End-to-end run verification was performed on every Server using the FastMCP client + `PythonStdioTransport`: launching a subprocess, establishing an MCP connection, calling tools, and checking responses.

### 1. Connection & registry (confirm the server starts)

```bash
python -c "
import asyncio
from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport

SERVERS = {
    'a-share-mcp': 'a-share-mcp/server.py',
    'enterprise-readonly-mcp': 'enterprise-readonly-mcp/server.py',
    'portfolio-utils-mcp': 'portfolio-utils-mcp/server.py',
    'portfolio-currency-mcp': 'portfolio-currency-mcp/server.py',
}

async def main():
    for name, script in SERVERS.items():
        async with Client(PythonStdioTransport(script)) as client:
            t = await client.list_tools()
            r = await client.list_resources()
            p = await client.list_prompts()
            print(f'{name}: tools={len(t)} resources={len(r)} prompts={len(p)}')

asyncio.run(main())
"
```

### 2. Actual tool calls

```bash
python -c "
import asyncio
from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport

async def call(script, tool, args):
    async with Client(PythonStdioTransport(script)) as client:
        r = await client.call_tool(tool, args)
        print(tool, '->', r.structured_content)

async def main():
    await call('a-share-mcp/server.py', 'get_realtime_quote', {'symbol':'sh600519'})
    await call('enterprise-readonly-mcp/server.py', 'query_readonly_tool', {'sql':'SELECT id,name FROM customers'})
    await call('portfolio-utils-mcp/server.py', 'json_minify', {'text':'{\"a\": 1}'})
    await call('portfolio-currency-mcp/server.py', 'convert_currency', {'amount':100,'from_currency':'USD','to_currency':'CNY'})

asyncio.run(main())
"
```

### 3. Verified Results

| Server | Connection | Example call |
|---|---|---|
| a-share-mcp | tools=4 / resources=1 / prompts=1 | Moutai price 1539.8, banking sector -1.68% (live quotes, direct access) |
| enterprise-readonly-mcp | tools=4 / resources=0 / prompts=1 | Data dictionary of 3 tables, read-only query returns records, writes rejected |
| portfolio-utils-mcp | tools=4 / resources=1 / prompts=1 | JSON minify and regex extraction correct |
| portfolio-currency-mcp | tools=2 / resources=1 / prompts=1 | 100 USD -> 668.7954 CNY |

> During verification, a sqlite cross-thread issue in the enterprise Server was fixed (`check_same_thread=False`). See the [English self-check record](docs/SELF_CHECK.md) (中文: [中文自检记录](../../docs/SELF_CHECK.md)).

## Listing & Delivery

- Listing configs: [listing/](../../listing/) (Apify / MCPize / Agensi)
- Pre-launch 6-point checklist: [PRE_LAUNCH_CHECKLIST.md](listing/PRE_LAUNCH_CHECKLIST.md) (中文: [中文清单](../../listing/PRE_LAUNCH_CHECKLIST.md))
- Self-check record: [SELF_CHECK.md](docs/SELF_CHECK.md) (中文: [中文记录](../../docs/SELF_CHECK.md))

## Design Principles (from the dev plan)

1. README at the very top — "the README is your conversion page", understandable in 30 seconds.
2. Only free public APIs; no paid keys, no brokerage trading endpoints.
3. One codebase listed on multiple platforms — near-zero marginal cost, channel diversification as risk hedge.
4. Write parameter formats + examples, bilingual Chinese/English, so Agents actually pick and use the tools.
