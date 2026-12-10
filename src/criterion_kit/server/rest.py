"""criterion-kit REST facade (OpenAI-client-friendly).

Minimal HTTP service: send a task and an artifact, get back a mechanical
verdict plus a provenance envelope. Real API-key auth on every route;
every call is audit-logged.

Run:
    CRITERION_KIT_API_KEYS="sk-demo-1" uvicorn criterion_kit.server.rest:app

Endpoints:
    GET  /health          liveness (no auth)
    POST /v1/verify       verify an artifact against a task's criteria
    POST /v1/failures     register a failure and distill a negative truth
"""

from __future__ import annotations

import hashlib
import json
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from .. import Acceptance, Artifact, CriterionFront, FailureRecord, Rework
from .auth import (ApiKeyStore, AuthError, AuditLog, QuotaExceededError,
                   _fingerprint)

app = FastAPI(title="criterion-kit", version="0.2.0")

_store = ApiKeyStore()
_audit = AuditLog()


class VerifyRequest(BaseModel):
    task: str
    output_path: str | None = None
    artifact_path: str | None = None
    artifact_text: str | None = None
    artifact_url: str | None = None


class FailureRequest(BaseModel):
    task: str
    mode: str
    symptom: str
    hypothesis: str = ""
    refuted_by: str = ""
    rule_id: str = "R1"
    rule: str = ""


def _envelope(*, action: str, payload: dict, key_fp: str,
              remaining: int | None = None) -> dict:
    """Provenance envelope: who verified what, when, against which criteria."""
    env = {
        "envelope_version": "0.1",
        "envelope_id": str(uuid.uuid4()),
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "action": action,
        "key_fingerprint": key_fp,
        "payload": payload,
        "payload_sha256": hashlib.sha256(
            json.dumps(payload, sort_keys=True, ensure_ascii=False)
            .encode("utf-8")).hexdigest(),
    }
    if remaining is not None:
        env["quota_remaining"] = remaining
    return env


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "criterion-kit", "version": "0.2.0"}


@app.post("/v1/verify")
def verify(req: VerifyRequest, authorization: str = Header(default="")) -> dict:
    key = authorization.removeprefix("Bearer ").strip()
    try:
        key_fp = _store.authenticate(key)
    except AuthError as exc:
        _audit.record(key_fp="-", action="verify", outcome="rejected",
                      detail=str(exc))
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    try:
        cs = CriterionFront().build(req.task, output_path=req.output_path)
        artifact = Artifact(path=req.artifact_path, url=req.artifact_url,
                            text=req.artifact_text)
        # numeric_result criteria compare against evidence: if the artifact
        # carries a number, feed it into the criterion before checking.
        if artifact is not None:
            try:
                content = artifact.load()
            except Exception:
                content = ""
            import re as _re
            for c in cs.criteria:
                if c.kind == "numeric_result" and c.params.get("actual") is None:
                    m = _re.search(r"\d+", content or "")
                    if m:
                        c.params["actual"] = int(m.group(0))
        report = Acceptance().check(cs, artifact)
        remaining = _store.consume(key)
        payload = report.to_dict()
        env = _envelope(action="verify", payload=payload, key_fp=key_fp,
                        remaining=remaining)
        _audit.record(key_fp=key_fp, action="verify",
                      outcome="passed" if report.all_passed else "failed",
                      detail=f"envelope={env['envelope_id']}")
        return env
    except QuotaExceededError as exc:
        _audit.record(key_fp=key_fp, action="verify", outcome="quota_exceeded",
                      detail=str(exc))
        raise HTTPException(status_code=402, detail=str(exc)) from exc
    except Exception as exc:  # fail-closed
        _audit.record(key_fp=key_fp, action="verify", outcome="error",
                      detail=str(exc))
        raise HTTPException(status_code=400, detail=f"error: {exc}") from exc


@app.post("/v1/failures")
def failures(req: FailureRequest, authorization: str = Header(default="")) -> dict:
    key = authorization.removeprefix("Bearer ").strip()
    try:
        key_fp = _store.authenticate(key)
    except AuthError as exc:
        _audit.record(key_fp="-", action="failures", outcome="rejected",
                      detail=str(exc))
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    r = Rework()
    rec = FailureRecord(task=req.task, mode=req.mode, symptom=req.symptom,
                        hypothesis=req.hypothesis, refuted_by=req.refuted_by)
    truth = r.distill(req.rule_id, rec, req.rule or req.symptom)
    payload = truth.__dict__
    env = _envelope(action="failures", payload=payload, key_fp=key_fp)
    _audit.record(key_fp=key_fp, action="failures", outcome="distilled",
                  detail=f"rule={req.rule_id}")
    return env
