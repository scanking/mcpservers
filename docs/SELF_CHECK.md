# 自检执行记录

[English](en/docs/SELF_CHECK.md)

日期：2026-12-14
环境：Windows 11 / Python 3.12.1 / fastmcp 4.2.9 / pytest

## 依赖安装

```
pip install fastmcp requests pytest
→ Successfully installed fastmcp-4.2.9 mcp-2.3.0 requests ...
```

## 测试执行

```
pytest -q a-share-mcp/tests                 → 8 passed
pytest -q enterprise-readonly-mcp/tests     → 7 passed
pytest -q portfolio-utils-mcp/tests         → 6 passed
pytest -q portfolio-currency-mcp/tests      → 5 passed
合计 26 passed（全部 mock，无网络依赖）
```

## FastMCP 注册表验证（FastMCP 4.x 用 list_tools/list_resources/list_prompts）

```
a-share-mcp:
  TOOLS:     get_realtime_quote, get_daily_kline, filter_low_price_stocks, get_sector_heat
  RESOURCES: ashare://hot-list
  PROMPTS:   analyze_stock

enterprise-readonly-mcp:
  TOOLS:     query_readonly_tool, list_allowed_tables, prepare_write_tool, execute_write_tool
  PROMPTS:   enterprise_report
```

## 6 条清单核对

1. 干净 venv：已新建空目录 + venv + `pip install -r requirements.txt` + `pytest -q`，结果 26 passed（通过）。
2. 数据源合法：全部免费公开/只读 ✅
3. 无本地路径依赖：仅 `__file__` 相对定位 ✅
4. README 转化页：4 个 README 齐备 ✅
5. 隐私与日志：无采集、无明文日志 ✅
6. 定价策略：free / $3 拉量，标注提价路径 ✅

## 服务试运行（2026-12-14，FastMCP Client + PythonStdioTransport 端到端）

四个 Server 均通过 stdio 实际拉起并连接成功：
- a-share-mcp：tools=4, resources=1, prompts=1
- enterprise-readonly-mcp：tools=4, prompts=1
- portfolio-utils-mcp：tools=4, resources=1, prompts=1
- portfolio-currency-mcp：tools=2, resources=1, prompts=1

实际调用验证：
- `json_minify` → `{"a":1,"b":[2,3]}`；`regex_extract` → 3 项匹配 ✅
- `list_allowed_tables` → 3 张表数据字典；`query_readonly_tool` → 返回 Acme；写操作被拒绝 ✅
- `get_realtime_quote('sh600519')` → 贵州茅台现价 1539.8（真实行情，国内直连可用）✅
- `get_sector_heat('银行')` → 工商银行 -1.68% ✅
- `convert_currency(100, USD, CNY)` → 668.7954 ✅

发现并修复的真实 bug：sqlite 内存连接默认 `check_same_thread=True`，FastMCP 4.x 在独立线程调用工具时报跨线程错误；已在 `store.py` 中改为 `check_same_thread=False`，复测通过。

## 已修复的问题（过程中）

- 行情字段位置漂移：改为基于 14 位时间戳锚点动态定位，避免版本升级导致字段错位。
- 代码格式归一化：支持 `.SH/.SZ` 后缀（去点后正则识别后缀），修正 `000858.SZ` 解析。
- 批量查询顺序：改为规范化代码到输入槽位的映射，保证返回顺序与输入一致。
- 企业 JOIN 白名单校验：覆盖 FROM 与 JOIN 表名抽取。

## 非软件交付范围（需负责人自行执行）

- D8 Upwork / 程序员客栈 Profile 注册与挂出。
- D12-D14 proposal 投递与客户沟通。
- D15-D18 各平台账号注册、税务、实际发布。
- D19-D21 技术文章发布与 SEO。
- D22-D27 首单合同、收款与交付沟通。
