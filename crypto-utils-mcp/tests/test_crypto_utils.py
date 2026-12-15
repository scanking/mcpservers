import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import crypto_utils as cu  # noqa: E402


def test_hash_known_values():
    assert cu.hash_text("hello", "md5")["digest"] == "5d41402abc4b2a76b9719d911017c592"
    assert cu.hash_text("hello", "sha256")["digest"] == (
        "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    )


def test_hash_bad_algo():
    try:
        cu.hash_text("x", "bogus")
        assert False
    except cu.CryptoError:
        pass


def test_base64_roundtrip():
    encoded = cu.encode_text("hello world", "base64")["result"]
    assert encoded == "aGVsbG8gd29ybGQ="
    assert cu.decode_text(encoded, "base64")["result"] == "hello world"


def test_url_roundtrip():
    encoded = cu.encode_text("a b&c", "url")["result"]
    assert encoded == "a%20b%26c"
    assert cu.decode_text(encoded, "url")["result"] == "a b&c"


def test_hex_roundtrip():
    encoded = cu.encode_text("hello", "hex")["result"]
    assert encoded == "68656c6c6f"
    assert cu.decode_text(encoded, "hex")["result"] == "hello"


def test_decode_bad_input():
    assert "error" in cu.decode_text("!!!", "base64")
    assert "error" in cu.decode_text("zz", "hex")
    assert "error" in cu.decode_text("x", "bogus")
