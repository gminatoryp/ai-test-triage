import json
import sys

import pytest
import score
from dataset import Case
from score import APPROACHES, Prediction, answers_json, predict, score_report, stability, without_added_evidence

from triage.models import Failure, Result


def prediction(label, category, decided_by="rule:x", reviewed=True, seconds=0.002):
    case = Case("case-001", "development", "some_fault", label, reviewed, Failure("t", "a.ts", 1, "", ["failed"]))
    return Prediction(case, Result(category, [], "why", "next", decided_by), seconds)


RULES = [
    prediction("product_bug", "product_bug"),
    prediction("product_bug", "unsure", "fallback:no_rule_matched"),
    prediction("product_bug", "unsure", "fallback:no_rule_matched"),
    prediction("environment", "environment"),
]
MODEL = [
    RULES[0],
    prediction("product_bug", "test_bug", "llm", seconds=2),
    prediction("product_bug", "unsure", "fallback:quote_not_found", seconds=4),
    RULES[3],
]


@pytest.mark.parametrize("line", [
    "| Called a test bug or environment problem | 0 of 3 (0%) | 1 of 3 (33%) |",
    "| Left as unsure | 2 of 3 (67%) | 1 of 3 (33%) |",
    "- Rules + model: case-001 (some_fault) was called test_bug by llm",
    "| Correct | 2 of 4 (50%) | 2 of 4 (50%) |",
    "| Unsure | 2 of 4 (50%) | 1 of 4 (25%) |",
    "| Wrong | 0 of 4 (0%) | 1 of 4 (25%) |",
    "| Correct when it gave an answer | 2 of 2 (100%) | 2 of 3 (67%) |",
    "| Failures sent to the model | 0 | 2 |",
    "| Average time per failure | 2.00 ms | 1.5 s |",
    "| Average time when the model was asked | none | 3.0 s |",
    "| product_bug | 1 of 3 (33%) | 1 of 3 (33%) |",
    "| test_bug | none | none |",
    "| **product_bug** | 1 | 1 | 0 | 1 |",
])
def test_compares_both_systems(line):
    assert line in score_report("Test", {"Rules only": RULES, "Rules + model": MODEL}).splitlines()


def test_says_when_labels_are_not_reviewed():
    unreviewed = {"Rules only": [prediction("test_bug", "unsure", reviewed=False)]}
    assert "1 of 1 labels are proposed" in score_report("Test", unreviewed)
    assert "not yet reviewed" not in score_report("Test", {"Rules only": RULES})


def test_stability_counts_model_answers_only():
    other = [*MODEL[:1], prediction("product_bug", "product_bug", "llm"), *MODEL[2:]]
    assert stability([MODEL, other]) == "1 of 2 (50%)"


def test_answers_can_be_saved():
    rows = json.loads(answers_json({"Rules only": RULES, "Rules + model": MODEL}))
    assert len(rows) == 8
    assert (rows[5]["approach"], rows[5]["outcome"]) == ("Rules + model", "wrong")


def test_round_one_method_does_not_see_the_added_evidence():
    api = "GET /a returned 401: {}\n  (no sign-in header was sent)\nGET /b returned 200: (fine)"
    failure = Failure("t", "a.ts", 1, "", ["failed"], {"error": "broke", "api": api, "run": "1 of 2 passed"})
    assert without_added_evidence(failure).logs == {
        "error": "broke",
        "api": "GET /a returned 401: {}\nGET /b returned 200: (fine)",
    }


def test_each_approach_asks_the_model_in_its_own_way():
    failure = Failure("t", "a.ts", 1, "", ["failed"], {"error": "broke", "run": "1 of 2 tests passed"})
    case = Case("case-001", "development", "some_fault", "test_bug", True, failure)
    asked = []
    for method, added_evidence in APPROACHES.values():
        predict([case], lambda instructions, data, schema: asked.append((data, schema)) or "{}", method, added_evidence)
    assert ["1 of 2 tests passed" in data for data, _ in asked] == [False, True, True]
    assert ["category" in schema["properties"] for _, schema in asked] == [True, True, False]


def test_final_set_waits_for_reviewed_labels(monkeypatch, tmp_path):
    unreviewed = prediction("test_bug", "unsure", reviewed=False).case
    monkeypatch.setattr(score, "load_cases", lambda which_set: [unreviewed])
    monkeypatch.setattr(score, "RESULTS_FOLDER", tmp_path)
    monkeypatch.setattr(sys, "argv", ["score.py", "--final"])
    with pytest.raises(SystemExit, match="Review the labels"):
        score.main()
    assert list(tmp_path.iterdir()) == []
