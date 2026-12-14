import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server  # noqa: E402


def test_minify():
    out = server.json_minify('{"a": 1, "b": [2, 3]}')
    assert out == '{"a":1,"b":[2,3]}'


def test_minify_bad():
    assert "error" in server.json_minify("{bad}")


def test_pretty():
    out = server.json_pretty('{"a":1}', 2)
    assert '\n' in out and '"a": 1' in out


def test_regex():
    r = server.regex_extract(r"\d+", "a1 b22 c333")
    assert r["count"] == 3 and r["matches"] == ["1", "22", "333"]


def test_regex_bad():
    assert "error" in server.regex_extract("[", "x")


def test_wrap():
    out = server.word_wrap("hello world", 5)
    assert "hello" in out and "world" in out
