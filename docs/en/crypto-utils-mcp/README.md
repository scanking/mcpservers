# Hash & Encoding MCP Server

[中文版](../../../crypto-utils-mcp/README.md)

> Let AI assistants hash text and do base64/url/hex encoding — pure standard library, zero dependencies, zero network, zero API key.

## Capabilities

| Type | Name | Purpose |
|---|---|---|
| Tool | `hash_text_tool` | Text hash (md5/sha1/sha256/sha512) |
| Tool | `encode_text_tool` | Encode (base64/url/hex) |
| Tool | `decode_text_tool` | Decode (base64/url/hex) |
| Tool | `list_algorithms` | List supported algorithms |
| Resource | `crypto://algorithms` | Algorithm cheatsheet |
| Prompt | `crypto_prompt` | Hash/encode prompt template |

## Parameters

| Parameter | Type | Example | Description |
|---|---|---|---|
| `text` | string | `hello` | Plain text |
| `algo` | string | `sha256` | md5 / sha1 / sha256 / sha512 |
| `encoding` | string | `base64` | base64 / url / hex |
| `payload` | string | `aGVsbG8=` | Encoded text |

Decode failures or unsupported algorithms return `{"error": "..."}` without a stack trace.

> Hashes are for checksum/fingerprint use only, **not for password storage**.

## Install & Connect

```bash
pip install "mcp[cli]" fastmcp
claude mcp add crypto-utils -- python /absolute/path/crypto-utils-mcp/server.py
npx @modelcontextprotocol/inspector python crypto-utils-mcp/server.py
```

Run `python server.py` (stdio) or `--transport sse` (remote).

## Tests

`pytest -q` (6 items, pure local, no network).
