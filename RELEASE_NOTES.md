## v0.2.1 — chat demo compatibility and onboarding

This patch fixes the injectable deterministic demo adapter for the supported text-chat API. It remains a synthetic, prompt-based adapter, not a simulated real model.

- Synthetic chat history now works with deterministic demo providers, with HTTP, usage, trace and streaming-rejection regression coverage ([#8](https://github.com/MyGitmyth/smart-llm-gateway/pull/8), thanks @gavloz-dev).
- New reproducible curl smoke examples for successful chat and rejected streaming ([#4](https://github.com/MyGitmyth/smart-llm-gateway/pull/4), thanks @KristofersJurevics).
- New [quickstart](https://github.com/MyGitmyth/smart-llm-gateway/blob/main/docs/QUICKSTART.md), [roadmap](https://github.com/MyGitmyth/smart-llm-gateway/blob/main/ROADMAP.md) and usage feedback template.
- Release automation validates wheel and source metadata against the project version and preserves existing release assets.

Download the wheel/source distribution from the release assets. The package is not published on PyPI. The browser lab and benchmarks use synthetic scenarios; the real local Ollama/Redis integration is verified separately. Paid cloud adapters are tested with substitutes. Streaming, tools and multimodal requests remain unsupported, and no production security guarantee is made.
