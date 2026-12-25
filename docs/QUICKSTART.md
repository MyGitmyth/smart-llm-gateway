# Five-minute quickstart

Smart LLM Gateway is a local-first experimental gateway for evaluating provider failover, per-team limits and request accounting. No paid provider or API key is needed to explore its reliability scenarios.

## 1. Try it in your browser (no installation)

Open the [interactive reliability lab](https://mygitmyth.github.io/MyGitmyth/demos/gateway/).
Select **provider outage** and run a request; the deterministic scenario injects failures and routes to a backup. Try **team isolation** or **budget exhaustion** next.

These are synthetic demonstrations, not live inference or production benchmarks.

## 2. Run the lab locally

Requires Python 3.10 or newer. From your terminal:

```bash
git clone https://github.com/MyGitmyth/smart-llm-gateway.git
cd smart-llm-gateway
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[api]'
python -m uvicorn llm_gateway.api:app --host 127.0.0.1 --port 8088
```

On Windows PowerShell, activate the environment using `.venv\Scripts\Activate.ps1` instead. Open http://127.0.0.1:8088/ and use the lab. You can inspect the local API at http://127.0.0.1:8088/docs.

Prefer a versioned install? Download the Python wheel from [GitHub Releases](https://github.com/MyGitmyth/smart-llm-gateway/releases), then follow the release installation instructions in the [README](../README.md#install-a-release). The package is not yet on PyPI.

## 3. Use a real local model (optional)

If you have Ollama available, follow [real local provider mode](../README.md#real-local-provider-mode) for a configured team token and a local model. The gateway exposes a limited, non-streaming text subset of the OpenAI chat API. It does not provide free cloud inference and is not ready for public internet exposure.

## Tell us what worked

If you try the gateway, please share an [installation or usage report](https://github.com/MyGitmyth/smart-llm-gateway/issues/new?template=usage_feedback.md). A failed setup is just as useful as a successful one. Include the version and reproducible steps; never include actual tokens, provider keys, prompts containing private data, or organization details you cannot share.

For changes, see [Contributing](../CONTRIBUTING.md). For limitations and future work, see the [roadmap](../ROADMAP.md).
