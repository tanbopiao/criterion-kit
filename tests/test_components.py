import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from criterion_kit import (Acceptance, Artifact, CriteriaSet, Criterion,
                           CriterionFront, FailureRecord, Rework)


# ---------- criterion_front ----------
def test_front_file_and_numeric():
    cs = CriterionFront().build("compute the sum: 2277", output_path="out.txt")
    kinds = [c.kind for c in cs.criteria]
    assert "file_exists" in kinds and "numeric_result" in kinds


def test_front_fallback_text():
    cs = CriterionFront().build("write a haiku about rain")
    assert cs.criteria[0].kind == "text_contains"


def test_front_custom_checker():
    cs = CriteriaSet(task="t")
    CriterionFront().register_custom(cs, "cx", lambda: True, "always pass")
    assert cs.criteria[0].kind == "custom"


# ---------- acceptance ----------
def test_accept_file_exists(tmp_path):
    p = tmp_path / "artifact.txt"
    p.write_text("hello", encoding="utf-8")
    cs = CriteriaSet(task="t", criteria=[Criterion("c1", "file_exists", {"path": str(p)})])
    assert Acceptance().check(cs, Artifact(path=str(p))).all_passed


def test_accept_fail_closed_on_missing():
    cs = CriteriaSet(task="t", criteria=[Criterion("c1", "file_exists", {"path": "/no/such"})])
    report = Acceptance().check(cs, Artifact(path="/no/such"))
    assert not report.all_passed and "error" not in report.verdicts[0].detail


def test_accept_numeric_mismatch():
    cs = CriteriaSet(task="t", criteria=[Criterion("c1", "numeric_result",
                                                   {"expected": 5, "actual": 4})])
    assert not Acceptance().check(cs).all_passed


def test_accept_text_contains(tmp_path):
    p = tmp_path / "d.txt"
    p.write_text("the task is done: 2277", encoding="utf-8")
    cs = CriteriaSet(task="2277", criteria=[Criterion("c1", "text_contains", {"text": "2277"})])
    assert Acceptance().check(cs, Artifact(path=str(p))).all_passed


# ---------- rework ----------
def test_rework_classify_valid_and_invalid():
    r = Rework()
    assert r.classify(FailureRecord("t", "loop", "x")) == "loop"
    assert r.classify(FailureRecord("t", "bogus", "x")) == "other"


def test_rework_distill_and_roundtrip(tmp_path):
    r = Rework()
    rec = FailureRecord("t", "loop", "same tool call x3")
    truth = r.distill("R1", rec, "reject runs with 3+ identical tool calls")
    f = tmp_path / "truths.json"
    r.save([truth], str(f))
    loaded = r.load(str(f))
    assert loaded[0].rule_id == "R1" and loaded[0].mode == "loop"


def test_rework_regression_suite():
    r = Rework()
    rec = FailureRecord("t", "false_completion", "claimed done, no artifact")
    truths = [r.distill("R2", rec, "completion requires on-disk artifact")]
    suite = r.regression_suite(truths)
    assert len(suite) == 1 and "R2" in suite[0]
