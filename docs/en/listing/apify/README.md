# Apify Listing Notes (Server#1 Quote Query)

[中文版](../../../../listing/apify/README.md)

Apify pays 80% revenue share, developers paid over $1.4M/month. This directory provides the Actor packaging skeleton.

## Files

- `actor.json`: Actor metadata (name, input schema, Dockerfile reference).
- `Dockerfile`: based on python:3.12-slim, installs dependencies and copies a-share-mcp.
- `run.sh`: startup script, reads transport/port from INPUT.

## Local Test

```bash
# Build image from the project root
docker build -f listing/apify/Dockerfile -t a-share-quote-mcp .
# Run locally (stdio debug)
docker run -i --rm a-share-quote-mcp
```

## Publishing

```bash
npx apify-cli push   # run in listing/apify directory, requires apify login
```

In the Apify console after publishing: public visibility, category (Developer Tools), pricing (free/low price for new tools).
Use real search keywords: `mcp server`, `A-share`, `stock quote`, `free`, `no api key`.

## Notes

- Image contains no local path dependencies (passes checklist item 3).
- Data source is free public and read-only, no trading endpoints (item 2).
