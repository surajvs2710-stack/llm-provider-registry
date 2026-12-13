import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import provider_registry as pr

def test_example_registry_is_valid():
    reg = pr.load_registry(os.path.join(os.path.dirname(__file__), "..", "providers.example.json"))
    assert set(reg) == {"example-a", "example-b"}

def test_missing_key_is_skipped_without_network(monkeypatch):
    monkeypatch.delenv("EXAMPLE_A_API_KEY", raising=False)
    out = pr.probe("example-a", {"base_url": "https://api.example-a.invalid/v1",
                                  "api_key_env": "EXAMPLE_A_API_KEY"})
    assert out["key_present"] is False and out["models_status"] is None

def test_rejects_plain_http_remote(tmp_path):
    p = tmp_path / "r.json"
    p.write_text(json.dumps({"x": {"base_url": "http://example.invalid/v1", "api_key_env": "X_KEY"}}))
    try:
        pr.load_registry(str(p)); assert False
    except ValueError:
        pass
