"""企业只读查询的数据层模板。

默认只读：仅暴露 SELECT 类查询与白名单表；写操作需要显式二次确认令牌。
数据源为可注入的 sqlite 内存库（演示/测试用），实际接入时替换为 CRM/ERP/飞书/钉钉
的只读连接，但保持本模块的「只读白名单 + 二次确认」契约不变。
"""

from __future__ import annotations

import sqlite3
from typing import Any

# 只读白名单：仅允许查询这些表，且仅 SELECT
READONLY_TABLES: frozenset[str] = frozenset({"orders", "customers", "employees"})


class PermissionError_(Exception):
    """违反只读/白名单策略。"""


def _check_select(sql: str) -> None:
    """拒绝非 SELECT 语句（去掉前导注释与空白后判断）。"""
    stripped = sql.strip()
    while stripped.startswith("--"):
        stripped = stripped.split("\n", 1)[-1].strip()
    if not stripped.upper().startswith("SELECT"):
        raise PermissionError_("仅允许只读 SELECT 查询 / only SELECT is allowed")


def _check_tables(sql: str, allowed: set[str] | frozenset[str]) -> None:
    """抽取 FROM 子句里所有表名（含逗号连接、引号包裹），拒绝不在白名单的表。
    从第一个 FROM 起扫描，避免把 SELECT 列表里的逗号当成表名。
    """
    import re

    lowered = sql.lower()
    start = lowered.find("from")
    if start == -1:
        return
    for m in re.finditer(r"(?:\bfrom\b|\bjoin\b|,)\s*[\"'`\[]?([a-zA-Z_][\w]*)", lowered[start:]):
        table = m.group(1)
        if table not in allowed:
            raise PermissionError_(f"表 {table} 不在只读白名单 / table not in read-only whitelist")


def build_demo_db() -> sqlite3.Connection:
    """构造演示用内存数据库（实际接入时移除，仅用于跑通与测试）。"""
    # check_same_thread=False：FastMCP 在独立线程中调用工具，需允许跨线程使用连接
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.execute("CREATE TABLE orders (id INTEGER, customer TEXT, amount REAL, status TEXT)")
    conn.executemany(
        "INSERT INTO orders VALUES (?,?,?,?)",
        [(1, "Acme", 1200.0, "paid"), (2, "Globex", 350.0, "open"), (3, "Initech", 890.0, "paid")],
    )
    conn.execute("CREATE TABLE customers (id INTEGER, name TEXT, region TEXT)")
    conn.executemany(
        "INSERT INTO customers VALUES (?,?,?)",
        [(1, "Acme", "CN"), (2, "Globex", "US")],
    )
    conn.execute("CREATE TABLE employees (id INTEGER, name TEXT, dept TEXT)")
    conn.executemany(
        "INSERT INTO employees VALUES (?,?,?)",
        [(1, "Alice", "sales"), (2, "Bob", "eng")],
    )
    conn.commit()
    return conn


def query_readonly(
    sql: str,
    conn: sqlite3.Connection,
    params: tuple = (),
    allowed_tables: set[str] | frozenset[str] = READONLY_TABLES,
    limit: int = 200,
) -> dict:
    """执行只读查询，返回字典列表。

    Args:
        sql: 仅 SELECT。
        conn: 数据库连接（只读连接最佳实践；这里用内存库演示）。
        params: 查询参数（防注入）。
        allowed_tables: 表白名单。
        limit: 结果上限，默认 200。

    Returns:
        ``{"rows": [...], "count": n}`` 或 ``{"error": "..."}``。
    """
    try:
        _check_select(sql)
        _check_tables(sql, allowed_tables)
        cur = conn.execute(sql, params)
        rows = cur.fetchmany(limit)
        cols = [c[0] for c in cur.description]
        return {"rows": [dict(zip(cols, r)) for r in rows], "count": len(rows)}
    except (PermissionError_, sqlite3.Error) as exc:
        return {"error": str(exc)}


# ---- 写操作：需二次确认 ----

_PENDING_WRITES: dict[str, dict] = {}


def prepare_write(sql: str, params: tuple = ()) -> dict:
    """准备一个写操作，返回确认令牌；不执行。

    Args:
        sql: INSERT/UPDATE/DELETE。
        params: 参数。
    """
    stripped = sql.strip().upper()
    if not stripped.startswith(("INSERT", "UPDATE", "DELETE")):
        return {"error": "仅写操作需要二次确认 / only write ops require confirmation"}
    token = f"confirm-{len(_PENDING_WRITES) + 1:06d}"
    _PENDING_WRITES[token] = {"sql": sql, "params": params}
    return {
        "token": token,
        "preview": sql,
        "warning": "写操作危险，确认后执行 / destructive write, confirm before execute",
    }


def execute_write(token: str, conn: sqlite3.Connection, confirmed: bool) -> dict:
    """二次确认后执行写操作。confirmed 必须为 True 才执行。"""
    cmd = _PENDING_WRITES.get(token)
    if not cmd:
        return {"error": "令牌不存在或已失效 / invalid or expired token"}
    if not confirmed:
        return {"error": "未确认，未执行 / not confirmed, nothing executed", "token": token}
    try:
        cur = conn.execute(cmd["sql"], cmd["params"])
        conn.commit()
        _PENDING_WRITES.pop(token, None)
        return {"ok": True, "rowcount": cur.rowcount}
    except sqlite3.Error as exc:
        return {"error": str(exc)}
