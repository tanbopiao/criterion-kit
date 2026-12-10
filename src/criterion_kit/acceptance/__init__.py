"""acceptance: verify deliverables against the criteria set.

Core rule: only on-disk / fetched artifacts count. Verbal claims do not.
"""

from __future__ import annotations

import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


@dataclass
class Verdict:
    criterion_id: str
    passed: bool
    detail: str


@dataclass
class AcceptanceReport:
    task: str
    verdicts: list[Verdict]

    @property
    def all_passed(self) -> bool:
        return all(v.passed for v in self.verdicts)

    def to_dict(self) -> dict[str, Any]:
        return {"task": self.task, "all_passed": self.all_passed,
                "verdicts": [v.__dict__ for v in self.verdicts]}


class Artifact:
    """Generic artifact handle: local file, URL or raw text."""

    def __init__(self, *, path: Optional[str] = None, url: Optional[str] = None,
                 text: Optional[str] = None):
        self.path, self.url, self.text = path, url, text

    def load(self) -> str:
        if self.path is not None:
            return Path(self.path).read_text(encoding="utf-8")
        if self.url is not None:
            with urllib.request.urlopen(self.url, timeout=30) as resp:  # noqa: S310
                return resp.read().decode("utf-8", errors="replace")
        if self.text is not None:
            return self.text
        raise ValueError("empty artifact: set path, url or text")


class Acceptance:
    """Compare artifacts against a CriteriaSet, produce an explainable report."""

    def check(self, criteria_set, artifact: Optional[Artifact] = None) -> AcceptanceReport:
        verdicts: list[Verdict] = []
        for c in criteria_set.criteria:
            verdicts.append(self._check_one(c, artifact))
        return AcceptanceReport(task=criteria_set.task, verdicts=verdicts)

    def _check_one(self, c, artifact: Optional[Artifact]) -> Verdict:
        try:
            if c.kind == "file_exists":
                ok = artifact is not None and artifact.path is not None \
                     and Path(artifact.path).exists()
                return Verdict(c.criterion_id, ok, f"path={c.params.get('path')}")
            if c.kind == "file_contains":
                content = artifact.load() if artifact else ""
                needle = c.params.get("needle", "")
                return Verdict(c.criterion_id, needle in content, f"needle={needle!r}")
            if c.kind == "text_contains":
                content = artifact.load() if artifact else ""
                return Verdict(c.criterion_id, c.params.get("text", "") in content,
                               "task text present in deliverable")
            if c.kind == "numeric_result":
                got = c.params.get("actual")
                ok = got is not None and int(got) == int(c.params["expected"])
                return Verdict(c.criterion_id, ok, f"actual={got}")
            if c.kind == "custom":
                ok = bool(c.params["checker"]())
                return Verdict(c.criterion_id, ok, "custom checker")
            return Verdict(c.criterion_id, False, f"unknown kind {c.kind}")
        except Exception as exc:  # fail-closed: any error means not passed
            return Verdict(c.criterion_id, False, f"error: {exc}")
