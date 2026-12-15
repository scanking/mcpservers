"""单位换算数据层：纯本地计算，零依赖、零网络、零 API Key。

支持长度、重量、温度三类常用单位。线性类别通过基准单位（米/千克）换算，
温度因非线性单独处理。
"""

from __future__ import annotations


class ConvertError(Exception):
    """不支持的换算。"""


# 线性类别：单位符号 -> 相对基准单位（米 / 千克）的因子
LINEAR: dict[str, dict[str, float]] = {
    "length": {
        "mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
        "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344,
    },
    "weight": {
        "mg": 1e-6, "g": 0.001, "kg": 1.0, "t": 1000.0,
        "oz": 0.0283495, "lb": 0.45359237,
    },
}

TEMPERATURE = ("c", "f", "k")


def categories() -> list[str]:
    """返回支持的类别。"""
    return list(LINEAR) + ["temperature"]


def units(category: str) -> dict:
    """返回某类别支持的单位符号列表。"""
    key = category.strip().lower()
    if key == "temperature":
        return {"category": key, "units": list(TEMPERATURE)}
    table = LINEAR.get(key)
    if not table:
        raise ConvertError(f"未知类别 / unknown category: {category}")
    return {"category": key, "units": list(table)}


def _to_celsius(value: float, unit: str) -> float:
    if unit == "c":
        return value
    if unit == "f":
        return (value - 32) * 5 / 9
    if unit == "k":
        return value - 273.15
    raise ConvertError(f"未知温度单位 / unknown temperature unit: {unit}")


def _from_celsius(value: float, unit: str) -> float:
    if unit == "c":
        return value
    if unit == "f":
        return value * 9 / 5 + 32
    if unit == "k":
        return value + 273.15
    raise ConvertError(f"未知温度单位 / unknown temperature unit: {unit}")


def convert(value: float, from_unit: str, to_unit: str) -> dict:
    """换算单位。返回 ``{"value", "from", "to", "result"}`` 或 ``{"error": ...}``。"""
    a, b = from_unit.strip().lower(), to_unit.strip().lower()
    if a == b:
        return {"value": value, "from": a, "to": b, "result": value}

    if a in TEMPERATURE or b in TEMPERATURE:
        if a not in TEMPERATURE or b not in TEMPERATURE:
            return {"error": f"不支持的换算 / unsupported conversion: {a}->{b}"}
        result = _from_celsius(_to_celsius(value, a), b)
    else:
        factor = None
        for table in LINEAR.values():
            if a in table and b in table:
                factor = table[a] / table[b]
                break
        if factor is None:
            return {"error": f"不支持的换算 / unsupported conversion: {a}->{b}"}
        result = value * factor

    return {"value": value, "from": a, "to": b, "result": round(result, 6)}
