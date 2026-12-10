import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest
from criterion_kit import Acceptance, Artifact, CriterionFront
from criterion_kit.server import ApiKeyStore, AuditLog, AuthError, QuotaExceededError


# ---------- auth: real, fail-closed ----------
def test_auth_rejects_when_unconfigured(monkeypatch):
    monkeypatch.delenv("CRITERION_KIT_API_KEYS", raising=False)
    store = ApiKeyStore()
    with pytest.raises(AuthError):
        store.authenticate("anything")


def test_auth_rejects_invalid_key(monkeypatch):
    monkeypatch.setenv("CRITERION_KIT_API_KEYS", "sk-real-1,sk-real-2")
    store = ApiKeyStore()
    with pytest.raises(AuthError):
        store.authenticate("sk-wrong")
    fp = store.authenticate("sk-real-1")
    assert len(fp) == 16  # fingerprint, never the raw key


def test_auth_no_key_value_in_fingerprint(monkeypatch):
    monkeypatch.setenv("CRITERION_KIT_API_KEYS", "sk-secret-value-42")
    store = ApiKeyStore()
    fp = store.authenticate("sk-secret-value-42")
    assert "sk-secret-value-42" not in fp


# ---------- quota: free tier, configurable ----------
def test_quota_default_and_exhaustion(monkeypatch):
    monkeypatch.setenv("CRITERION_KIT_API_KEYS", "sk-q")
    monkeypatch.delenv("CRITERION_KIT_FREE_QUOTA", raising=False)
    store = ApiKeyStore()
    assert store.quota == 20
    for _ in range(20):
        store.consume("sk-q")
    with pytest.raises(QuotaExceededError):
        store.consume("sk-q")


def test_quota_configurable(monkeypatch):
    monkeypatch.setenv("CRITERION_KIT_API_KEYS", "sk-q2")
    monkeypatch.setenv("CRITERION_KIT_FREE_QUOTA", "3")
    store = ApiKeyStore()
    assert store.quota == 3
    for _ in range(3):
        store.consume("sk-q2")
    with pytest.raises(QuotaExceededError):
        store.consume("sk-q2")


# ---------- audit log ----------
def test_audit_log_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("CRITERION_KIT_API_KEYS", "sk-a")
    log = AuditLog(path=str(tmp_path / "audit.log"))
    fp = ApiKeyStore().authenticate("sk-a")
    log.record(key_fp=fp, action="verify", outcome="passed", detail="ok")
    entries = log.entries()
    assert len(entries) == 1
    assert entries[0]["action"] == "verify"
    assert "sk-a" not in json.dumps(entries)  # raw key never logged


# ---------- MCP server tools ----------
def test_mcp_tools_build_and_verify(tmp_path):
    from criterion_kit.server.mcp_server import build_criteria, verify_artifact
    out = tmp_path / "out.txt"
    out.write_text("sum is 2277", encoding="utf-8")
    cs_json = build_criteria("compute the sum: 2277", output_path=str(out))
    cs = json.loads(cs_json)
    assert any(c["kind"] == "numeric_result" for c in cs["criteria"])
    report = json.loads(verify_artifact(cs_json, artifact_path=str(out)))
    assert report["all_passed"] is True


def test_mcp_distill_failure():
    from criterion_kit.server.mcp_server import distill_failure
    truth = json.loads(distill_failure("t", "loop", "same call x3", rule_id="R9"))
    assert truth["rule_id"] == "R9" and truth["mode"] == "loop"


# ---------- REST facade ----------
@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("CRITERION_KIT_API_KEYS", "sk-rest-1")
    monkeypatch.setenv("CRITERION_KIT_AUDIT_LOG", str(tmp_path / "rest-audit.log"))
    from fastapi.testclient import TestClient
    import importlib
    from criterion_kit.server import rest as rest_mod
    importlib.reload(rest_mod)
    return TestClient(rest_mod.app), rest_mod


def test_rest_health(client):
    c, _ = client
    r = c.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_rest_verify_rejects_without_key(client):
    c, _ = client
    r = c.post("/v1/verify", json={"task": "t", "artifact_text": "t"})
    assert r.status_code == 401


def test_rest_verify_rejects_wrong_key(client):
    c, _ = client
    r = c.post("/v1/verify", json={"task": "t", "artifact_text": "t"},
               headers={"Authorization": "Bearer sk-wrong"})
    assert r.status_code == 401


def test_rest_verify_pass_and_envelope(client, tmp_path):
    c, rest_mod = client
    out = tmp_path / "o.txt"
    out.write_text("sum is 2277", encoding="utf-8")
    r = c.post("/v1/verify",
               json={"task": "compute the sum: 2277", "artifact_path": str(out)},
               headers={"Authorization": "Bearer sk-rest-1"})
    assert r.status_code == 200
    body = r.json()
    assert body["payload"]["all_passed"] is True
    assert body["quota_remaining"] == 19
    assert body["payload_sha256"]
    # audit trail recorded the call
    entries = AuditLog(path=rest_mod._audit.path).entries()
    assert any(e["action"] == "verify" and e["outcome"] == "passed" for e in entries)


def test_rest_verify_quota_exceeded(client):
    c, _ = client
    for _ in range(20):
        c.post("/v1/verify", json={"task": "t", "artifact_text": "t"},
               headers={"Authorization": "Bearer sk-rest-1"})
    r = c.post("/v1/verify", json={"task": "t", "artifact_text": "t"},
               headers={"Authorization": "Bearer sk-rest-1"})
    assert r.status_code == 402


def test_rest_failures_distills(client):
    c, _ = client
    r = c.post("/v1/failures",
               json={"task": "t", "mode": "drift", "symptom": "wandered off",
                     "rule_id": "R5"},
               headers={"Authorization": "Bearer sk-rest-1"})
    assert r.status_code == 200
    assert r.json()["payload"]["rule_id"] == "R5"
