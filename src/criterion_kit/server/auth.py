"""auth: real API-key authentication and per-call audit logging.

Design intent: authentication must actually reject invalid keys (fail-closed).
This is a deliberate contrast with gateways whose auth layer is decorative.

- Keys are read from the environment variable ``CRITERION_KIT_API_KEYS``
  (comma-separated). No keys configured means every request is rejected.
- Every call appends one JSON line to the audit log (default
  ``./criterion_kit_audit.log``, override with ``CRITERION_KIT_AUDIT_LOG``).
- Audit lines never contain key values, only a short SHA-256 fingerprint.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

DEFAULT_AUDIT_LOG = "criterion_kit_audit.log"


def _fingerprint(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


class AuthError(Exception):
    """Raised when a request fails authentication."""


class QuotaExceededError(AuthError):
    """Raised when a key has used up its free verification quota."""


class ApiKeyStore:
    """Environment-backed key store with a per-key usage quota."""

    def __init__(self, *, env_var: str = "CRITERION_KIT_API_KEYS",
                 quota_env_var: str = "CRITERION_KIT_FREE_QUOTA",
                 default_quota: int = 20):
        raw = os.environ.get(env_var, "")
        self._keys: dict[str, int] = {}
        for k in raw.split(","):
            k = k.strip()
            if k:
                self._keys[k] = 0
        try:
            self.quota = int(os.environ.get(quota_env_var, default_quota))
        except ValueError:
            self.quota = default_quota
        self._usage: dict[str, int] = {k: 0 for k in self._keys}

    @property
    def configured(self) -> bool:
        return bool(self._keys)

    def authenticate(self, provided: str) -> str:
        """Return the key fingerprint on success; raise AuthError otherwise."""
        if not self.configured:
            raise AuthError(
                "authentication not configured: set CRITERION_KIT_API_KEYS "
                "(server refuses all requests until real keys exist)")
        if not provided:
            raise AuthError("missing API key")
        if provided not in self._keys:
            raise AuthError("invalid API key")
        return _fingerprint(provided)

    def consume(self, provided: str) -> int:
        """Consume one free-quota unit; return remaining quota."""
        if provided not in self._keys:
            raise AuthError("invalid API key")
        self._usage[provided] += 1
        remaining = self.quota - self._usage[provided]
        if remaining < 0:
            raise QuotaExceededError(
                f"free quota exhausted ({self.quota} verifications used); "
                "upgrade to continue")
        return remaining


class AuditLog:
    """Append-only JSONL audit trail; one line per authenticated call."""

    def __init__(self, path: str | None = None):
        self.path = path or os.environ.get("CRITERION_KIT_AUDIT_LOG",
                                           DEFAULT_AUDIT_LOG)

    def record(self, *, key_fp: str, action: str, outcome: str,
               detail: str = "") -> None:
        entry = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "key_fp": key_fp,
            "action": action,
            "outcome": outcome,
            "detail": detail,
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def entries(self) -> list[dict]:
        p = Path(self.path)
        if not p.exists():
            return []
        return [json.loads(line) for line in
                p.read_text(encoding="utf-8").splitlines() if line.strip()]
