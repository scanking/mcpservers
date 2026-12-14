# Self-Check Execution Record

[中文版](../../../docs/SELF_CHECK.md)

Date: 2026-12-14
Environment: Windows 11 / Python 3.12.1 / fastmcp 4.2.9 / pytest

## Dependency Installation

```
pip install fastmcp requests pytest
-> Successfully installed fastmcp-4.2.9 mcp-2.3.0 requests ...
```

## Test Execution

```
pytest -q a-share-mcp/tests                 -> 8 passed
pytest -q enterprise-readonly-mcp/tests     -> 7 passed
pytest -q portfolio-utils-mcp/tests         -> 6 passed
pytest -q portfolio-currency-mcp/tests      -> 5 passed
Total 26 passed (all mocked, no network dependency)
```

## FastMCP Registry Verification (FastMCP 4.x uses list_tools/list_resources/list_prompts)

```
a-share-mcp:
  TOOLS:     get_realtime_quote, get_daily_kline, filter_low_price_stocks, get_sector_heat
  RESOURCES: ashare://hot-list
  PROMPTS:   analyze_stock

enterprise-readonly-mcp:
  TOOLS:     query_readonly_tool, list_allowed_tables, prepare_write_tool, execute_write_tool
  PROMPTS:   enterprise_report
```

## 6-Point Checklist Verification

1. Clean venv: created an empty directory + venv + `pip install -r requirements.txt` + `pytest -q`, result 26 passed (pass).
2. Legal data sources: all free public / read-only ✅
3. No local path dependencies: only `__file__` relative location ✅
4. README conversion page: all 4 READMEs present ✅
5. Privacy & logging: no collection, no plaintext logs ✅
6. Pricing strategy: free / $3 for traction, with price-raise path noted ✅

## Service Run Verification (2026-12-14, FastMCP Client + PythonStdioTransport end-to-end)

All four Servers were launched and connected via stdio successfully:
- a-share-mcp: tools=4, resources=1, prompts=1
- enterprise-readonly-mcp: tools=4, resources=0, prompts=1
- portfolio-utils-mcp: tools=4, resources=1, prompts=1
- portfolio-currency-mcp: tools=2, resources=1, prompts=1

Actual tool calls:
- `json_minify` -> `{"a":1,"b":[2,3]}`; `regex_extract` -> 3 matches ✅
- `list_allowed_tables` -> 3-table dictionary; `query_readonly_tool` -> returns Acme; write rejected ✅
- `get_realtime_quote('sh600519')` -> Kweichow Moutai price 1539.8 (live quote, direct access) ✅
- `get_sector_heat('银行')` -> ICBC -1.68% ✅
- `convert_currency(100, USD, CNY)` -> 668.7954 ✅

Bug found and fixed during verification: the sqlite in-memory connection defaults to `check_same_thread=True`, and FastMCP 4.x calls tools in a separate thread, causing a cross-thread error; changed to `check_same_thread=False` in `store.py`, re-tested successfully.

## Issues Fixed During Development

- Quote field position drift: changed to dynamic location anchored on the 14-digit timestamp, avoiding field misalignment after API version upgrades.
- Code format normalization: support `.SH/.SZ` suffixes (strip dot, regex recognize suffix), fixed `000858.SZ` parsing.
- Batch query ordering: changed to a normalized-code-to-input-slot mapping, ensuring return order matches input.
- Enterprise JOIN whitelist validation: covers table extraction from both FROM and JOIN clauses.

## Outside Software Delivery Scope (to be executed by the owner)

- D8 Upwork / Programmer Inn Profile registration and listing.
- D12-D14 proposal submission and client communication.
- D15-D18 platform account registration, tax, and actual publishing.
- D19-D21 technical article publishing and SEO.
- D22-D27 first-order contract, payment collection, and delivery communication.
