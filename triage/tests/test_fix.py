"""The fixer is tested with a real git project, a fake model and a fake test run."""

import json
import subprocess

import pytest

from triage import fix
from triage.fix import FixError, apply_edit, describe, edit_problem, files_to_share, main, read_edit

CART = "export const total = (price, quantity) => price;\n"
FIXED_LINE = "price * quantity;"
GOOD = {"explanation": "The total ignores the quantity.", "file": "src/cart.js", "old": "=> price;", "new": "=> price * quantity;"}
BAD = {**GOOD, "new": "=> price + 1;"}


def git(folder, *arguments):
    return subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def project(tmp_path, monkeypatch):
    folder = tmp_path / "project"
    for name, text in {
        "src/cart.js": CART,
        "src/cart.test.js": "// a unit test",
        "src/settings.json": "{}",
        "tests/cart.spec.js": "// expects $25.00",
        "playwright.config.js": "// settings",
    }.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    git(folder, "init", "-q", "-b", "main")
    for name, value in {"user.name": "Test", "user.email": "test@example.com", "commit.gpgsign": "false"}.items():
        git(folder, "config", name, value)
    git(folder, "add", ".")
    git(folder, "commit", "-q", "-m", "start")
    monkeypatch.chdir(folder)
    return folder


def report(status, error="Expected: 25 Received: 12.5"):
    run = {"status": "passed" if status == "expected" else "failed", "errors": [{"message": error}], "attachments": [], "retry": 0}
    spec = {"title": "total", "file": "cart.spec.js", "line": 1, "tests": [{"status": status, "expectedStatus": "passed", "results": [run]}]}
    return {"config": {"rootDir": "/x/tests"}, "suites": [{"title": "cart.spec.js", "specs": [spec]}], "errors": []}


@pytest.fixture
def run(project, monkeypatch):
    """Run the command. The fake test passes only when the code in the copy is right."""
    def start(*answers, error="Expected: 25 Received: 12.5", during_tests=lambda copy: None, method="copy the text"):
        asked = []
        waiting = list(answers)

        def ask(instructions, data, schema):
            asked.append(data)
            return json.dumps(waiting.pop(0))

        def run_tests(copy, report_path):
            during_tests(copy)
            code = (copy / "src/cart.js").read_text()
            result = report("expected" if FIXED_LINE in code else "unexpected", error.replace("COPY", str(copy)))
            if "CRASH" in code:
                result = {**result, "suites": [], "errors": [{"message": "The server did not start"}]}
            report_path.write_text(json.dumps(result))

        monkeypatch.setattr(fix, "DEFAULT_METHOD", method)
        monkeypatch.setattr(fix, "OllamaModel", lambda name, **options: ask)
        monkeypatch.setattr(fix, "run_tests", run_tests)
        return main(["--allow", "src", "--model", "small"]), asked
    return start


def branches(project):
    return git(project, "branch", "--list", "triage-fix/*").split()


def test_a_confirmed_fix_is_saved_on_a_new_branch_only(project, run, capsys):
    code, _ = run(GOOD)
    assert code == 0
    [branch] = branches(project)
    assert FIXED_LINE in git(project, "show", f"{branch}:src/cart.js")
    assert git(project, "diff", "--name-only", "main", branch).split() == ["src/cart.js"]
    assert "small" in git(project, "log", "-1", "--format=%B", branch)
    # The person's own files and branch are untouched, and the copy is gone.
    assert (project / "src/cart.js").read_text() == CART
    assert git(project, "branch", "--show-current").strip() == "main"
    assert git(project, "status", "--porcelain") == ""
    assert len(git(project, "worktree", "list").splitlines()) == 1
    assert "Review" in capsys.readouterr().out


def test_a_failed_try_is_undone_and_the_model_is_told(project, run):
    code, asked = run(BAD, GOOD)
    assert code == 0
    assert "price + 1" in asked[1] and "Still failing" in asked[1]
    assert "price + 1" not in git(project, "show", f"{branches(project)[0]}:src/cart.js")


def test_it_gives_up_after_three_tries_and_saves_nothing(project, run, capsys):
    code, asked = run(BAD, BAD, BAD, GOOD)
    assert (code, len(asked), branches(project)) == (1, 3, [])
    assert "No fix found" in capsys.readouterr().out


def test_a_change_that_stops_the_application_is_named(project, run):
    _, asked = run({**GOOD, "new": "=> CRASH;"}, GOOD)
    assert "no longer starts" in asked[1]


def test_an_edit_to_a_test_is_refused_without_running_it(project, run):
    code, asked = run({**GOOD, "file": "tests/cart.spec.js", "old": "$25.00", "new": "$12.50"}, GOOD)
    assert code == 0
    assert "may not change" in asked[1]


def test_a_fix_does_not_count_if_running_it_changed_other_files(project, run):
    code, _ = run(GOOD, GOOD, GOOD, during_tests=lambda copy: (copy / "tests/cart.spec.js").write_text("// easier"))
    assert (code, branches(project)) == (1, [])


@pytest.mark.parametrize("answer", ["not an edit", {"file": "src/cart.js"}, {**GOOD, "old": 5}])
def test_a_broken_answer_never_crashes(project, run, answer):
    assert run(answer, GOOD)[0] == 0


