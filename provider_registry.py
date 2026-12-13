#!/usr/bin/env python3
"""Probe OpenAI-compatible providers listed in a local registry file.

The registry names an environment variable per provider; secret values are
read from the environment at run time, sent only to that provider's own
base_url, and never printed or written to the results file.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

def load_registry(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or not data:
        raise ValueError("registry must be a non-empty JSON object")
    for name, cfg in data.items():
        if not isinstance(cfg, dict):
            raise ValueError(f"{name}: entry must be an object")
        for field in ("base_url", "api_key_env"):
            if not cfg.get(field):
                raise ValueError(f"{name}: missing {field}")
        if not str(cfg["base_url"]).startswith(("https://", "http://127.0.0.1", "http://localhost")):
            raise ValueError(f"{name}: base_url must be https (or loopback http)")
    return data

def _request(url, key, payload=None, timeout=20):
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=body, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    })
    started = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read() or b"{}"), round((time.monotonic()-started)*1000)
    except urllib.error.HTTPError as e:
        return e.code, {}, round((time.monotonic()-started)*1000)
    except Exception:
        return 0, {}, round((time.monotonic()-started)*1000)

def probe(name, cfg, timeout=20, chat=False):
    """Return a result dict containing no secret material."""
    key = os.environ.get(cfg["api_key_env"], "")
    result = {"provider": name, "key_present": bool(key),
              "models_status": None, "models_count": None,
              "chat_status": None, "latency_ms": None}
    if not key:
        result["note"] = "env var not set; skipped"
        return result
    base = str(cfg["base_url"]).rstrip("/")
    status, body, ms = _request(base + "/models", key, timeout=timeout)
    result.update(models_status=status, latency_ms=ms)
    if isinstance(body.get("data"), list):
        result["models_count"] = len(body["data"])
    if chat and cfg.get("model"):
        status, _body, ms = _request(base + "/chat/completions", key, {
            "model": cfg["model"],
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 1,
        }, timeout=timeout)
        result.update(chat_status=status, latency_ms=ms)
    return result

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registry", default=os.environ.get("PROVIDER_REGISTRY", "providers.local.json"))
    ap.add_argument("--chat", action="store_true", help="also send a 1-token chat probe")
    ap.add_argument("--timeout", type=float, default=20)
    ap.add_argument("--out", help="write results JSON to this path")
    args = ap.parse_args(argv)
    try:
        registry = load_registry(args.registry)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    results = [probe(n, c, timeout=args.timeout, chat=args.chat) for n, c in registry.items()]
    for r in results:
        print(f"{r['provider']}: key={'yes' if r['key_present'] else 'no'} "
              f"models={r['models_status']} count={r['models_count']} "
              f"chat={r['chat_status']} latency_ms={r['latency_ms']}")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
