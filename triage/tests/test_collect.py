import pytest
from helpers import attachment, attempt, write_report

from triage.collect import ReportError, read_report


def test_reads_the_failure_and_its_attachments(tmp_path):
    report = write_report(tmp_path, [
        attempt(attachments=[
            attachment("console-errors", "Uncaught TypeError: x"),
            attachment("network-errors", "GET /api returned 500"),
            attachment("trace", "never read this"),
        ]),
    ])
    [failure] = read_report(report)
    assert failure.test == "ui/cart.spec.ts > Cart > adds an item"
    assert (failure.file, failure.line, failure.failed_at) == ("ui/cart.spec.ts", 10, "ui/cart.spec.ts:12")
    assert failure.logs == {
        "error": "Error: it broke",
        "console": "Uncaught TypeError: x",
        "network": "GET /api returned 500",
        "run": "0 of 1 tests passed in this run.",
    }


@pytest.mark.parametrize(("statuses", "flaky", "retries"), [
    (["failed", "passed"], True, 1),
    (["failed", "failed"], False, 1),
    (["timedOut", "failed", "passed"], True, 2),
    (["failed"], False, 0),
])
def test_flaky_comes_from_the_retry_results(tmp_path, statuses, flaky, retries):
    [failure] = read_report(write_report(tmp_path, [attempt(status) for status in statuses]))
    assert (failure.flaky, failure.retries_run) == (flaky, retries)


def test_passing_tests_are_ignored(tmp_path):
    assert read_report(write_report(tmp_path, [attempt("passed")], status="expected")) == []


def test_keeps_only_the_page_content_from_error_context(tmp_path):
    text = "# Instructions\n- Explain why\n\n```yaml\n- heading \"Cart\"\n```\n\n# Test source\ncode"
    [failure] = read_report(write_report(tmp_path, [attempt(attachments=[attachment("error-context", text)])]))
    assert failure.logs["page"] == '- heading "Cart"'


def test_reads_attachment_files_next_to_the_report_but_nowhere_else(tmp_path):
    folder = tmp_path / "results"
    folder.mkdir()
    (folder / "inside.txt").write_text("inside")
    (tmp_path / "outside.txt").write_text("outside")
    files = [
        {"name": "console-errors", "contentType": "text/plain", "path": str(folder / "inside.txt")},
        {"name": "network-errors", "contentType": "text/plain", "path": str(folder / ".." / "outside.txt")},
    ]
    [failure] = read_report(write_report(folder, [attempt(attachments=files)]))
    assert failure.logs["console"] == "inside"
    assert "network" not in failure.logs
    assert failure.missing == ["network"]


def test_errors_outside_any_test_are_reported(tmp_path):
    report = write_report(tmp_path, [attempt("passed")], status="expected", errors=[{"message": "Config is broken"}])
    [failure] = read_report(report)
    assert (failure.test, failure.logs["error"]) == ("Whole test run", "Config is broken")


@pytest.mark.parametrize("content", ["", "not json", "[]", "{}", '{"config": {"rootDir": "/"}, "suites": [1]}'])
def test_bad_reports_give_a_clear_error(tmp_path, content):
    path = tmp_path / "results.json"
    path.write_text(content)
    with pytest.raises(ReportError, match="Could not read"):
        read_report(path)