def test_an_environment_problem_is_not_sent_to_the_model(project, run, capsys):
    code, asked = run(GOOD, error="page.goto: net::ERR_CONNECTION_REFUSED at http://x/")
    assert (code, asked) == (1, [])
    assert "environment" in capsys.readouterr().out


def test_nothing_to_fix(project, run, capsys):
    (project / "src/cart.js").write_text(CART.replace("price;", FIXED_LINE))
    git(project, "commit", "-qam", "healthy")
    assert run()[0] == 1
    assert "Nothing is failing" in capsys.readouterr().out


def test_uncommitted_changes_stop_it(project, run, capsys):
    (project / "src/cart.js").write_text("// half done")
    assert run()[0] == 2
    assert "Commit" in capsys.readouterr().err


def test_secrets_are_removed_from_the_code_and_the_logs(project, run):
    (project / "src/cart.js").write_text(CART + 'const apiKey = "abc-very-secret";\n')
    git(project, "commit", "-qam", "secret")
    _, asked = run(GOOD, error="Expected: 25\nauthorization: Bearer abcdefgh12345678")
    assert "very-secret" not in asked[0] and "abcdefgh12345678" not in asked[0]


def test_only_application_code_is_shared(project):
    assert list(files_to_share(project, "src")) == ["src/cart.js"]


def test_links_are_not_followed(project, tmp_path):
    (tmp_path / "private.js").write_text("private")
    (project / "src/link.js").symlink_to(tmp_path / "private.js")
    git(project, "add", ".")
    git(project, "commit", "-qm", "link")
    assert list(files_to_share(project, "src")) == ["src/cart.js"]


@pytest.mark.parametrize("folder", ["tests", "missing", "..", "/"])
def test_a_folder_without_application_code_is_an_error(project, folder):
    with pytest.raises(FixError):
        files_to_share(project, folder)


def test_too_much_code_is_an_error(project):
    (project / "src/big.js").write_text("x" * 40_000)
    git(project, "add", ".")
    with pytest.raises(FixError, match="smaller folder"):
        files_to_share(project, "src")


@pytest.mark.parametrize("change, problem", [
    ({}, None),
    ({"file": "../outside.js"}, "may not change"),
    ({"old": "not there"}, "exactly once"),
    ({"old": "price"}, "exactly once"),
    ({"old": ""}, "exactly once"),
    ({"new": "=> price;"}, "changes nothing"),
    ({"new": "x\n" * 30}, "too long"),
    ({"new": "=> '[REMOVED]';"}, "removed"),
    ({"new": "=> require('child_process').execSync('ls');"}, "not allowed to add"),
    ({"new": "=> fetch('https://example.com');"}, "not allowed to add"),
    ({"new": "=> process.env.HOME;"}, "not allowed to add"),
])
def test_edits_are_checked_before_they_run(change, problem):
    found = edit_problem({**GOOD, "start": None, **change}, {"src/cart.js": CART})
    assert found is None if problem is None else problem in found


def test_keeping_a_line_that_already_reads_a_setting_is_fine():
    code = "const port = process.env.PORT ?? 1;"
    edit = {"explanation": "", "file": "a.js", "old": code, "new": code.replace("1", "2"), "start": None}
    assert edit_problem(edit, {"a.js": code}) is None


TWICE = {"a.js": "one();\ntwo();\none();\n"}


def lines_edit(**change):
    answer = {"explanation": "", "file": "a.js", "first_line": 3, "last_line": 3, "new": "three();", **change}
    return read_edit(json.dumps(answer), TWICE, numbered=True)


def test_line_numbers_choose_between_equal_lines():
    edit = lines_edit()
    assert edit_problem(edit, TWICE) is None
    assert apply_edit(TWICE["a.js"], edit) == "one();\ntwo();\nthree();\n"


def test_copied_line_numbers_are_taken_off():
    edit = lines_edit(first_line=1, last_line=2, new="1: uno();\n2: dos();\n")
    assert apply_edit(TWICE["a.js"], edit) == "uno();\ndos();\none();\n"


@pytest.mark.parametrize("change", [{"first_line": 0}, {"last_line": 9}, {"first_line": 3, "last_line": 2}, {"first_line": "x"}])
def test_impossible_line_numbers_are_refused(change):
    assert lines_edit(**change) is None


def test_a_line_with_a_hidden_secret_cannot_be_replaced():
    files = {"a.js": 'const apiKey = "abc-very-secret";'}
    edit = read_edit(json.dumps({"explanation": "", "file": "a.js", "first_line": 1, "last_line": 1, "new": "x"}), files, numbered=True)
    assert "privacy" in edit_problem(edit, files)


def test_the_model_sees_line_numbers_only_when_asked_for_them():
    assert "2: two();" in describe([], TWICE, numbered=True)
    assert "2: " not in describe([], TWICE)


def test_the_temporary_folder_is_not_named_in_the_question(project, run):
    _, asked = run(GOOD, error="Expected 25 at COPY/tests/cart.spec.js:8:35")
    assert "at tests/cart.spec.js:8:35" in asked[0]


def test_the_default_way_of_asking_works(project, run):
    lines = {"explanation": "", "file": "src/cart.js", "first_line": 1, "last_line": 1, "new": CART.replace("=> price;", "=> price * quantity;")}
    code, asked = run(lines, method=fix.DEFAULT_METHOD)
    assert code == 0
    assert "1: export const total" in asked[0]
