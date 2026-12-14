# JSON / Text Toolbox MCP Server (Practice Work)

[中文版](../../../portfolio-utils-mcp/README.md)

> A zero-dependency, zero-network example of a multi-tool + resource + prompt Server — the minimal complete MCP Server structure.

## Capabilities

| Type | Name |
|---|---|
| Tool | `json_minify` / `json_pretty` / `regex_extract` / `word_wrap` |
| Resource | `utils://cheatsheet` |
| Prompt | `clean_data_prompt` |

All parameters include formats and examples, bilingual Chinese/English. Run `python server.py` (stdio) or `--transport sse` (remote).

## Tests

`pytest -q` (6 items, offline).
