"""Embodied example 2/3: mobile-robot navigation verification.

Scenario: a mobile robot claims it reached the goal. criterion-kit checks the
odometry / event log on disk instead:

1. arrival radius   -- final position within 0.15 m of the goal (continuous);
2. collision-free   -- zero collision events in the log (hard safety rule);
3. time limit       -- elapsed time <= 60 s (continuous upper bound).

Run:
    pip install criterion-kit
    python examples/embodied/navigation_example.py

Expected output: the PASS log passes; the FAIL log is rejected (collision
event recorded), even though the robot did reach the goal.
"""

import json
import math
import tempfile
from pathlib import Path

from criterion_kit import Acceptance, CriteriaSet, Criterion

# ---- simulated odometry log (replace with your real robot/sim recorder) ----

PASS_LOG = {
    "task": "navigate from dock to workbench",
    "goal_xy_m": [2.40, 1.10],
    "metrics": {"final_xy_m": [2.33, 1.04], "elapsed_s": 41.7},
    "events": [{"type": "start"}, {"type": "waypoint"}, {"type": "arrived"}],
}

FAIL_LOG = {
    "task": "navigate from dock to workbench",
    "goal_xy_m": [2.40, 1.10],
    "metrics": {"final_xy_m": [2.38, 1.09], "elapsed_s": 38.2},
    "events": [{"type": "start"}, {"type": "collision"}, {"type": "arrived"}],
}

# ---- criteria defined BEFORE the run (set the ruler first) ----


def build_criteria(log_path: str) -> CriteriaSet:
    """All checkers read the on-disk log only; verbal claims never count."""

    def read_log() -> dict:
        return json.loads(Path(log_path).read_text(encoding="utf-8"))

    def arrived_within_radius() -> bool:
        # continuous threshold: final position within 0.15 m of the goal
        log = read_log()
        gx, gy = log["goal_xy_m"]
        fx, fy = log["metrics"]["final_xy_m"]
        return math.hypot(gx - fx, gy - fy) <= 0.15

    def collision_free() -> bool:
        # hard safety rule: any collision event fails the whole task
        return not any(e.get("type") == "collision" for e in read_log()["events"])

    def within_time_budget() -> bool:
        # continuous upper bound: elapsed time must stay under 60 s
        return float(read_log()["metrics"]["elapsed_s"]) <= 60.0

    return CriteriaSet(
        task="navigation: arrival radius, collision-free path, time budget",
        criteria=[
            Criterion("n1", "custom", {"checker": arrived_within_radius},
                      "final position within 0.15 m of goal (arrival radius)"),
            Criterion("n2", "custom", {"checker": collision_free},
                      "zero collision events (hard safety rule)"),
            Criterion("n3", "custom", {"checker": within_time_budget},
                      "elapsed time <= 60 s (time budget)"),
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
    ok = run_case("navigation-pass", PASS_LOG, expect_pass=True)
    ok &= run_case("navigation-fail", FAIL_LOG, expect_pass=False)
    print("\nRESULT:", "OK" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
