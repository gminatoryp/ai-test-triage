from dataset import Case
from score import Prediction, score_report

from triage.models import Failure


def prediction(label, category, reviewed=True):
    failure = Failure("t", "a.ts", 1, "", ["failed"])
    return Prediction(Case("case-001", "development", "some_fault", label, reviewed, failure), category, "rule:x", 0.002)


def test_counts_correct_unsure_and_wrong_separately():
    report = score_report("Test", [
        prediction("product_bug", "product_bug"),
        prediction("product_bug", "test_bug"),
        prediction("product_bug", "unsure"),
        prediction("environment", "environment"),
    ])
    assert "Called a test bug or environment problem: **1 of 3 (33%)**" in report
    assert "Left as unsure: 1 of 3 (33%)" in report
    assert "case-001 (some_fault) was called test_bug" in report
    assert "| Correct | 2 of 4 (50%) |" in report
    assert "| Unsure | 1 of 4 (25%) |" in report
    assert "| Wrong | 1 of 4 (25%) |" in report
    assert "| Correct when it gave an answer | 2 of 3 (67%) |" in report
    assert "| **product_bug** | 1 | 1 | 0 | 1 |" in report
    assert "| test_bug | none |" in report
    assert "2.00 ms" in report
    assert "not yet reviewed" not in report


def test_says_when_labels_are_not_reviewed():
    assert "1 of 1 labels are proposed" in score_report("Test", [prediction("test_bug", "unsure", reviewed=False)])
