# MCP Server 集合

[English](docs/en/README.md)

本目录包含多个可独立运行的 MCP Server，每个子目录均含 README、依赖清单与单元测试。

## 作品索引

| 项目 | 场景 | 能力 | 状态 |
|---|---|---|---|
| [a-share-mcp](a-share-mcp/) | A 股行情查询 | 4 tool + 1 resource + 1 prompt | 可运行 / 有测试 |
| [enterprise-readonly-mcp](enterprise-readonly-mcp/) | 企业数据只读查询 | 只读默认 + 写操作二次确认 | 可运行 / 有测试 |
| [portfolio-utils-mcp](portfolio-utils-mcp/) | JSON / 文本工具箱 | 多 tool | 可运行 / 有测试 |
| [portfolio-currency-mcp](portfolio-currency-mcp/) | 汇率换算（免费公开接口） | 多 tool + resource | 可运行 / 有测试 |
| [unit-converter-mcp](unit-converter-mcp/) | 单位换算（长度/重量/温度） | 3 tool + 1 resource + 1 prompt | 可运行 / 有测试 |
| [crypto-utils-mcp](crypto-utils-mcp/) | 哈希与编码工具 | 4 tool + 1 resource + 1 prompt | 可运行 / 有测试 |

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

调通单个 Server：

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
    'unit-converter-mcp': 'unit-converter-mcp/server.py',
    'crypto-utils-mcp': 'crypto-utils-mcp/server.py',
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
    await call('unit-converter-mcp/server.py', 'convert_unit', {'value':100,'from_unit':'cm','to_unit':'m'})
    await call('crypto-utils-mcp/server.py', 'hash_text_tool', {'text':'hello','algo':'sha256'})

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
| unit-converter-mcp | tools=3 / resources=1 / prompts=1 | 100 cm → 1 m、100°C → 212°F |
| crypto-utils-mcp | tools=4 / resources=1 / prompts=1 | "hello" 的 sha256、base64 编解码往返 |

> 试运行中修复了企业 Server 的 sqlite 跨线程问题（`check_same_thread=False`）。

## 设计原则

1. 只用免费公开接口，不绑付费 Key、不碰券商交易接口。
2. 参数写清格式 + 示例，中英双语，避免 Agent 不选不用。
