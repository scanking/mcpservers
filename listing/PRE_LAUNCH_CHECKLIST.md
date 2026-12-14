# 上架前必过 6 条（逐条自检）

[English](../docs/en/listing/PRE_LAUNCH_CHECKLIST.md)

> 平台审核卡最多的地方。每条给出「检查方法」与「当前状态」。

## 1. 干净 venv 全量跑通

- 方法：新建空目录，`python -m venv .venv`，激活后 `pip install -r requirements.txt`，`pytest -q`。
- 目的：不在装了几十个包的环境里「碰巧跑通」。
- 状态：见 `docs/SELF_CHECK.md`（已执行）。

## 2. 数据源合法

- 方法：检查所有 `requests.get` 的 URL。
- 要求：只用免费公开接口；不绑付费 Key；不碰券商交易接口。
- 现状：
  - a-share：`qt.gtimg.cn` / `web.ifzq.gtimg.cn`（免费公开，只读）✅
  - currency：`open.er-api.com`（免费公开，有回退）✅
  - enterprise：本地 sqlite 只读（演示）✅
  - utils：纯本地计算 ✅
- 状态：通过。

## 3. 无本地路径依赖

- 方法：`grep -rE 'C:\\|/home/|/Users/'` 代码。
- 现状：代码内仅用 `Path(__file__)` 相对定位；Dockerfile 用 `/app` 容器路径（非个人路径）。
- 状态：通过。

## 4. README 转化页

- 方法：陌生人 30 秒看懂——首屏一句话用途 + 调用示例 + 参数表 + 返回字段 + 免费额度。
- 现状：4 个 Server 均有 README，旗舰含完整调用示例、参数表、返回字段、额度说明。
- 状态：通过。

## 5. 隐私与日志

- 方法：检查是否采集用户输入 / 明文日志 / 需授权数据。
- 现状：无日志输出、无用户输入采集、不碰授权数据。
- 状态：通过。

## 6. 定价策略

- 方法：新工具低价/免费拉量，攒评价和调用量后再提价。
- 现状：Apify/MCPize 设 free，Agensi 设 $3，均标注后续提价路径。
- 状态：通过。

## 结论

6 条全部通过，可进入上架流程。平台账号注册、税务、发布等外部动作需负责人执行，不在软件交付范围。
