import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rates  # noqa: E402


class FakeResp:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self._data


def test_convert_uses_usd_base():
    r = rates.convert(100, "USD", "CNY", rates.FALLBACK)
    assert r["result"] == 725.0  # 100/1*7.25


def test_convert_cross_currency():
    r = rates.convert(100, "CNY", "JPY", rates.FALLBACK)
    # 100 CNY -> USD -> JPY
    expected = round((100 / 7.25) * 148.0, 4)
    assert r["result"] == expected


def test_unsupported():
    assert "error" in rates.convert(1, "XXX", "CNY", rates.FALLBACK)


def test_fetch_live_mock():
    class S:
        def get(self, url, timeout):
            return FakeResp({"result": "success", "rates": {"USD": 1.0, "CNY": 7.1}})
    out = rates.fetch_rates("USD", session=S())
    assert out["source"] == "live" and out["rates"]["CNY"] == 7.1


def test_fetch_fallback_on_error():
    class S:
        def get(self, url, timeout):
            raise Exception("offline")
    out = rates.fetch_rates("USD", session=S())
    assert out["source"] == "fallback" and "note" in out
