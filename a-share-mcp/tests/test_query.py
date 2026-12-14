"""无网络单元测试：用 mock 响应验证解析与容错。运行：pytest -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import query  # noqa: E402


SAMPLE_LINE = (
    'v_sh600519="1~贵州茅台~600519~1688.00~1670.00~1675.00~'
    '12345~6000~6345~1687.00~1688.00~1689.00~0~0~0~0~0~0~0~0~'
    '0~0~0~0~0~0~0~0~0~0~0~20240913150000~18.00~1.08~1699.00~1660.00~'
    '12345~200000~1.20~30.5~2.1e12~2.5e12~3.8"'
)


class FakeResponse:
    def __init__(self, content: bytes, json_data=None):
        self.content = content
        self._json = json_data

    def raise_for_status(self):
        return None

    def json(self):
        if self._json is None:
            raise ValueError("no json")
        return self._json


def test_normalize_symbol():
    assert query.normalize_symbol("600519") == "sh600519"
    assert query.normalize_symbol("sh600519") == "sh600519"
    assert query.normalize_symbol("600519.SH") == "sh600519"
    assert query.normalize_symbol("000858") == "sz000858"
    assert query.normalize_symbol("000858.SZ") == "sz000858"
    with pytest.raises(query.QueryError):
        query.normalize_symbol("abc")


def test_parse_quote_line():
    q = query.parse_quote_line(SAMPLE_LINE)
    assert q["symbol"] == "sh600519"
    assert q["name"] == "贵州茅台"
    assert q["price"] == 1688.0
    assert q["change_pct"] == 1.08
    assert q["high"] == 1699.0
    assert q["low"] == 1660.0


def test_parse_bad_line():
    with pytest.raises(query.QueryError):
        query.parse_quote_line("garbage")


def test_fetch_quotes_mock(monkeypatch):
    monkeypatch.setattr(
        query.requests, "get",
        lambda url, timeout: FakeResponse(SAMPLE_LINE.encode("gbk") + b";"),
    )
    rows = query.fetch_quotes(["600519", "bad"])
    assert rows[0]["symbol"] == "sh600519"
    assert rows[0]["price"] == 1688.0
    assert "error" in rows[1]


def test_fetch_quotes_network_error(monkeypatch):
    def boom(url, timeout):
        raise query.requests.RequestException("offline")
    monkeypatch.setattr(query.requests, "get", boom)
    rows = query.fetch_quotes(["600519"])
    assert any("error" in r for r in rows)


def test_fetch_daily_kline_mock(monkeypatch):
    payload = {
        "code": 0,
        "data": {"sh600519": {"qfqday": [
            ["2024-09-01", "100", "105", "108", "99", "1000"],
            ["2024-09-02", "105", "103", "107", "102", "900"],
        ]}},
    }
    monkeypatch.setattr(
        query.requests, "get",
        lambda url, timeout: FakeResponse(b"", json_data=payload),
    )
    result = query.fetch_daily_kline("600519", 2)
    assert result["count"] == 2
    assert result["candles"][0]["close"] == 105.0
    assert "error" in query.fetch_daily_kline("bad", 2)  # 坏代码不抛栈
    assert "error" in query.fetch_daily_kline("600519", "x")  # 坏天数不抛栈


def test_filter_low_price_mock(monkeypatch):
    low = SAMPLE_LINE.replace("1688.00~1670.00~1675.00", "8.50~8.40~8.45", 1)
    monkeypatch.setattr(
        query.requests, "get",
        lambda url, timeout: FakeResponse(low.encode("gbk") + b";"),
    )
    result = query.filter_low_price(["600519"], 10.0)
    assert result["hit_count"] == 1
    assert result["stocks"][0]["price"] == 8.5


def test_sector_heat_mock(monkeypatch):
    monkeypatch.setattr(
        query.requests, "get",
        lambda url, timeout: FakeResponse(SAMPLE_LINE.encode("gbk") + b";"),
    )
    result = query.sector_heat("白酒")
    assert result["sectors"][0]["sector"] == "白酒"
    assert result["sectors"][0]["change_pct"] == 1.08
    unknown = query.sector_heat("不存在")
    assert "error" in unknown
