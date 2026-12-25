# Project roadmap

Smart LLM Gateway is an early-stage, MIT-licensed reliability gateway for developers experimenting with local and operator-configured LLM providers. The roadmap prioritizes a usable, reproducible local workflow over feature parity with larger gateways. Items below are proposals, not delivery commitments.

## Current baseline

- Limited non-streaming OpenAI-style chat API and native completion endpoint.
- Ordered failover, bounded retries, team budget reservations, rate limits and trace metadata.
- Synthetic browser lab, real local Ollama integration in CI, Docker Compose and versioned GitHub release assets.
- See the [README](README.md) for limitations and [Releases](https://github.com/MyGitmyth/smart-llm-gateway/releases) for verified shipped versions.

## Next maintenance milestone

- [ ] Review and verify incoming contributions; close linked issues when their acceptance criteria pass.
- [ ] Ensure configurable rate limiting handles boundary values consistently with Redis expiry behavior ([#1](https://github.com/MyGitmyth/smart-llm-gateway/issues/1)).
- [x] Improve deterministic chat adapter compatibility ([#5](https://github.com/MyGitmyth/smart-llm-gateway/issues/5)).
- [ ] Collect real installation feedback and resolve reproducible onboarding problems.
- [ ] Cut the next release after CI, update changelog and acknowledge accepted contributions. See the [release procedure](docs/RELEASING.md).

## Distribution and usability

- [ ] Set up PyPI distribution with verified project ownership and trusted publishing; publish only verified, versioned artifacts.
- [x] Publish a no-paid-key quickstart and curl smoke examples.
- [ ] Expand small reproducible client examples based on actual user needs.
- [ ] Evaluate operator-configured timeouts, explicit request cancellation, and additional error cases.

## Longer-term reliability research

- Explore shared circuit state and a distributed ledger, with concurrency and failure-mode tests before claiming distributed guarantees.
- Evaluate streaming, tool calls and provider-specific accounting independently; unsupported inputs must continue to fail explicitly until supported.
- Document which requests and metadata may be transmitted to configured providers.

## Contribute or give feedback

Read [CONTRIBUTING.md](CONTRIBUTING.md), browse [open issues](https://github.com/MyGitmyth/smart-llm-gateway/issues), or report a real installation or usage experience. Priorities may change based on reproducible problems and feedback. Report security concerns following [SECURITY.md](SECURITY.md); never publish credentials or confidential logs.
