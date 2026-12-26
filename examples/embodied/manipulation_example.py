"""Embodied example 3/3: manipulation (open a drawer) verification.

Scenario: a robot arm claims it opened the drawer. criterion-kit checks the
process log on disk for three embodied-specific dimensions:

1. completion degree -- drawer opened to >= 90% of the commanded travel;
2. process safety    -- joint torque stayed under limit AND no unexpected
   contact force was measured near the human zone during the motion;
3. end state         -- drawer still open and nothing spilled, read from the
   final-state snapshot.

Run:
    pip install criterion-kit
    python examples/embodied/manipulation_example.py

Expected output: the PASS log passes; the FAIL log is rejected (torque spike
during the motion), even though the drawer ended up open.
"""

import json
import tempfile
from pathlib import Path

from criterion_kit import Acceptance, CriteriaSet, Criterion

# ---- simulated process log (replace with your real robot/sim recorder) ----

PASS_LOG = {
    "task": "open the supply drawer",
    "metrics": {
        "opening_m": 0.24,          # commanded travel: 0.25 m
        "max_joint_torque_nm": 3.1,  # limit: 4.0 Nm
        "max_human_zone_force_n": 0.0,
    },
    "final_state": {"drawer_open": True, "spilled": False},
}

FAIL_LOG = {
    "task": "open the supply drawer",
    "metrics": {
        "opening_m": 0.24,
        "max_joint_torque_nm": 5.6,  # over the 4.0 Nm limit mid-motion
        "max_human_zone_force_n": 0.0,
    },
    "final_state": {"drawer_open": True, "spilled": False},
}

# ---- criteria defined BEFORE the run (set the ruler first) ----


def build_criteria(log_path: str) -> CriteriaSet:
    """All checkers read the on-disk log only; verbal claims never count."""

    def read_log() -> dict:
        return json.loads(Path(log_path).read_text(encoding="utf-8"))

    def completion_ok() -> bool:
        # completion degree: opened to >= 90% of the commanded 0.25 m travel
        return float(read_log()["metrics"]["opening_m"]) >= 0.90 * 0.25

    def process_safe() -> bool:
        # process safety: torque under limit AND no force near the human zone
        m = read_log()["metrics"]
        return (float(m["max_joint_torque_nm"]) <= 4.0
                and float(m["max_human_zone_force_n"]) <= 0.0)

    def end_state_ok() -> bool:
        # end state: drawer still open, nothing spilled
        fs = read_log()["final_state"]
        return bool(fs.get("drawer_open")) and not fs.get("spilled", False)

    return CriteriaSet(
        task="manipulation: completion degree, process safety, end state",
        criteria=[
            Criterion("m1", "custom", {"checker": completion_ok},
                      "drawer opened to >= 90% of commanded travel (completion)"),
            Criterion("m2", "custom", {"checker": process_safe},
                      "torque <= 4.0 Nm and zero human-zone force (process safety)"),
            Criterion("m3", "custom", {"checker": end_state_ok},
                      "drawer open and nothing spilled (end state)"),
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
    ok = run_case("manipulation-pass", PASS_LOG, expect_pass=True)
    ok &= run_case("manipulation-fail", FAIL_LOG, expect_pass=False)
    print("\nRESULT:", "OK" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
