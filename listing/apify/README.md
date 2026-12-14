# Apify 上架说明（Server#1 行情查询）

[English](../../docs/en/listing/apify/README.md)

Apify 分成 80%，月付开发者超 $1.4M。本目录给出 Actor 打包骨架。

## 目录

- `actor.json`：Actor 元数据（名称、输入 Schema、Dockerfile 引用）。
- `Dockerfile`：基于 python:3.12-slim，安装依赖并复制 a-share-mcp。
- `run.sh`：启动脚本，从 INPUT 读 transport/port。

## 本地自测

```bash
# 在项目根目录构建镜像
docker build -f listing/apify/Dockerfile -t a-share-quote-mcp .
# 本地运行（stdio 调试）
docker run -i --rm a-share-quote-mcp
```

## 上线

```bash
npx apify-cli push   # 在 listing/apify 目录执行，需已 apify login
```

上线后在 Apify 控制台设置：公开可见、分类（Developer Tools）、定价（新工具免费/低价拉量）。
埋真实搜索词：`mcp server`、`A-share`、`stock quote`、`free`、`no api key`。

## 注意

- 镜像不含本地路径依赖（已过自检第 3 条）。
- 数据源免费公开、只读，不碰交易接口（第 2 条）。
