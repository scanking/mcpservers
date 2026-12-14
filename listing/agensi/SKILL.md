---
name: a-share-quote
description: 查询 A 股实时行情、日 K 线、低价股筛选与板块热度。免费公开数据源，零 API Key。Query A-share quotes, K-line, low-price stocks and sector heat via free public data, no API key.
version: 0.1.0
pricing: 3
category: Finance
tags: [mcp, stock, a-share, finance, free, no-api-key]
---

[English](../../docs/en/listing/agensi/SKILL.md)

# A-Share Quote Skill

让 AI 助手查询 A 股行情：实时价格、涨跌幅、日 K、低价股、板块热度。

## 触发方式

用户说「查一下贵州茅台行情」「筛选 10 元以下的股票」「半导体板块怎么样」时使用本 Skill。

## 工具

- `get_realtime_quote(symbol)`：实时行情。示例 `sh600519`。
- `get_daily_kline(symbol, days)`：前复权日 K，days 1-320。
- `filter_low_price_stocks(symbols, max_price)`：低价股筛选。
- `get_sector_heat(sector)`：板块热度，留空返回全部。

## 返回

字典结构，错误以 `{"error": "..."}` 返回，不抛异常栈。

## 定价

$3（新工具低价拉量，攒评价后提价，上限区间 $3-$59）。

## 免责声明

行情有约 15 分钟延迟，仅供参考，不构成投资建议。
