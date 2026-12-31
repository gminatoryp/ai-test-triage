import json

import pytest

from triage.classify import classify
from triage.models import Failure
from triage.questions import QUESTIONS, decide


def answers(*yes):
    return {name: name in yes for name in QUESTIONS}


@pytest.mark.parametrize("yes, category", [
    (["setup_failed"], "environment"),
    (["test_did_not_wait"], "test_bug"),
    (["test_did_not_wait", "test_sent_something_wrong"], "test_bug"),
    (["app_broke_its_own_rules"], "product_bug"),
    (["app_broke_its_own_rules", "test_did_not_wait"], "unsure"),
    ([], "unsure"),
])
def test_plain_code_chooses_the_category(yes, category):
    assert decide(answers(*yes)) == category


def ask(answer):
    failure = Failure("t", "a.ts", 1, "", ["failed"], {"error": "the button did nothing"})
    full = {"evidence": ["the button did nothing"], "reason": "why", "next_step": "look", **answer}
    return classify(failure, lambda *_: json.dumps(full), "questions")


def test_answers_become_a_result():
    assert ask(answers("app_broke_its_own_rules")).category == "product_bug"


@pytest.mark.parametrize("answer", [{**answers(), "setup_failed": "yes"}, {**answers(), "category": "product_bug"}, {}])
def test_badly_formed_answers_are_unsure(answer):
    assert ask(answer).decided_by == "fallback:invalid_answer"
