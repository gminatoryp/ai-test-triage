import re
from collections import Counter

import pytest
from bugs import BUGS, STORE, build_project
from faults import FAULTS

from triage.fix import describe, edit_problem, files_to_share


@pytest.fixture(scope="module")
def healthy(tmp_path_factory):
    folder = tmp_path_factory.mktemp("store")
    build_project(folder, None)
    return files_to_share(folder, STORE)


def test_the_model_never_sees_a_fault_name_or_a_switch(healthy):
    seen = describe([], healthy)
    assert not [name for name in FAULTS if name in seen]
    assert not re.search(r"isOn|\b[Ff]aults?\b|addRequests|counted", seen)


@pytest.mark.parametrize("bug", BUGS, ids=lambda bug: str(bug.number))
def test_each_bug_can_be_put_in_and_taken_out(healthy, bug):
    name = f"{STORE}/{bug.file}"
    assert healthy[name].count(bug.right) == 1
    broken = {name: healthy[name].replace(bug.right, bug.wrong)}
    assert edit_problem({"explanation": "", "file": name, "old": bug.wrong, "new": bug.right, "start": None}, broken) is None


def test_a_third_of_the_bugs_is_held_back():
    assert Counter(bug.final for bug in BUGS) == {False: 8, True: 4}
