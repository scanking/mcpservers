"""A 股免费公开数据查询层。

仅依赖免费公开接口（腾讯行情 qt.gtimg.cn / web.ifzq.gtimg.cn），零 API Key。
本模块为纯函数 + 网络 IO 的混合层，便于在 tests/ 中用 mock 响应做无网络测试。

字段索引参考 qt.gtimg.cn 返回格式（GBK 编码、`~` 分隔）：
    1 名称  2 代码  3 现价  4 昨收  5 今开  30 时间
    31 涨跌额  32 涨跌幅(%)  33 最高  34 最低  36 成交量(手)
    37 成交额(万)  38 换手率  39 市盈率  45 总市值  46 市净率
"""

from __future__ import annotations

import re
from typing import Any

import requests

QUOTE_URL = "http://qt.gtimg.cn/q="
KLINE_URL = "https://web.ifzq.gtimg.cn/appstock/app/fqkline/get"
TIMEOUT = 10

# 板块热度：用板块代表代码近似板块强弱（免费接口，无需 Key）
SECTOR_MAP: dict[str, str] = {
    "银行": "sh601398",       # 工商银行
    "白酒": "sh600519",       # 贵州茅台
    "证券": "sh600030",       # 中信证券
    "半导体": "sz002371",     # 北方华创
    "新能源车": "sz300750",   # 宁德时代
    "医药": "sh600276",       # 恒瑞医药
    "地产": "sz000002",       # 万科 A
    "科技": "sz000977",       # 浪潮信息
}


class QueryError(Exception):
    """数据获取/解析失败，携带可读的中文错误信息。"""


_SYMBOL_RE = re.compile(r"^(sh|sz)?(\d{6})(sh|sz)?$", re.IGNORECASE)


def normalize_symbol(symbol: str) -> str:
    """把多种代码写法归一化为带市场前缀的格式。

    支持：``600519`` / ``sh600519`` / ``600519.SH`` / ``sz000858``。
    返回：``sh600519`` / ``sz000858``。

    Args:
        symbol: 股票代码，6 位数字，可带 sh/sz 前缀或 .SH/.SZ 后缀。
    """
    if not isinstance(symbol, str):
        raise QueryError("代码必须是字符串 / symbol must be a string")
    s = symbol.strip().lower().replace(".", "")
    m = _SYMBOL_RE.match(s)
    if not m:
        raise QueryError(f"代码格式无效，示例：600519 / sh600519 / 000858.SZ / invalid symbol: {symbol}")
    prefix, digits, suffix = m.groups()
    market = prefix or suffix or ("sh" if digits.startswith(("5", "6", "9")) else "sz")
    return f"{market}{digits}"


def _f(fields: list[str], idx: int, default: Any = 0.0) -> Any:
    """安全取字段并转 float；缺失或非法返回默认值。"""
    if idx >= len(fields):
        return default
    raw = fields[idx].strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        return raw


def parse_quote_line(line: str) -> dict:
    """解析单行 ``v_sh600519="1~名称~...";`` 为结构化字典。

    腾讯字段位置在不同版本间会漂移，因此以 14 位时间戳为锚点，
    其后依次为：涨跌、涨跌幅、最高、最低、价格/量/额、成交量、成交额、换手率、市盈率。
    """
    m = re.match(r'^v_([a-z]{2}\d{6})="(.*)";?$', line.strip())
    if not m:
        raise QueryError(f"无法解析行情行 / cannot parse quote line: {line[:80]}")
    symbol = m.group(1)
    fields = m.group(2).split("~")
    if len(fields) < 20:
        raise QueryError(f"行情字段不足（{len(fields)} 个），代码可能无效 / insufficient fields: {symbol}")

    t = next(
        (i for i, v in enumerate(fields) if len(v) == 14 and v.isdigit() and v.startswith("20")),
        None,
    )
    if t is None:
        raise QueryError(f"未找到行情时间戳 / no timestamp found: {symbol}")
    return {
        "symbol": symbol,
        "name": _f(fields, 1, ""),
        "code": _f(fields, 2, ""),
        "price": _f(fields, 3),
        "prev_close": _f(fields, 4),
        "open": _f(fields, 5),
        "time": fields[t],
        "change": _f(fields, t + 1),
        "change_pct": _f(fields, t + 2),
        "high": _f(fields, t + 3),
        "low": _f(fields, t + 4),
        "volume_hand": _f(fields, t + 6),
        "amount_wan": _f(fields, t + 7),
        "turnover_pct": _f(fields, t + 8),
        "pe": _f(fields, t + 9),
        "market_cap": _f(fields, t + 15),
        "pb": _f(fields, t + 16),
    }


