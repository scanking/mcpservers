# A 股行情 MCP Server

[English](../docs/en/a-share-mcp/README.md)

> 让 AI 助手直接查询 A 股实时行情、日 K 线、低价股与板块热度——免费公开数据源，零 API Key，国内直连。

[![MCP](https://img.shields.io/badge/MCP-server-green)](https://modelcontextprotocol.io)

## 30 秒看懂

对 AI 说「查一下贵州茅台现在多少钱」「帮我筛 10 元以下的股票」「半导体板块今天怎么样」，它会自动调用本 Server 的 Tool 返回结果。

```
用户：查一下 sh600519 的实时行情
助手：[调用 get_realtime_quote] → 贵州茅台 现价 1688.00，涨跌 +1.08%，市盈率 30.5 ...
```

## 能力一览

| 类型 | 名称 | 作用 |
|---|---|---|
| Tool | `get_realtime_quote` | 实时行情：现价、涨跌幅、成交量、市盈率、市净率 |
| Tool | `get_daily_kline` | 前复权日 K 线（1-320 天） |
| Tool | `filter_low_price_stocks` | 从候选代码里筛选低价股 |
| Tool | `get_sector_heat` | 8 大板块热度（代表股涨跌幅） |
| Resource | `ashare://hot-list` | 热门关注列表摘要 |
| Prompt | `analyze_stock` | 个股分析提示词模板 |

## 安装与接入

```bash
pip install "mcp[cli]" fastmcp requests
```

本地接入 Claude Code / Cursor：

```bash
claude mcp add a-share -- python /绝对路径/a-share-mcp/server.py
```

调试（MCP Inspector）：

```bash
npx @modelcontextprotocol/inspector python a-share-mcp/server.py
```

远程部署（SSE）：

```bash
python server.py --transport sse   # 0.0.0.0:8000
```

## 参数表（中英双语）

| 参数 | 类型 | 必填 | 默认 | 示例 | 说明 |
|---|---|---|---|---|---|
| `symbol` | string | 是 | — | `sh600519` / `000858.SZ` | 支持 6 位代码、sh/sz 前缀、.SH/.SZ 后缀 |
| `days` | int | 否 | 60 | `60` | K 线天数，1-320 |
| `symbols` | string[] | 是 | — | `["sh600519","sz000001"]` | 候选代码列表 |
| `max_price` | float | 否 | 10.0 | `10.0` | 低价股筛选上限（含） |
| `sector` | string | 否 | 空 | `银行` | 留空返回全部板块 |

板块可选值：`银行` `白酒` `证券` `半导体` `新能源车` `医药` `地产` `科技`。

## 返回字段

`get_realtime_quote` 返回（字段缺失时为 0 或空，错误时返回 `{"error": "..."}`，不抛异常栈）：

| 字段 | 含义 | 字段 | 含义 |
|---|---|---|---|
| `symbol` / `code` / `name` | 代码 / 纯代码 / 名称 | `price` | 现价 |
| `prev_close` / `open` | 昨收 / 今开 | `change` / `change_pct` | 涨跌额 / 涨跌幅(%) |
| `high` / `low` | 最高 / 最低 | `volume_hand` | 成交量（手） |
| `amount_wan` / `turnover_pct` | 成交额（万）/ 换手率(%) | `pe` / `pb` | 市盈率 / 市净率 |
| `market_cap` | 总市值 | `time` | 行情时间戳 |

## 免费额度与数据源

- 腾讯免费公开行情接口 `qt.gtimg.cn`（GBK，`~` 分隔）与 `web.ifzq.gtimg.cn`（JSON）。
- **零 API Key、无付费额度、国内直连**；仅做只读查询，不碰交易接口。
- 行情有约 15 分钟延迟，仅供参考，**不构成投资建议**。

## 测试

```bash
pytest -q        # 全部 mock，无需联网
```

## 上架

Apify / MCPize / Agensi 配置见仓库 `listing/` 目录；上架前必过 6 条见 `listing/PRE_LAUNCH_CHECKLIST.md`。
