# 汇率换算 MCP Server（练手作品）

[English](../docs/en/portfolio-currency-mcp/README.md)

> 免费公开汇率接口，零 API Key；实时获取失败时回退到近似参考汇率并明确标注。

## 能力

| 类型 | 名称 |
|---|---|
| Tool | `convert_currency` / `list_currencies` |
| Resource | `currency://rates` |
| Prompt | `currency_report` |

支持 USD / CNY / EUR / JPY / GBP / HKD / KRW。汇率实时波动，仅供参考。

## 测试
`pytest -q`（5 项，全部 mock 无网络）。
