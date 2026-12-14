"""A 股行情查询 MCP Server（旗舰产品 / flagship）。

暴露 4 个 Tool + 1 个 Resource + 1 个 Prompt：
    - get_realtime_quote      实时行情（中英双语参数）
    - get_daily_kline         日 K 线
    - filter_low_price_stocks 低价股筛选
    - get_sector_heat         板块热度
    - ashare://hot-list       热门关注列表（Resource）
    - analyze_stock           个股分析提示词模板（Prompt）

数据源为免费公开接口，零 API Key。运行：
    python server.py                        # stdio（本地调试）
    python server.py --transport sse ...    # 远程（见 README）
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
from query import (  # noqa: E402
    HOT_LIST,
    QueryError,
    fetch_daily_kline,
    fetch_quotes,
    filter_low_price,
    sector_heat,
)

mcp = FastMCP("a-share-mcp")


@mcp.tool()
def get_realtime_quote(symbol: str) -> dict:
    """查询 A 股实时行情（现价/涨跌/成交量等）。Query real-time A-share quote.

    Args:
        symbol: 股票代码，支持 600519 / sh600519 / 000858.SZ。
                Example: "sh600519" (贵州茅台), "000858" (五粮液).
    """
    try:
        rows = fetch_quotes([symbol])
        return rows[0] if rows else {"error": "无结果 / no result"}
    except QueryError as exc:
        return {"error": str(exc)}
    except Exception as exc:  # 兜底：错误返回不抛栈
        return {"error": f"查询失败 / query failed: {exc}"}


@mcp.tool()
def get_daily_kline(symbol: str, days: int = 60) -> dict:
    """查询前复权日 K 线（日期/开收高低/成交量）。Get forward-adjusted daily K-line.

    Args:
        symbol: 股票代码，如 sh600519 / 600519。Example: "sh600519".
        days: 天数 1-320，默认 60。Example: 60.
    """
    try:
        return fetch_daily_kline(symbol, days)
    except (QueryError, ValueError) as exc:
        return {"error": str(exc)}
    except Exception as exc:
        return {"error": f"K 线查询失败 / kline failed: {exc}"}


@mcp.tool()
def filter_low_price_stocks(symbols: list[str], max_price: float = 10.0) -> dict:
    """从候选代码中筛选低价股（现价 <= 上限）。Filter low-price stocks.

    Args:
        symbols: 股票代码列表。Example: ["sh600519", "sz000001", "600606"].
        max_price: 价格上限（元，含），默认 10.0。Example: 10.0.
    """
    try:
        return filter_low_price(symbols, max_price)
    except Exception as exc:
        return {"error": f"筛选失败 / filter failed: {exc}"}


@mcp.tool()
def get_sector_heat(sector: str = "") -> dict:
    """查询板块热度（基于代表股涨跌幅）。Get sector heat by representative stocks.

    Args:
        sector: 板块中文名如「银行」「半导体」；留空返回全部。
                Example: "银行". Available: 银行/白酒/证券/半导体/新能源车/医药/地产/科技.
    """
    try:
        return sector_heat(sector or None)
    except Exception as exc:
        return {"error": f"板块查询失败 / sector query failed: {exc}"}


@mcp.resource("ashare://hot-list")
def hot_list() -> str:
    """热门关注列表摘要，供 Agent 直接读取。Curated watch-list summary."""
    lines = ["# A 股热门关注列表 / Watch-list", "", "| 代码 | 名称 | 备注 |", "|---|---|---|"]
    for item in HOT_LIST:
        lines.append(f"| {item['symbol']} | {item['name']} | {item['note']} |")
    lines += ["", "数据来自免费公开接口，仅供参考，不构成投资建议。"]
    return "\n".join(lines)


@mcp.prompt()
def analyze_stock(symbol: str, focus: str = "估值与趋势") -> str:
    """个股分析提示词模板。Stock analysis prompt template.

    Args:
        symbol: 股票代码，如 sh600519。
        focus: 关注点，如「估值与趋势」「风险」。
    """
    return (
        f"请用中文分析 {symbol}，重点关注：{focus}。\n"
        "步骤：\n"
        "1. 先调用 get_realtime_quote 获取现价、涨跌幅、市盈率、市净率。\n"
        "2. 再调用 get_daily_kline 获取近 60 日走势，描述趋势与关键支撑/压力。\n"
        "3. 结合 get_sector_heat 判断所属板块强弱。\n"
        "4. 给出风险提示，并声明「仅供参考，不构成投资建议」。\n"
    )


if __name__ == "__main__":
    if "--transport" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    else:
        mcp.run(transport="stdio")
