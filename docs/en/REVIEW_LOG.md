# Code Review Log

[中文版](../REVIEW_LOG.md)

Review conclusions per Server, keyed by commit. Only conclusions and verification methods, not the process.

## unit-converter-mcp (commit `3c72321`)

- Scope: conversion precision, edge cases, test effectiveness, zh/en doc symmetry.
- Result: pass. 9 standard-value checks correct (including -40 C = -40 F, 0 K = -273.15 C, Fahrenheit->Kelvin chain, case-insensitive units); 7 tests cover length/weight/temperature/same-unit/cross-category rejection/unsupported units/unit listing.
- Verification: mutation check — deliberately breaking the temperature formula made `test_temperature` fail, confirming the test catches regressions.
- No code changes. Known limit: results rounded to 6 decimals; extreme magnitudes may have floating-point error.

## crypto-utils-mcp (commit `37c0527`)

- Scope: decode exception coverage, hash correctness, encode/decode round-trips, test effectiveness, zh/en doc symmetry.
- Result: pass. `binascii.Error` is a `ValueError` subclass and is caught by `decode_text`; 8 malformed inputs all return error dicts without stack traces; md5/sha256 match standard values; base64/url/hex round-trip correctly.
- Verification: mutation check — adding an extra byte to base64 encoding made `test_base64_roundtrip` fail; zh/en sections symmetric (5/5, 4/4).
- No code changes. Known limit: url decoding returns invalid escapes like `%ZZ` unchanged (standard urllib behavior).

## Related historical reviews

- `0902e89`: fixed the enterprise read-only Server table-whitelist bypass (comma join `FROM a, b` and quoted name `FROM "b"` could read non-whitelisted tables).
- `2100b94` / `7eb0a1d`: added the CTE rejection test and tightened its assertion to "rejected because only SELECT is allowed", avoiding a false-positive pass.
