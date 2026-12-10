"""rework: classify failures and distill them into reusable negative truths.

Every failure becomes a regression asset, not a burned cost.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

FAILURE_MODES = ("loop", "false_completion", "budget_exhausted", "drift", "other")


@dataclass
class FailureRecord:
    task: str
    mode: str  # one of FAILURE_MODES
    symptom: str
    hypothesis: str = ""
    refuted_by: str = ""  # evidence that refuted the hypothesis, if any

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class NegativeTruth:
    rule_id: str
    mode: str
    rule: str  # distilled, checkable statement
    source_failures: list[str] = field(default_factory=list)


class Rework:
    """Classify failures, distill negative truths, persist them as JSON."""

    def classify(self, record: FailureRecord) -> str:
        if record.mode not in FAILURE_MODES:
            return "other"
        return record.mode

    def distill(self, rule_id: str, record: FailureRecord, rule: str) -> NegativeTruth:
        return NegativeTruth(rule_id=rule_id, mode=self.classify(record),
                             rule=rule, source_failures=[record.symptom])

    def save(self, truths: list[NegativeTruth], path: str) -> None:
        Path(path).write_text(
            json.dumps([t.__dict__ for t in truths], ensure_ascii=False, indent=2),
            encoding="utf-8")

    def load(self, path: str) -> list[NegativeTruth]:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return [NegativeTruth(**d) for d in raw]

    def regression_suite(self, truths: list[NegativeTruth]) -> list[str]:
        """Each negative truth becomes one regression check description."""
        return [f"[{t.rule_id}] {t.rule}" for t in truths]
