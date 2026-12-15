"""哈希与编码 MCP Server（md5/sha/sha256/sha512 + base64/url/hex，纯标准库）。

Tool: hash_text / encode_text / decode_text / list_algorithms
Resource: crypto://algorithms  Prompt: crypto_prompt
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crypto_utils import (  # noqa: E402
    ENCODINGS,
    HASH_ALGOS,
    CryptoError,
    decode_text,
    encode_text,
    hash_text,
)

mcp = FastMCP("crypto-utils-mcp")


@mcp.tool()
def hash_text_tool(text: str, algo: str = "sha256") -> dict:
    """计算文本哈希（校验/指纹用，非密码存储）。Hash text for checksum/fingerprint.

    Args:
        text: 原文。Example: "hello".
        algo: md5 / sha1 / sha256 / sha512。Example: "sha256".
    """
    try:
        return hash_text(text, algo)
    except CryptoError as exc:
        return {"error": str(exc)}


@mcp.tool()
def encode_text_tool(text: str, encoding: str = "base64") -> dict:
    """编码文本（base64/url/hex）。Encode text.

    Args:
        text: 原文。Example: "hello world".
        encoding: base64 / url / hex。Example: "base64".
    """
    try:
        return encode_text(text, encoding)
    except CryptoError as exc:
        return {"error": str(exc)}


@mcp.tool()
def decode_text_tool(payload: str, encoding: str = "base64") -> dict:
    """解码文本（base64/url/hex）。Decode text.

    Args:
        payload: 编码后的文本。Example: "aGVsbG8=".
        encoding: base64 / url / hex。Example: "base64".
    """
    return decode_text(payload, encoding)


@mcp.tool()
def list_algorithms() -> dict:
    """列出支持的哈希算法与编码。List supported hash algorithms and encodings."""
    return {"hash": list(HASH_ALGOS), "encoding": list(ENCODINGS)}


@mcp.resource("crypto://algorithms")
def algorithms_resource() -> str:
    """算法速查表。Algorithm cheatsheet."""
    return (
        "# 哈希与编码 / Hash & Encoding\n"
        f"- 哈希 / hash: {', '.join(HASH_ALGOS)}\n"
        f"- 编码 / encoding: {', '.join(ENCODINGS)}\n"
        "哈希仅用于校验/指纹，不用于密码存储。\n"
    )


@mcp.prompt()
def crypto_prompt(task: str) -> str:
    """哈希/编码提示词模板。Hash/encode prompt.

    Args:
        task: 任务描述，如「计算 hello 的 sha256」。
    """
    return f"任务：{task}\n先调用 list_algorithms 查看支持的算法，再选用对应工具处理。"


if __name__ == "__main__":
    if "--transport" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    else:
        mcp.run(transport="stdio")
