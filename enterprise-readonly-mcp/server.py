"""企业数据只读查询 MCP Server（定制交付模板 / enterprise read-only template）。

默认只读，写操作需二次确认令牌。可作为 CRM / ERP / 飞书 / 钉钉 / 数据库
只读查询的交付起点：替换 store.py 的数据连接即可复用全部权限契约。

暴露：
    Tool  query_readonly      只读 SELECT 查询（白名单表）
    Tool  list_allowed_tables 列出可读表
    Tool  prepare_write       准备写操作（返回确认令牌）
    Tool  execute_write       二次确认后执行写操作
    Prompt enterprise_report  企业数据查询提示词模板
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
from store import (  # noqa: E402
    READONLY_TABLES,
    build_demo_db,
    execute_write,
    prepare_write,
    query_readonly,
)

mcp = FastMCP("enterprise-readonly-mcp")
_conn = build_demo_db()  # 演示用；真实交付时注入只读连接


@mcp.tool()
def query_readonly_tool(sql: str) -> dict:
    """执行只读 SELECT 查询（仅白名单表）。Run a read-only SELECT query.

    Args:
        sql: SELECT 语句，例：SELECT id,name FROM customers WHERE region='CN'。
             仅允许查询 orders / customers / employees，拒绝一切写操作。
    """
    return query_readonly(sql, _conn)


@mcp.tool()
def list_allowed_tables() -> dict:
    """列出允许只读查询的表及其字段。List readable tables and columns.

    Returns: 数据字典（表名 -> 字段列表）。
    """
    dictionary = {}
    for table in sorted(READONLY_TABLES):
        cur = _conn.execute(f"PRAGMA table_info({table})")
        dictionary[table] = [row[1] for row in cur.fetchall()]
    return {"allowed_tables": dictionary, "note": "只读 / read-only; 写操作需二次确认"}


@mcp.tool()
def prepare_write_tool(sql: str) -> dict:
    """准备写操作并返回确认令牌（不执行）。Prepare a write, return confirm token.

    Args:
        sql: INSERT / UPDATE / DELETE 语句。执行后必须用 execute_write 二次确认。
    """
    return prepare_write(sql)


@mcp.tool()
def execute_write_tool(token: str, confirmed: bool = False) -> dict:
    """二次确认后执行写操作。Execute a prepared write after confirmation.

    Args:
        token: prepare_write 返回的确认令牌。
        confirmed: 必须为 true 才真正执行，默认 false（保护性默认）。
    """
    return execute_write(token, _conn, confirmed)


@mcp.prompt()
def enterprise_report(question: str) -> str:
    """企业数据查询提示词模板。Enterprise data query prompt.

    Args:
        question: 用户想回答的业务问题，如「已付款订单总金额是多少」。
    """
    return (
        f"业务问题：{question}\n"
        "请按以下步骤：\n"
        "1. 先调用 list_allowed_tables 查看可读表与字段。\n"
        "2. 用 query_readonly_tool 写 SELECT 查询（不要写 INSERT/UPDATE/DELETE）。\n"
        "3. 基于结果用中文回答，并注明数据范围与时间口径。\n"
        "4. 若需修改数据，先 prepare_write 取得令牌，向用户展示 SQL 并等待明确同意，"
        "   再 execute_write(token, confirmed=true)。\n"
    )


if __name__ == "__main__":
    if "--transport" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8000)
    else:
        mcp.run(transport="stdio")
