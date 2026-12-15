# 哈希与编码 MCP Server

[English](../docs/en/crypto-utils-mcp/README.md)

> 让 AI 助手计算文本哈希、做 base64/url/hex 编解码——纯标准库，零依赖、零网络、零 API Key。

## 能力

| 类型 | 名称 | 作用 |
|---|---|---|
| Tool | `hash_text_tool` | 文本哈希（md5/sha1/sha256/sha512） |
| Tool | `encode_text_tool` | 编码（base64/url/hex） |
| Tool | `decode_text_tool` | 解码（base64/url/hex） |
| Tool | `list_algorithms` | 列出支持的算法 |
| Resource | `crypto://algorithms` | 算法速查表 |
| Prompt | `crypto_prompt` | 哈希/编码提示词模板 |

## 参数

| 参数 | 类型 | 示例 | 说明 |
|---|---|---|---|
| `text` | string | `hello` | 原文 |
| `algo` | string | `sha256` | md5 / sha1 / sha256 / sha512 |
| `encoding` | string | `base64` | base64 / url / hex |
| `payload` | string | `aGVsbG8=` | 编码后的文本 |

解码失败或不支持的算法返回 `{"error": "..."}`，不抛栈。

> 哈希仅用于校验/指纹场景，**不用于密码存储**。

## 安装与接入

```bash
pip install "mcp[cli]" fastmcp
claude mcp add crypto-utils -- python /绝对路径/crypto-utils-mcp/server.py
npx @modelcontextprotocol/inspector python crypto-utils-mcp/server.py
```

运行 `python server.py`（stdio）或 `--transport sse`（远程）。

## 测试

`pytest -q`（6 项，纯本地无网络）。
