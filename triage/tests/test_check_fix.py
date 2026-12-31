import json

import pytest

from triage.check_fix import FIXED, NEWLY_BROKEN, NOT_RUN, STILL_FAILING, UNPROVEN, compare, main


def groups(before, after):
    return {name: tests for name, tests in compare(before, after).items() if tests}


@pytest.mark.parametrize("before, after, expected", [
    (["failed"], ["passed"], FIXED),
    (["failed"], ["failed"], STILL_FAILING),
    (["failed"], ["flaky"], STILL_FAILING),
    (["failed"], ["passed", "failed"], STILL_FAILING),
    (["passed"], ["failed"], NEWLY_BROKEN),
    ([], ["failed"], NEWLY_BROKEN),
    (["failed"], ["skipped"], NOT_RUN),
    (["failed"], [], NOT_RUN),
    (["passed"], [], NOT_RUN),
    (["flaky"], ["passed"], UNPROVEN),
    (["failed", "passed"], ["passed"], UNPROVEN),
    (["flaky"], ["passed"] * 10, FIXED),
])
def test_each_change_goes_in_the_right_group(before, after, expected):
    assert groups({"t": before}, {"t": after}) == {expected: ["t"]}


@pytest.mark.parametrize("before, after", [(["passed"], ["passed"]), (["skipped"], ["skipped"]), ([], ["passed"])])
def test_tests_that_were_never_broken_are_left_out(before, after):
    assert groups({"t": before}, {"t": after}) == {}


def report(folder, name, tests, errors=()):
    """tests: {title: (status, expectedStatus)}"""
    specs = [
        {"title": title, "tests": [{"status": status, "expectedStatus": expected, "projectName": ""}]}
        for title, (status, expected) in tests.items()
    ]
    path = folder / name
    path.write_text(json.dumps({"suites": [{"title": "a.spec.ts", "specs": specs}], "errors": list(errors)}))
    return str(path)


BROKEN = {"pays": ("unexpected", "passed"), "browses": ("expected", "passed")}
HEALTHY = {"pays": ("expected", "passed"), "browses": ("expected", "passed")}


def check(tmp_path, after, errors=()):
    return main([report(tmp_path, "before.json", BROKEN), report(tmp_path, "after.json", after, errors)])


def test_a_real_fix_is_confirmed(tmp_path, capsys):
    assert check(tmp_path, HEALTHY) == 0
    assert "FIX CONFIRMED" in capsys.readouterr().out


@pytest.mark.parametrize("after", [
    BROKEN,
    {"browses": ("expected", "passed")},  # the failing test was deleted
    {**HEALTHY, "pays": ("skipped", "skipped")},
    {**HEALTHY, "pays": ("expected", "failed")},  # marked with test.fail()
    {"pays": ("expected", "passed")},  # only the failed test was rerun
    {**HEALTHY, "browses": ("unexpected", "passed")},  # the fix broke something else
])
def test_anything_less_is_not_confirmed(tmp_path, capsys, after):
    assert check(tmp_path, after) == 1
    assert "FIX NOT CONFIRMED" in capsys.readouterr().out


def test_an_error_outside_the_tests_is_not_a_fix(tmp_path):
    assert check(tmp_path, HEALTHY, errors=[{"message": "server did not start"}]) == 1


def test_an_unreadable_report_gives_a_message(tmp_path, capsys):
    assert main([str(tmp_path / "a.json"), str(tmp_path / "b.json")]) == 2
    assert "Could not read" in capsys.readouterr().err
