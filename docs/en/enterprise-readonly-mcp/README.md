# Enterprise Read-Only Query MCP Server (Delivery Template)

[中文版](../../../enterprise-readonly-mcp/README.md)

> Let AI assistants query enterprise data safely: read-only by default, table whitelist, writes require two-step confirmation. A starting point for CRM / ERP / Feishu / DingTalk / database read-only integration.

## 30-Second Overview

```
User: What is the total amount of paid orders?
Assistant: [list_allowed_tables] -> [query_readonly SELECT ...] -> Paid orders total 2090 CNY (orders table, full dataset)
```

Security contract:

- **Read-only by default**: only `SELECT` accepted, all other statements rejected.
- **Table whitelist**: `orders` / `customers` / `employees`; JOINs are validated too.
- **Two-step write confirmation**: `prepare_write` only returns a token + SQL preview, executes nothing; must call `execute_write(token, confirmed=true)` to actually execute.

## Capabilities

| Type | Name | Purpose |
|---|---|---|
| Tool | `query_readonly_tool` | Read-only SELECT (whitelisted tables) |
| Tool | `list_allowed_tables` | List readable tables and columns (data dictionary) |
| Tool | `prepare_write_tool` | Prepare a write, return confirmation token |
| Tool | `execute_write_tool` | Execute after confirmation (`confirmed` defaults to false) |
| Prompt | `enterprise_report` | Enterprise data query prompt template |

## Data Dictionary (Demo DB)

| Table | Columns |
|---|---|
| `orders` | id, customer, amount, status |
| `customers` | id, name, region |
| `employees` | id, name, dept |

The demo DB is an in-memory sqlite database, **for running and testing only**; for real delivery replace the connection in `store.py` with a read-only data connection — the permission contract stays the same.

## Permission Scheme (Delivery Points)

1. Use a read-only database account; disable DDL/DML privileges (app-side whitelist is the second line of defense).
2. Always use bound parameters `?` to prevent SQL injection.
3. Cap results at 200 rows to avoid overwhelming the Agent context with large tables.
4. Show the SQL preview to the user for write operations; execute only after explicit consent; tokens are single-use.
5. Do not collect user input, do not log in plaintext, do not touch data requiring authorization.

## Install & Connect

```bash
pip install "mcp[cli]" fastmcp requests
claude mcp add enterprise-readonly -- python /absolute/path/enterprise-readonly-mcp/server.py
npx @modelcontextprotocol/inspector python enterprise-readonly-mcp/server.py
```

## Tests

```bash
pytest -q    # 7 items, all offline
```
