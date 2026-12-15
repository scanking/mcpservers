"""单位换算 MCP Server（长度/重量/温度，纯本地零依赖）。

Tool: convert_unit / list_categories / list_units
Resource: units://categories  Prompt: unit_conversion_prompt
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
from converters import ConvertError, categories, convert, units  # noqa: E402

mcp = FastMCP("unit-converter-mcp")


@mcp.tool()
def convert_unit(value: float, from_unit: str, to_unit: str) -> dict:
    """单位换算（长度/重量/温度）。Convert length, weight, temperature units.

    Args:
        value: 数值。Example: 100.
        from_unit: 源单位符号。Example: "cm", "kg", "c".
        to_unit: 目标单位符号。Example: "m", "lb", "f".
    """
    return convert(value, from_unit, to_unit)


@mcp.tool()
def list_categories() -> dict:
    """列出支持的换算类别。List supported categories.

    Returns: ["length", "weight", "temperature"]。
    """
    return {"categories": categories()}


@mcp.tool()
def list_units(category: str) -> dict:
    """列出某类别支持的单位符号。List units in a category.

    Args:
        category: length / weight / temperature。Example: "length".
    """
    try:
        return units(category)
    except ConvertError as exc:
        return {"error": str(exc)}


@mcp.resource("units://categories")
def categories_resource() -> str:
    """类别速查表。Category cheatsheet."""
    lines = ["# 单位换算类别 / Categories", ""]
    for cat in categories():
        lines.append(f"- {cat}: {', '.join(units(cat)['units'])}")
    return "\n".join(lines)


@mcp.prompt()
def unit_conversion_prompt(value: float, from_unit: str, to_unit: str) -> str:
    """单位换算提示词模板。Unit conversion prompt.

    Args:
        value: 数值。
        from_unit: 源单位。
        to_unit: 目标单位。
    """
    return (
        f"请把 {value} {from_unit} 换算为 {to_unit}。\n"
        "调用 convert_unit 得到结果，给出数值并注明单位；"
        "若返回 error 则说明该换算暂不支持。\n"
    )


if __name__ == "__main__":
    if "--transport" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    else:
        mcp.run(transport="stdio")
