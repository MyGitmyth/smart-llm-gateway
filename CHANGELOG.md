# Changelog

## Unreleased

- Operator-configurable request rate-limit settings (`GATEWAY_RATE_LIMIT_CAPACITY`, `GATEWAY_RATE_LIMIT_REFILL_PER_SECOND`) with bounded validation, applied to both the in-process and Redis token buckets.

## v0.2.1

- Fix deterministic demo adapter chat-history compatibility and add a regression test ([#8](https://github.com/MyGitmyth/smart-llm-gateway/pull/8), @gavloz-dev).
- Document bounded curl smoke tests for chat and unsupported streaming ([#4](https://github.com/MyGitmyth/smart-llm-gateway/pull/4), @KristofersJurevics).
- Add a quickstart, public roadmap, and real installation feedback template.
- Verify wheel and source metadata against the project version; derive GitHub release tag and API metadata from the package version.

## v0.2.0

- Limited OpenAI-style text chat completions and model discovery, with explicit rejection of unsupported features.
- Multi-turn role preservation across configured provider routes; existing per-team budgets, rate limits and failover remain in effect.
- Optional Ollama Compose profile, Prometheus/Grafana smoke verification and a reproducible synthetic latency benchmark.
- Python distribution metadata, wheel and source distribution builds, and an automated GitHub release gated on verification.
- Contribution and security reporting guidelines.

## v0.1.0

- Initial local-first gateway, reliability lab, native completion endpoint, quota accounting and live Redis/Ollama integration.
