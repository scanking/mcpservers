# 单位换算 MCP Server

[English](../docs/en/unit-converter-mcp/README.md)

> 让 AI 助手换算长度、重量、温度——纯本地计算，零依赖、零网络、零 API Key。

## 能力

| 类型 | 名称 | 作用 |
|---|---|---|
| Tool | `convert_unit` | 单位换算（长度 / 重量 / 温度） |
| Tool | `list_categories` | 列出支持的类别 |
| Tool | `list_units` | 列出某类别的单位符号 |
| Resource | `units://categories` | 类别与单位速查表 |
| Prompt | `unit_conversion_prompt` | 换算提示词模板 |

## 支持的单位

| 类别 | 单位符号 |
|---|---|
| `length` | mm, cm, m, km, in, ft, yd, mi |
| `weight` | mg, g, kg, t, oz, lb |
| `temperature` | c, f, k |

## 参数

| 参数 | 类型 | 示例 | 说明 |
|---|---|---|---|
| `value` | float | `100` | 数值 |
| `from_unit` | string | `cm` / `kg` / `c` | 源单位符号 |
| `to_unit` | string | `m` / `lb` / `f` | 目标单位符号 |
| `category` | string | `length` | `list_units` 的类别参数 |

跨类别换算（如 kg→m）返回 `{"error": "..."}`，不抛栈。

## 安装与接入

```bash
pip install "mcp[cli]" fastmcp
claude mcp add unit-converter -- python /绝对路径/unit-converter-mcp/server.py
npx @modelcontextprotocol/inspector python unit-converter-mcp/server.py
```

运行 `python server.py`（stdio）或 `--transport sse`（远程）。

## 测试

`pytest -q`（7 项，纯本地无网络）。
