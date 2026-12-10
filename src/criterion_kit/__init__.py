"""criterion-kit: define criteria first, verify artifacts mechanically, distill failures.

Three components:
- criterion_front: task description -> executable acceptance-criteria set
- acceptance: artifact-vs-criteria verification with explainable reports
- rework: failure classification and negative-truth distillation
- server: MCP server + OpenAI-client-friendly REST facade (real auth, audit log, free quota)
"""

from .criterion_front import CriteriaSet, Criterion, CriterionFront
from .acceptance import Acceptance, AcceptanceReport, Artifact, Verdict
from .rework import FailureRecord, NegativeTruth, Rework

__version__ = "0.2.0"
__all__ = [
    "CriteriaSet", "Criterion", "CriterionFront",
    "Acceptance", "AcceptanceReport", "Artifact", "Verdict",
    "FailureRecord", "NegativeTruth", "Rework",
]
