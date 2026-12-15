"""哈希与编码工具数据层：纯标准库计算，零依赖、零网络、零 API Key。

哈希仅用于校验/指纹场景，不用于密码存储。
"""

from __future__ import annotations

import base64
import hashlib
import urllib.parse


class CryptoError(Exception):
    """不支持的算法或非法输入。"""


HASH_ALGOS = ("md5", "sha1", "sha256", "sha512")
ENCODINGS = ("base64", "url", "hex")


def hash_text(text: str, algo: str = "sha256") -> dict:
    """计算文本哈希。algo: md5/sha1/sha256/sha512。"""
    key = algo.strip().lower()
    if key not in HASH_ALGOS:
        raise CryptoError(f"不支持的哈希算法 / unsupported hash algorithm: {algo}")
    digest = hashlib.new(key, text.encode("utf-8")).hexdigest()
    return {"algo": key, "text": text, "digest": digest}


def encode_text(text: str, encoding: str = "base64") -> dict:
    """编码文本。encoding: base64/url/hex。"""
    key = encoding.strip().lower()
    raw = text.encode("utf-8")
    if key == "base64":
        out = base64.b64encode(raw).decode("ascii")
    elif key == "url":
        out = urllib.parse.quote(text, safe="")
    elif key == "hex":
        out = raw.hex()
    else:
        raise CryptoError(f"不支持的编码 / unsupported encoding: {encoding}")
    return {"encoding": key, "text": text, "result": out}


def decode_text(payload: str, encoding: str = "base64") -> dict:
    """解码文本。返回 ``{"result": ...}`` 或 ``{"error": ...}``。"""
    key = encoding.strip().lower()
    try:
        if key == "base64":
            out = base64.b64decode(payload, validate=True).decode("utf-8")
        elif key == "url":
            out = urllib.parse.unquote(payload)
        elif key == "hex":
            out = bytes.fromhex(payload).decode("utf-8")
        else:
            return {"error": f"不支持的编码 / unsupported encoding: {encoding}"}
        return {"encoding": key, "payload": payload, "result": out}
    except (ValueError, UnicodeDecodeError) as exc:
        return {"error": f"解码失败 / decode failed: {exc}"}
