import json
import re

from dataset import CASES, load_cases, read_labels
from faults import FAULTS
from split import SPLIT_FILE

from triage.classify import build_data
from triage.models import CATEGORIES

CASE_TEXT = {path.stem: path.read_text() for path in CASES.glob("*.json")}


def test_every_case_has_one_label():
    ids = [row["case"] for row in read_labels()]
    assert len(ids) == len(set(ids))
    assert set(ids) == set(CASE_TEXT)
    assert 60 <= len(ids) <= 100


def test_labels_match_the_fault_catalog_and_the_locked_split():
    split = json.loads(SPLIT_FILE.read_text())
    for row in read_labels():
        assert row["fault"] in split[row["set"]]
        assert row["proposed_label"] == FAULTS[row["fault"]].cause
        assert row["reviewed_label"] in ["", *CATEGORIES[:3]]


def test_every_fault_has_a_case():
    assert {row["fault"] for row in read_labels()} == set(FAULTS)


def test_no_case_gives_away_its_answer():
    answers = [*FAULTS, *CATEGORIES[:3], "STORE_FAULTS"]
    leaks = [(case, answer) for case, text in CASE_TEXT.items() for answer in answers if answer in text]
    assert leaks == []


def test_no_case_contains_a_secret():
    pattern = r"[0-9a-f]{32}|session=[\w-]{20}|@example\.com|Bearer (?!\[REMOVED\]|\$\{)\S+"
    assert [case for case, text in CASE_TEXT.items() if re.search(pattern, text)] == []


def test_cases_load():
    assert all(case.failure.logs["error"] for case in load_cases("development"))


def test_no_prompt_gives_away_its_answer():
    """Checks the exact text the model receives, for both sets."""
    for case in load_cases("development") + load_cases("final"):
        data = build_data(case.failure)
        assert [answer for answer in [*FAULTS, *CATEGORIES[:3], case.id] if answer in data] == []
