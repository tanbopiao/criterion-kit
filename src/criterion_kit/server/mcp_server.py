"""criterion-kit MCP server.

Exposes the three capabilities (criteria-first, mechanical acceptance,
failure rework) as MCP tools so external agents gain trustworthy-delivery
behavior out of the box.

Run:
    python -m criterion_kit.server.mcp_server

Host config example:
    {"mcpServers": {"criterion-kit": {
        "command": "python", "args": ["-m", "criterion_kit.server.mcp_server"]}}}
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Allow running from a source checkout without installation.
_SRC = Path(__file__).resolve().parents[3]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from .. import Acceptance, Artifact, CriterionFront, Rework, FailureRecord  # noqa: E402

mcp = FastMCP("criterion-kit")


@mcp.tool()
def build_criteria(task: str, output_path: str | None = None) -> str:
    """Turn a task description into an executable acceptance-criteria set.

    Call this BEFORE doing the work: the returned criteria are the ruler
    that the deliverable will be measured against.
    """
    cs = CriterionFront().build(task, output_path=output_path)
    return json.dumps(cs.to_dict(), ensure_ascii=False)


@mcp.tool()
def verify_artifact(criteria_json: str, artifact_path: str | None = None,
                    artifact_text: str | None = None,
                    artifact_url: str | None = None) -> str:
    """Verify a deliverable against a criteria set (from build_criteria).

    Only on-disk files, fetched URLs or explicit text count as evidence.
    Returns a per-criterion verdict report; all_passed=false means not done.
    """
    cs_dict = json.loads(criteria_json)
    from ..criterion_front import CriteriaSet, Criterion
    cs = CriteriaSet(task=cs_dict["task"], criteria=[
        Criterion(**c) for c in cs_dict["criteria"]])
    artifact = Artifact(path=artifact_path, url=artifact_url, text=artifact_text)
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
    return json.dumps(report.to_dict(), ensure_ascii=False)


@mcp.tool()
def distill_failure(task: str, mode: str, symptom: str,
                    hypothesis: str = "", refuted_by: str = "",
                    rule_id: str = "R1", rule: str = "") -> str:
    """Classify a failure and distill it into a reusable negative truth.

    Every failure becomes a regression asset, not a burned cost.
    """
    r = Rework()
    rec = FailureRecord(task=task, mode=mode, symptom=symptom,
                        hypothesis=hypothesis, refuted_by=refuted_by)
    truth = r.distill(rule_id, rec, rule or symptom)
    return json.dumps(truth.__dict__, ensure_ascii=False)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
