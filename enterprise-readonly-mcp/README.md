# 企业数据只读查询 MCP Server（交付模板）

[English](../docs/en/enterprise-readonly-mcp/README.md)

> 让 AI 助手安全地查询企业数据：默认只读、表白名单、写操作必须二次确认。可作为 CRM / ERP / 飞书 / 钉钉 / 数据库只读接入的交付起点。

## 30 秒看懂

```
用户：已付款订单总金额是多少？
助手：[list_allowed_tables] → [query_readonly SELECT ...] → 已付款订单合计 2090 元（orders 表，全量）
```

安全契约：

- **默认只读**：只接受 `SELECT`，其它语句一律拒绝。
- **表白名单**：`orders` / `customers` / `employees`，JOIN 也校验。
- **写操作二次确认**：`prepare_write` 只返回令牌 + SQL 预览，不执行；必须 `execute_write(token, confirmed=true)` 才执行。

## 能力一览

| 类型 | 名称 | 作用 |
|---|---|---|
| Tool | `query_readonly_tool` | 只读 SELECT（白名单表） |
| Tool | `list_allowed_tables` | 列出可读表与字段（数据字典） |
| Tool | `prepare_write_tool` | 准备写操作，返回确认令牌 |
| Tool | `execute_write_tool` | 二次确认后执行（confirmed 默认 false） |
| Prompt | `enterprise_report` | 企业数据查询提示词模板 |

## 数据字典（演示库）

| 表 | 字段 |
|---|---|
| `orders` | id, customer, amount, status |
| `customers` | id, name, region |
| `employees` | id, name, dept |

演示库为 sqlite 内存库，**仅用于跑通与测试**；真实交付时替换 `store.py` 的连接为只读数据连接，权限契约不变。

## 权限方案（交付要点）

1. 数据库账号使用只读账号，禁用 DDL/DML 权限（应用侧白名单是第二道防线）。
2. 参数一律用绑定参数 `?`，防 SQL 注入。
3. 结果集上限 200 行，避免大表拖垮 Agent 上下文。
4. 写操作展示 SQL 预览给用户，明确同意后才执行；令牌一次性失效。
5. 不采集用户输入、不明文打日志、不碰需授权数据。

## 安装与接入

```bash
pip install "mcp[cli]" fastmcp requests
claude mcp add enterprise-readonly -- python /绝对路径/enterprise-readonly-mcp/server.py
npx @modelcontextprotocol/inspector python enterprise-readonly-mcp/server.py
```

## 测试

```bash
pytest -q    # 7 项，全部无网络
```