def fetch_quotes(symbols: list[str]) -> list[dict]:
    """批量查询实时行情。

    Args:
        symbols: 股票代码列表，每项支持 normalize_symbol 接受的格式。

    Returns:
        行情字典列表；单个代码失败会在该条目的 ``error`` 字段给出原因，不抛栈。
    """
    if not symbols:
        return []
    normalized: list[str] = []
    slot_of: dict[str, int] = {}   # 规范化代码 -> 输入下标
    results: list[dict | None] = [None] * len(symbols)
    for i, s in enumerate(symbols):
        try:
            code = normalize_symbol(s)
            normalized.append(code)
            slot_of[code] = i
        except QueryError as exc:
            results[i] = {"symbol": s, "error": str(exc)}

    if normalized:
        try:
            resp = requests.get(QUOTE_URL + ",".join(normalized), timeout=TIMEOUT)
            resp.raise_for_status()
            text = resp.content.decode("gbk", errors="replace")
            for line in text.split(";"):
                line = line.strip()
                if not line:
                    continue
                try:
                    q = parse_quote_line(line)
                    idx = slot_of.get(q["symbol"])
                    if idx is not None:
                        results[idx] = q
                except QueryError as exc:
                    err = {"error": str(exc)}
                    # 无法解析的行放到第一个仍未填充的槽位
                    for j, v in enumerate(results):
                        if v is None:
                            results[j] = err
                            break
        except requests.RequestException as exc:
            err = {"error": f"行情接口请求失败 / request failed: {exc}"}
            for j, v in enumerate(results):
                if v is None:
                    results[j] = err
                    break

    # 网络返回里没覆盖到的代码补一条明确说明
    for i, v in enumerate(results):
        if v is None:
            results[i] = {"symbol": symbols[i], "error": "无数据返回 / no data returned"}
    return results


def fetch_daily_kline(symbol: str, days: int = 60) -> dict:
    """查询前复权日 K 线。

    Args:
        symbol: 股票代码，如 600519 / sh600519。
        days: 天数，范围 1-320，默认 60。
    """
    try:
        code = normalize_symbol(symbol)
        days = max(1, min(int(days), 320))
        url = f"{KLINE_URL}?param={code},day,,,{days},qfq"
        resp = requests.get(url, timeout=TIMEOUT)
        resp.raise_for_status()
        payload = resp.json()
    except (QueryError, requests.RequestException, ValueError) as exc:
        return {"error": f"K 线查询失败 / kline failed: {exc}"}

    if payload.get("code") != 0:
        return {"error": f"K 线接口返回异常 / kline api error: {payload.get('msg', payload.get('code'))}"}
    node = (payload.get("data") or {}).get(code, {})
    rows = node.get("qfqday") or node.get("day") or []
    candles = [
        {
            "date": r[0],
            "open": _f(r, 1),
            "close": _f(r, 2),
            "high": _f(r, 3),
            "low": _f(r, 4),
            "volume": _f(r, 5),
        }
        for r in rows
        if len(r) >= 6
    ]
    return {"symbol": code, "days": days, "count": len(candles), "candles": candles}


def filter_low_price(symbols: list[str], max_price: float = 10.0) -> dict:
    """按现价筛选低价股。

    Args:
        symbols: 候选股票代码列表。
        max_price: 价格上限（含），默认 10 元。
    """
    quotes = fetch_quotes(symbols)
    hits = [q for q in quotes if isinstance(q.get("price"), float) and 0 < q["price"] <= max_price]
    return {
        "max_price": max_price,
        "scanned": len(quotes),
        "hit_count": len(hits),
        "stocks": hits,
    }


def sector_heat(sector: str | None = None) -> dict:
    """板块热度（基于代表股涨跌幅的近似）。

    Args:
        sector: 板块中文名，如「银行」「半导体」；留空返回全部板块。
    """
    if sector:
        code = SECTOR_MAP.get(sector.strip())
        if not code:
            return {
                "error": f"未知板块 / unknown sector: {sector}",
                "available": list(SECTOR_MAP),
            }
        targets = {sector: code}
    else:
        targets = dict(SECTOR_MAP)

    quotes = fetch_quotes(list(targets.values()))
    by_symbol = {q.get("symbol"): q for q in quotes}
    items = []
    for name, code in targets.items():
        q = by_symbol.get(code, {})
        items.append(
            {
                "sector": name,
                "representative": code,
                "name": q.get("name", ""),
                "change_pct": q.get("change_pct", 0),
                "price": q.get("price", 0),
                "error": q.get("error"),
            }
        )
    items.sort(key=lambda x: (x.get("change_pct") or 0), reverse=True)
    return {"count": len(items), "sectors": items}


HOT_LIST = [
    {"symbol": "sh600519", "name": "贵州茅台", "note": "白酒龙头 / baijiu leader"},
    {"symbol": "sz300750", "name": "宁德时代", "note": "动力电池 / battery"},
    {"symbol": "sh601398", "name": "工商银行", "note": "银行权重 / bank"},
    {"symbol": "sz002371", "name": "北方华创", "note": "半导体设备 / semi equipment"},
]
