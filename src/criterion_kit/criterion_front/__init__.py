"""criterion_front: turn a task description into an executable acceptance-criteria set.

Design note: criteria are defined BEFORE work starts ("set the ruler first"),
so downstream acceptance can compare artifacts against them mechanically.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


@dataclass
class Criterion:
    """One executable completion criterion."""

    criterion_id: str
    kind: str  # "file_exists" | "file_contains" | "text_contains" | "numeric_result" | "custom"
    params: dict[str, Any] = field(default_factory=dict)
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"criterion_id": self.criterion_id, "kind": self.kind,
                "params": self.params, "description": self.description}


@dataclass
class CriteriaSet:
    """A set of criteria that together define "task done"."""

    task: str
    criteria: list[Criterion] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"task": self.task, "criteria": [c.to_dict() for c in self.criteria]}


class CriterionFront:
    """Builds a CriteriaSet from a task description.

    v0.1 scope: rule-based extraction for common task shapes.
    TODO: LLM-assisted criterion synthesis behind the same interface.
    """

    _NUMERIC = re.compile(r"(?:sum|total|count|result)\D*?(\d+)", re.IGNORECASE)

    def build(self, task: str, *, output_path: Optional[str] = None) -> CriteriaSet:
        cs = CriteriaSet(task=task)
        if output_path:
            cs.criteria.append(Criterion(
                criterion_id="c1", kind="file_exists",
                params={"path": output_path},
                description="Expected artifact file exists on disk."))
        m = self._NUMERIC.search(task)
        if m:
            cs.criteria.append(Criterion(
                criterion_id=f"c{len(cs.criteria) + 1}", kind="numeric_result",
                params={"expected": int(m.group(1))},
                description=f"Numeric result equals {m.group(1)}."))
        if not cs.criteria:
            cs.criteria.append(Criterion(
                criterion_id="c1", kind="text_contains",
                params={"text": task},
                description="Deliverable text addresses the task description."))
        return cs

    def register_custom(self, cs: CriteriaSet, criterion_id: str,
                        checker: Callable[[], bool], description: str = "") -> Criterion:
        """Attach a caller-provided executable check."""
        c = Criterion(criterion_id=criterion_id, kind="custom",
                      params={"checker": checker}, description=description)
        cs.criteria.append(c)
        return c
