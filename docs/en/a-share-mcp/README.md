# A-Share Quote MCP Server

[中文版](../../../a-share-mcp/README.md)

> Let AI assistants query A-share real-time quotes, daily K-lines, low-price stocks, and sector heat — free public data source, zero API key, direct access from mainland China.

[![MCP](https://img.shields.io/badge/MCP-server-green)](https://modelcontextprotocol.io)

## 30-Second Overview

Say to your AI assistant "What is the price of Kweichow Moutai?", "Screen stocks under 10 CNY", or "How is the semiconductor sector doing?" — it will automatically call this Server's tools.

```
User: Check the real-time quote for sh600519
Assistant: [calls get_realtime_quote] -> Kweichow Moutai, price 1688.00, +1.08%, P/E 30.5 ...
```

## Capabilities

| Type | Name | Purpose |
|---|---|---|
| Tool | `get_realtime_quote` | Real-time quote: price, change, volume, P/E, P/B |
| Tool | `get_daily_kline` | Forward-adjusted daily K-line (1-320 days) |
| Tool | `filter_low_price_stocks` | Screen low-price stocks from candidates |
| Tool | `get_sector_heat` | Heat of 8 sectors (by representative stock change) |
| Resource | `ashare://hot-list` | Curated watch-list summary |
| Prompt | `analyze_stock` | Stock analysis prompt template |

## Install & Connect

```bash
pip install "mcp[cli]" fastmcp requests
```

Local setup for Claude Code / Cursor:

```bash
claude mcp add a-share -- python /absolute/path/a-share-mcp/server.py
```

Debug with MCP Inspector:

```bash
npx @modelcontextprotocol/inspector python a-share-mcp/server.py
```

Remote deployment (SSE):

```bash
python server.py --transport sse   # 0.0.0.0:8000
```

## Parameters (Bilingual)

| Parameter | Type | Required | Default | Example | Description |
|---|---|---|---|---|---|
| `symbol` | string | yes | — | `sh600519` / `000858.SZ` | 6-digit code, sh/sz prefix, or .SH/.SZ suffix |
| `days` | int | no | 60 | `60` | K-line days, 1-320 |
| `symbols` | string[] | yes | — | `["sh600519","sz000001"]` | Candidate code list |
| `max_price` | float | no | 10.0 | `10.0` | Low-price ceiling (inclusive) |
| `sector` | string | no | empty | `银行` | Leave empty for all sectors |

Available sectors: `银行` (banking), `白酒` (baijiu), `证券` (securities), `半导体` (semiconductor), `新能源车` (EV), `医药` (pharma), `地产` (real estate), `科技` (tech).

## Return Fields

`get_realtime_quote` returns (missing fields become 0 or empty; errors return `{"error": "..."}` without a stack trace):

| Field | Meaning | Field | Meaning |
|---|---|---|---|
| `symbol` / `code` / `name` | symbol / pure code / name | `price` | current price |
| `prev_close` / `open` | previous close / open | `change` / `change_pct` | change / change (%) |
| `high` / `low` | high / low | `volume_hand` | volume (lots) |
| `amount_wan` / `turnover_pct` | turnover (10k CNY) / turnover rate (%) | `pe` / `pb` | P/E / P/B |
| `market_cap` | market cap | `time` | quote timestamp |

## Free Quota & Data Source

- Tencent free public quote APIs `qt.gtimg.cn` (GBK, `~`-separated) and `web.ifzq.gtimg.cn` (JSON).
- **Zero API key, no paid quota, direct access from mainland China**; read-only queries only, no trading endpoints.
- Quotes are delayed ~15 minutes, for reference only, **not investment advice**.

## Tests

```bash
pytest -q        # all mocked, no internet
```

## Listing

Apify / MCPize / Agensi configs are in the `listing/` directory of the repository; the pre-launch 6-point checklist is in `listing/PRE_LAUNCH_CHECKLIST.md`.
