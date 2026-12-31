import json

import pytest

from triage.classify import classify, without_run_evidence
from triage.models import Failure
from triage.questions import QUESTIONS

FAILURE = Failure("t", "a.ts", 1, "", ["failed"], {"error": "the button did nothing", "run": "1 of 2 tests passed"})
SHARED = {"evidence": ["the button did nothing"], "reason": "why", "next_step": "look"}


def model(category, *yes, asked=None):
    """A fake model that gives one answer when judging and another to the questions."""
    def answer(instructions, data, schema):
        if asked is not None:
            asked.append(data)
        if "category" in schema["properties"]:
            return json.dumps({**SHARED, "category": category})
        return json.dumps({**SHARED, **{name: name in yes for name in QUESTIONS}})
    return answer


@pytest.mark.parametrize(("first", "yes", "expected"), [
    ("product_bug", ["app_broke_its_own_rules"], "product_bug"),  # both agree
    ("product_bug", [], "product_bug"),  # no second opinion
    ("product_bug", ["test_did_not_wait"], "unsure"),  # they contradict
    ("unsure", ["test_did_not_wait"], "unsure"),  # the second opinion never decides alone
])
def test_second_opinion_can_only_add_doubt(first, yes, expected):
    assert classify(FAILURE, model(first, *yes)).category == expected


def test_disagreement_is_explained():
    result = classify(FAILURE, model("product_bug", "test_did_not_wait"))
    assert result.decided_by == "fallback:answers_disagree"
    assert "product_bug" in result.reason and "test_bug" in result.reason


def test_only_the_second_opinion_sees_the_run():
    asked = []
    classify(FAILURE, model("product_bug", asked=asked))
    assert ["1 of 2 tests passed" in data for data in asked] == [False, True]


def test_first_opinion_keeps_everything_else():
    api = "GET /a returned 401: {}\n  (no sign-in header was sent)\nGET /b returned 200: (fine)"
    logs = without_run_evidence(Failure("t", "a.ts", 1, "", ["failed"], {"api": api, "run": "x"})).logs
    assert logs == {"api": "GET /a returned 401: {}\nGET /b returned 200: (fine)"}
