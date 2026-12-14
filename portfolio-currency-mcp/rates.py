"""汇率数据层：免费公开接口，零 API Key。

使用 exchangerate-api 的公开端点（无需 Key，有频率限制），失败时返回明确错误，不抛栈。
演示/测试可用 inject 的 rates 字典，避免依赖网络。
"""

from __future__ import annotations

import requests

API_URL = "https://open.er-api.com/v6/latest/USD"
TIMEOUT = 10

# 回退参考汇率（仅用于演示与测试，标注为 approximate）
FALLBACK: dict[str, float] = {
    "USD": 1.0, "CNY": 7.25, "EUR": 0.92, "JPY": 148.0,
    "GBP": 0.79, "HKD": 7.82, "KRW": 1330.0,
}


class RateError(Exception):
    pass


def fetch_rates(base: str = "USD", session: object | None = None) -> dict:
    """获取以 base 为基准的汇率表。返回 {"rates": {...}, "source": "live|fallback"}。"""
    getter = session.get if session is not None else requests.get
    try:
        resp = getter(f"https://open.er-api.com/v6/latest/{base}", timeout=TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        if data.get("result") != "success":
            raise RateError(str(data.get("error-type", "api error")))
        return {"rates": data["rates"], "source": "live", "base": base}
    except Exception as exc:
        # 回退到近似汇率（仅 USD 基准有完整参考值）
        if base == "USD":
            return {"rates": dict(FALLBACK), "source": "fallback", "base": base, "note": f"live fetch failed: {exc}"}
        raise RateError(f"无法获取 {base} 汇率且无回退数据 / no fallback for {base}: {exc}")


def convert(amount: float, from_cur: str, to_cur: str, rates: dict[str, float]) -> dict:
    """用 USD 基准汇率表在任意两种货币间换算。"""
    a, b = from_cur.upper(), to_cur.upper()
    if a not in rates or b not in rates:
        return {"error": f"不支持的货币 / unsupported currency: {a}->{b}"}
    usd = amount / rates[a]
    return {"amount": amount, "from": a, "to": b, "result": round(usd * rates[b], 4)}
