# Pre-Launch 6-Point Checklist (Self-Check One by One)

[中文版](../../../listing/PRE_LAUNCH_CHECKLIST.md)

> This is where platform review rejects most often. Each item gives a "check method" and "current status".

## 1. Clean venv full run

- Method: create an empty directory, `python -m venv .venv`, activate, `pip install -r requirements.txt`, `pytest -q`.
- Purpose: do not "happen to pass" in an environment with dozens of packages installed.
- Status: see `docs/SELF_CHECK.md` item 1 (executed, 26 passed).

## 2. Legal data sources

- Method: check all `requests.get` URLs.
- Requirement: only free public APIs; no paid keys; no brokerage trading endpoints.
- Current:
  - a-share: `qt.gtimg.cn` / `web.ifzq.gtimg.cn` (free public, read-only) ✅
  - currency: `open.er-api.com` (free public, with fallback) ✅
  - enterprise: local sqlite read-only (demo) ✅
  - utils: pure local computation ✅
- Status: pass.

## 3. No local path dependencies

- Method: `grep -rE 'C:\\|/home/|/Users/'` in code.
- Current: code only uses `Path(__file__)` relative location; Dockerfile uses container path `/app` (not a personal path).
- Status: pass.

## 4. README conversion page

- Method: understandable in 30 seconds — first screen one-line purpose + call example + parameter table + return fields + free quota.
- Current: all 4 Servers have READMEs; the flagship has complete call examples, parameter table, return fields, and quota notes.
- Status: pass.

## 5. Privacy & logs

- Method: check whether user input is collected / plaintext logs / data requiring authorization.
- Current: no log output, no user input collection, no authorized data touched.
- Status: pass.

## 6. Pricing strategy

- Method: new tools free/low-price for traction, raise price after accumulating reviews and call volume.
- Current: Apify/MCPize set to free, Agensi set to $3, all with price-raise paths noted.
- Status: pass.

## Conclusion

All 6 items pass, ready for the listing process. Platform account registration, tax, and actual publishing are external actions to be executed by the owner, outside the software delivery scope.
