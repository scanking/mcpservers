# MCP Server 作品集（双轨变现 · 软件交付）

[English](docs/en/README.md)

本目录是「MCP Server 定制 + 自有 Server 上架分成」计划的**软件交付物**集合。
每个子目录都是一个可独立运行的 MCP Server，含 README 转化页、依赖清单与单元测试。

> 营销投递、账号注册、收款合同等非软件动作不在本交付范围内，需由负责人自行执行。

## 作品索引

| 项目 | 场景 | 能力 | 状态 |
|---|---|---|---|
| [a-share-mcp](a-share-mcp/) | A 股行情查询（旗舰） | 4 tool + 1 resource + 1 prompt | 可运行 / 有测试 |
| [enterprise-readonly-mcp](enterprise-readonly-mcp/) | 企业数据只读查询（交付模板） | 只读默认 + 写操作二次确认 | 可运行 / 有测试 |
| [portfolio-utils-mcp](portfolio-utils-mcp/) | JSON / 文本工具箱（练手） | 多 tool | 可运行 / 有测试 |
| [portfolio-currency-mcp](portfolio-currency-mcp/) | 汇率换算（练手，免费公开接口） | 多 tool + resource | 可运行 / 有测试 |

## 统一技术栈

- Python 3.10+，`fastmcp` + `requests`
- 免费公开数据源，零 API Key，国内可直连
- 本地调试 `stdio`，远程部署 `sse`

## 快速开始

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
pytest -q                      # 运行全部测试（无需联网）
```

调通单个 Server（以旗舰为例）：

```bash
npx @modelcontextprotocol/inspector python a-share-mcp/server.py
```

## 试运行验证

已通过 FastMCP 客户端 + `PythonStdioTransport` 对每个 Server 做端到端试运行：实际拉起子进程、建立 MCP 连接、调用工具并核对返回。

### 1. 连接与注册表（确认服务可启动）

```bash
python -c "
import asyncio
from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport

SERVERS = {
    'a-share-mcp': 'a-share-mcp/server.py',
    'enterprise-readonly-mcp': 'enterprise-readonly-mcp/server.py',
    'portfolio-utils-mcp': 'portfolio-utils-mcp/server.py',
    'portfolio-currency-mcp': 'portfolio-currency-mcp/server.py',
}

async def main():
    for name, script in SERVERS.items():
        async with Client(PythonStdioTransport(script)) as client:
            t = await client.list_tools()
            r = await client.list_resources()
            p = await client.list_prompts()
            print(f'{name}: tools={len(t)} resources={len(r)} prompts={len(p)}')

asyncio.run(main())
"
```

### 2. 实际工具调用

```bash
python -c "
import asyncio
from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport

async def call(script, tool, args):
    async with Client(PythonStdioTransport(script)) as client:
        r = await client.call_tool(tool, args)
        print(tool, '->', r.structured_content)

async def main():
    await call('a-share-mcp/server.py', 'get_realtime_quote', {'symbol':'sh600519'})
    await call('enterprise-readonly-mcp/server.py', 'query_readonly_tool', {'sql':'SELECT id,name FROM customers'})
    await call('portfolio-utils-mcp/server.py', 'json_minify', {'text':'{\"a\": 1}'})
    await call('portfolio-currency-mcp/server.py', 'convert_currency', {'amount':100,'from_currency':'USD','to_currency':'CNY'})

asyncio.run(main())
"
```

### 3. 已验证结果

| Server | 连接 | 实际调用示例 |
|---|---|---|
| a-share-mcp | tools=4 / resources=1 / prompts=1 | 茅台现价 1539.8、银行板块 -1.68%（真实行情，国内直连） |
| enterprise-readonly-mcp | tools=4 / resources=0 / prompts=1 | 数据字典 3 张表、只读查询返回记录、写操作被拒绝 |
| portfolio-utils-mcp | tools=4 / resources=1 / prompts=1 | JSON 压缩、正则提取均正确 |
| portfolio-currency-mcp | tools=2 / resources=1 / prompts=1 | 100 USD → 668.7954 CNY |

> 试运行中修复了企业 Server 的 sqlite 跨线程问题（`check_same_thread=False`）。详见 [docs/SELF_CHECK.md](docs/SELF_CHECK.md)。

## 上架与交付

- 上架配置：[listing/](listing/)（Apify / MCPize / Agensi）
- 上架前必过 6 条自检：[listing/PRE_LAUNCH_CHECKLIST.md](listing/PRE_LAUNCH_CHECKLIST.md)
- 自检记录：[docs/SELF_CHECK.md](docs/SELF_CHECK.md)

## 设计原则（来自开发计划）

1. README 写在最顶部——「README 就是你的转化页」，陌生人 30 秒看懂。
2. 只用免费公开接口，不绑付费 Key、不碰券商交易接口。
3. 一份代码可同时上多个平台，边际成本近零，渠道分散即风险对冲。
4. 参数写清格式 + 示例，中英双语，避免 Agent 不选不用。
