"""作品集练手 Server #2：汇率换算（免费公开接口，零 Key）。

Tool: convert_currency / list_currencies
Resource: currency://rates  Prompt: currency_report
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rates import RateError, convert, fetch_rates  # noqa: E402

mcp = FastMCP("portfolio-currency-mcp")


def _rates():
    try:
        return fetch_rates("USD")["rates"]
    except RateError as exc:
        return {"error": str(exc)}


@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """货币换算。Convert between currencies.

    Args:
        amount: 金额。Example: 100.
        from_currency: 源货币代码。Example: "USD".
        to_currency: 目标货币代码。Example: "CNY".
    """
    data = _rates()
    if "error" in data:
        return data
    return convert(amount, from_currency, to_currency, data)


@mcp.tool()
def list_currencies() -> dict:
    """列出支持的货币代码。List supported currency codes.

    Returns: 常用货币代码及名称。
    """
    names = {
        "USD": "美元", "CNY": "人民币", "EUR": "欧元", "JPY": "日元",
        "GBP": "英镑", "HKD": "港币", "KRW": "韩元",
    }
    return {"currencies": names, "note": "实时汇率来自免费公开接口，回退值为近似参考"}


@mcp.resource("currency://rates")
def rates_resource() -> str:
    """以 USD 为基准的汇率摘要。USD-based rate summary."""
    data = fetch_rates("USD")
    lines = [f"# 汇率摘要（来源：{data['source']}）"]
    for code in ("CNY", "EUR", "JPY", "GBP", "HKD"):
        if code in data["rates"]:
            lines.append(f"- USD/{code}: {data['rates'][code]}")
    return "\n".join(lines)


@mcp.prompt()
def currency_report(amount: float, from_currency: str, to_currency: str) -> str:
    """汇率查询提示词模板。Currency query prompt.

    Args:
        amount: 金额。
        from_currency: 源货币。
        to_currency: 目标货币。
    """
    return (
        f"请把 {amount} {from_currency} 换算为 {to_currency}。\n"
        "调用 convert_currency 得到结果，说明汇率来源与近似性，"
        "并提示「汇率实时波动，仅供参考」。\n"
    )


if __name__ == "__main__":
    if "--transport" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    else:
        mcp.run(transport="stdio")
