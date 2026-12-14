# MCPize 上架说明（Server#1）

[English](../../docs/en/listing/mcpize/README.md)

MCPize 分成 80%，托管 + 支付 + 税务全包，部署命令 `npx mcpize deploy`。

## 上架步骤

```bash
# 在项目根目录
npx mcpize deploy --config listing/mcpize/mcpize.json
```

标题与描述已埋真实搜索词：`mcp server`、`a-share`、`stock quote`、`free`、`no api key`。
免费额度策略：新工具先免费拉量、攒评价与调用量后提价（市场排序偏向「用过的人多」）。

## 清单

- 干净 venv 跑通（见 `PRE_LAUNCH_CHECKLIST.md` 第 1 条）。
- README 作为转化页，30 秒看懂（第 4 条）。
- 不采集用户输入、不明文打日志（第 5 条）。
