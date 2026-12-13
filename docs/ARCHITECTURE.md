# Architecture

One file, three layers:

1. **Registry (data)** — a JSON object mapping a provider label to
   `base_url`, `api_key_env`, and an optional `model`. Validation
   rejects missing fields and non-https remote URLs.
2. **Probe** — for each entry, reads the key from the named environment
   variable, calls `GET {base_url}/models`, and optionally
   `POST {base_url}/chat/completions` with a 1-token ping. HTTP errors
   are recorded as status codes; transport errors as status 0. A
   missing key skips the provider without any network call.
3. **Report** — one line per provider on stdout and, with `--out`, a
   JSON results file. Neither contains keys, headers, or response
   bodies — only provider label, key presence (boolean), statuses,
   model count, and latency.

## Deliberate limits

- Sequential probing; this is a health check, not a load tester.
- OpenAI-compatible shape only (`/models`, `/chat/completions`).
- No retries, no key rotation, no scheduling — wrap it in cron/CI if
  you want periodic checks, and treat a 429 as "stop", not "retry".
