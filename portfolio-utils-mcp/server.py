"""作品集练手 Server #1：JSON / 文本工具箱。

展示「多 tool + resource + prompt」的最小完整结构，零外部依赖、零网络。
运行：python server.py (stdio) / --transport sse (远程)
"""

from __future__ import annotations

import json
import re
import sys
import textwrap

from fastmcp import FastMCP

mcp = FastMCP("portfolio-utils-mcp")


@mcp.tool()
def json_minify(text: str) -> str:
    """压缩 JSON 去掉多余空白。Minify JSON.

    Args:
        text: JSON 文本。Example: '{ "a" : 1 }'.
    """
    try:
        return json.dumps(json.loads(text), ensure_ascii=False, separators=(",", ":"))
    except json.JSONDecodeError as exc:
        return f"error: 无效 JSON / invalid JSON: {exc}"


@mcp.tool()
def json_pretty(text: str, indent: int = 2) -> str:
    """美化 JSON。Pretty-print JSON.

    Args:
        text: JSON 文本。
        indent: 缩进空格数，默认 2。
    """
    try:
        return json.dumps(json.loads(text), ensure_ascii=False, indent=indent)
    except json.JSONDecodeError as exc:
        return f"error: 无效 JSON / invalid JSON: {exc}"


@mcp.tool()
def regex_extract(pattern: str, text: str, flags: str = "") -> dict:
    """正则提取匹配项。Extract regex matches.

    Args:
        pattern: 正则表达式。Example: r'\\d+'.
        text: 待匹配文本。
        flags: i=忽略大小写, m=多行。Example: "i".
    """
    try:
        f = 0
        if "i" in flags:
            f |= re.IGNORECASE
        if "m" in flags:
            f |= re.MULTILINE
        matches = re.findall(pattern, text, f)
        return {"count": len(matches), "matches": [str(m) for m in matches[:100]]}
    except re.error as exc:
        return {"error": f"无效正则 / invalid regex: {exc}"}


@mcp.tool()
def word_wrap(text: str, width: int = 40) -> str:
    """按宽度折行。Wrap text to a given width.

    Args:
        text: 文本。
        width: 每行宽度，默认 40。
    """
    return "\n".join(textwrap.wrap(text, width=width) or [""])


@mcp.resource("utils://cheatsheet")
def cheatsheet() -> str:
    """工具箱速查表。Toolbox cheatsheet."""
    return (
        "# JSON / 文本工具箱\n"
        "- json_minify(text): 压缩 JSON\n"
        "- json_pretty(text, indent): 美化 JSON\n"
        "- regex_extract(pattern, text, flags): 正则提取\n"
        "- word_wrap(text, width): 折行\n"
    )


@mcp.prompt()
def clean_data_prompt(task: str) -> str:
    """数据清洗提示词模板。Data-cleaning prompt.

    Args:
        task: 清洗任务描述。
    """
    return f"任务：{task}\n先用 json_pretty / regex_extract 处理数据，再给出结果与说明。"


if __name__ == "__main__":
    if "--transport" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    else:
        mcp.run(transport="stdio")
