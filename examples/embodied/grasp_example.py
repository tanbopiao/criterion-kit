"""Embodied example 1/3: grasp (pick-and-place) verification.

Scenario: a robot claims it picked up an object and placed it on the target
spot. criterion-kit refuses to trust the claim: every criterion is checked
against a sensor log on disk (simulated here as JSON -- swap in your real
robot log / sim recorder as the data source).

Criteria embody three embodied-specific patterns:
1. continuous thresholds  -- displacement must reach a metric target;
2. safety hard limits     -- grip force above the limit fails the WHOLE task;
3. evidence on disk       -- drop events are read from the log, never from
   the agent's verbal report.

Run:
    pip install criterion-kit
    python examples/embodied/grasp_example.py

Expected output: the PASS log passes all criteria; the FAIL log is rejected
(grip force over limit), demonstrating fail-closed behavior.
"""

import json
import tempfile
from pathlib import Path

from criterion_kit import Acceptance, CriteriaSet, Criterion

# ---- simulated sensor log (replace with your real robot/sim recorder) ----

PASS_LOG = {
    "task": "pick up the red cube, place it on the target pad",
    "metrics": {"object_displacement_m": 0.42, "max_grip_force_n": 18.5},
    "events": [{"type": "grasp"}, {"type": "lift"}, {"type": "place"}],
    "final_state": {"object_on_target_pad": True},
}

FAIL_LOG = {
    "task": "pick up the red cube, place it on the target pad",
    "metrics": {"object_displacement_m": 0.42, "max_grip_force_n": 31.2},
    "events": [{"type": "grasp"}, {"type": "lift"}, {"type": "drop"}, {"type": "place"}],
    "final_state": {"object_on_target_pad": True},
}

# ---- criteria defined BEFORE the run (set the ruler first) ----


def build_criteria(log_path: str) -> CriteriaSet:
    """All checkers read the on-disk log only; verbal claims never count."""

    def read_log() -> dict:
        return json.loads(Path(log_path).read_text(encoding="utf-8"))

    def displacement_ok() -> bool:
        # continuous threshold: object must move at least 0.30 m
        return float(read_log()["metrics"]["object_displacement_m"]) >= 0.30

    def grip_force_safe() -> bool:
        # safety hard limit: any reading above 25 N fails the whole task
        return float(read_log()["metrics"]["max_grip_force_n"]) <= 25.0

    def no_drop_event() -> bool:
        # evidence on disk: scan recorded events, ignore the agent's story
        return not any(e.get("type") == "drop" for e in read_log()["events"])

    return CriteriaSet(
        task="grasp: pick and place with displacement, force and drop checks",
        criteria=[
            Criterion("g1", "custom", {"checker": displacement_ok},
                      "object displacement >= 0.30 m (continuous threshold)"),
            Criterion("g2", "custom", {"checker": grip_force_safe},
                      "max grip force <= 25 N (safety hard limit)"),
            Criterion("g3", "custom", {"checker": no_drop_event},
                      "no drop event in the sensor log (evidence on disk)"),
        ],
    )


def run_case(name: str, log: dict, expect_pass: bool) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        log_path = str(Path(tmp) / f"{name}.json")
        Path(log_path).write_text(json.dumps(log, ensure_ascii=False), encoding="utf-8")

        criteria = build_criteria(log_path)
        report = Acceptance().check(criteria, artifact=None)

        print(f"\n[{name}] all_passed={report.all_passed}")
        for v in report.verdicts:
            print(f"  {v.criterion_id}: {'PASS' if v.passed else 'FAIL'} - {v.detail}")
        return report.all_passed == expect_pass


def main() -> int:
    ok = run_case("grasp-pass", PASS_LOG, expect_pass=True)
    ok &= run_case("grasp-fail", FAIL_LOG, expect_pass=False)
    print("\nRESULT:", "OK" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
