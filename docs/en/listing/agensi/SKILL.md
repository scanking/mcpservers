---
name: a-share-quote
description: Query A-share real-time quotes, daily K-lines, low-price stock screening and sector heat. Free public data source, zero API key. 查询 A 股实时行情、日 K 线、低价股筛选与板块热度，免费公开数据源，零 API Key。
version: 0.1.0
pricing: 3
category: Finance
tags: [mcp, stock, a-share, finance, free, no-api-key]
---

# A-Share Quote Skill

Let AI assistants query A-share quotes: real-time price, change, daily K-line, low-price stocks, sector heat.

## Trigger

Use this Skill when the user says "check Kweichow Moutai quote", "screen stocks under 10 CNY", "how is the semiconductor sector".

## Tools

- `get_realtime_quote(symbol)`: real-time quote. Example `sh600519`.
- `get_daily_kline(symbol, days)`: forward-adjusted daily K-line, days 1-320.
- `filter_low_price_stocks(symbols, max_price)`: low-price screening.
- `get_sector_heat(sector)`: sector heat, leave empty for all.

## Return

Dictionary structure; errors returned as `{"error": "..."}`, no stack trace.

## Pricing

$3 (low price for traction, raise after accumulating reviews, upper range $3-$59).

## Disclaimer

Quotes are delayed ~15 minutes, for reference only, not investment advice.
