# Currency Conversion MCP Server (Practice Work)

[中文版](../../../portfolio-currency-mcp/README.md)

> Free public exchange-rate API, zero API key; falls back to approximate reference rates (clearly labeled) when live fetch fails.

## Capabilities

| Type | Name |
|---|---|
| Tool | `convert_currency` / `list_currencies` |
| Resource | `currency://rates` |
| Prompt | `currency_report` |

Supports USD / CNY / EUR / JPY / GBP / HKD / KRW. Rates fluctuate in real time, for reference only.

## Tests

`pytest -q` (5 items, all mocked, offline).
