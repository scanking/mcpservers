# Unit Conversion MCP Server

[中文版](../../../unit-converter-mcp/README.md)

> Let AI assistants convert length, weight, and temperature units — pure local computation, zero dependencies, zero network, zero API key.

## Capabilities

| Type | Name | Purpose |
|---|---|---|
| Tool | `convert_unit` | Convert units (length / weight / temperature) |
| Tool | `list_categories` | List supported categories |
| Tool | `list_units` | List unit symbols in a category |
| Resource | `units://categories` | Category and unit cheatsheet |
| Prompt | `unit_conversion_prompt` | Conversion prompt template |

## Supported Units

| Category | Unit symbols |
|---|---|
| `length` | mm, cm, m, km, in, ft, yd, mi |
| `weight` | mg, g, kg, t, oz, lb |
| `temperature` | c, f, k |

## Parameters

| Parameter | Type | Example | Description |
|---|---|---|---|
| `value` | float | `100` | Numeric value |
| `from_unit` | string | `cm` / `kg` / `c` | Source unit symbol |
| `to_unit` | string | `m` / `lb` / `f` | Target unit symbol |
| `category` | string | `length` | Category parameter for `list_units` |

Cross-category conversions (e.g. kg->m) return `{"error": "..."}` without a stack trace.

## Install & Connect

```bash
pip install "mcp[cli]" fastmcp
claude mcp add unit-converter -- python /absolute/path/unit-converter-mcp/server.py
npx @modelcontextprotocol/inspector python unit-converter-mcp/server.py
```

Run `python server.py` (stdio) or `--transport sse` (remote).

## Tests

`pytest -q` (7 items, pure local, no network).
