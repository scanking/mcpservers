# JSON / 文本工具箱 MCP Server（练手作品）

[English](../docs/en/portfolio-utils-mcp/README.md)

> 零依赖、零网络的多 Tool + Resource + Prompt 示例，展示 MCP Server 最小完整结构。

## 能力

| 类型 | 名称 |
|---|---|
| Tool | `json_minify` / `json_pretty` / `regex_extract` / `word_wrap` |
| Resource | `utils://cheatsheet` |
| Prompt | `clean_data_prompt` |

参数均带格式与示例，中英双语。运行 `python server.py`（stdio）或 `--transport sse`（远程）。

## 测试
`pytest -q`（6 项，无网络）。
