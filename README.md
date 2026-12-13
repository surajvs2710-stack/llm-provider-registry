# llm-provider-registry

A tiny, stdlib-only toolkit for keeping a local registry of
OpenAI-compatible LLM providers and probing which ones actually answer.

By Suraj Singh. Apache-2.0.

## Why

If you route work across several model providers, "configured" and
"working" are different things: keys expire, models get renamed, and
endpoints move. This tool keeps the registry as data (one JSON file you
own) and probes each entry's `/models` endpoint — and optionally a
1-token `/chat/completions` call — reporting status, model count, and
latency. Results contain no secret material.

## Quick start

```bash
cp providers.example.json providers.local.json   # edit: your providers
export EXAMPLE_A_API_KEY=...                     # keys live in env only
python3 provider_registry.py --registry providers.local.json
python3 provider_registry.py --chat --out probe-results.json
```

## Registry format

```json
{
  "example-a": {
    "base_url": "https://api.example-a.invalid/v1",
    "api_key_env": "EXAMPLE_A_API_KEY",
    "model": "example-model-1"
  }
}
```

- `base_url` — OpenAI-compatible base (must be https, or loopback http).
- `api_key_env` — name of the environment variable holding the key.
  The key itself is never stored in the registry, printed, or written
  to results.
- `model` — optional; used only for the `--chat` probe.

Keep your real registry as `providers.local.json` (git-ignored). Only
placeholder examples belong in version control.

## Tests

```bash
python3 -m pytest tests/ -q
```

See `docs/ARCHITECTURE.md` for the design and its limits.
