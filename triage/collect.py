"""Step 1: read a Playwright JSON report and gather the evidence for each failed test.

Only the fields named here are copied. Traces, videos and screenshots are never opened.
"""

import base64
import json
import re
from collections.abc import Iterator
from pathlib import Path

from .facts import TestRun, parse_requests, run_facts
from .models import Failure
from .redact import CONTROL_CHARACTERS

# Attachments we read, and the log each one becomes. The first three come from tests/support/fixtures.ts.
TEXT_ATTACHMENTS = {
    "console-errors": "console",
    "network-errors": "network",
    "api-calls": "api",
    "error-context": "page",
}
MAX_ATTACHMENT_BYTES = 200_000


class ReportError(Exception):
    """The report is missing or is not a Playwright JSON report."""


def read_report(report_path: Path, diff: str = "") -> list[Failure]:
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
        root = report["config"]["rootDir"]
        tests = [found for suite in report["suites"] for found in walk(suite, []) if found[2]["status"] != "skipped"]
        runs = [read_run(test, report_path) for _, _, test in tests]
        failures = []
        for (names, spec, test), this_run in zip(tests, runs):
            if test["status"] in ("unexpected", "flaky"):
                failure = build_failure(names, spec, test, root, report_path)
                failure.logs["run"] = run_facts(this_run, runs)
                failures.append(failure)
        # Errors outside any test, such as a broken config or a server that did not start.
        for error in report.get("errors", []):
            failures.append(Failure("Whole test run", "", 0, "", ["failed"], {"error": error.get("message", "")}))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise ReportError(f"Could not read {report_path} as a Playwright JSON report ({type(error).__name__})") from error

    if diff:
        for failure in failures:
            failure.logs["diff"] = diff
    return failures


def walk(suite: dict, names: list[str]) -> Iterator[tuple[list[str], dict, dict]]:
    """Yield (names, spec, test) for every test, however deeply its suites are nested."""
    names = [*names, suite["title"]]
    for spec in suite.get("specs", []):
        for test in spec["tests"]:
            yield [*names, spec["title"]], spec, test
    for child in suite.get("suites", []):
        yield from walk(child, names)


def build_failure(names: list[str], spec: dict, test: dict, root: str, report_path: Path) -> Failure:
    results = test["results"]
    # The first failure is the most useful one: a retry can fail for a different reason.
    first = next((result for result in results if result["status"] not in ("passed", "skipped")), results[0])

    logs = {"error": "\n\n".join(error.get("message", "") for error in first.get("errors", []))}
    missing = []
    for attachment in first.get("attachments", []):
        log_name = TEXT_ATTACHMENTS.get(attachment["name"])
        if log_name:
            text = attachment_text(attachment, report_path)
            if text is None:
                missing.append(log_name)
                continue
            logs[log_name] = page_snapshot(text) if log_name == "page" else text

    location = first.get("errorLocation")
    return Failure(
        test=" > ".join(names),
        file=spec["file"],
        line=spec["line"],
        failed_at=f"{location['file'].removeprefix(root).lstrip('/')}:{location['line']}" if location else "",
        attempts=[result["status"] for result in results],
        logs={name: text for name, text in logs.items() if text},
        missing=missing,
    )


def read_run(test: dict, report_path: Path) -> TestRun:
    """What this test requested, and the error from each attempt."""
    attachments = [a for result in test["results"] for a in result.get("attachments", []) if a["name"] == "requests"]
    messages = [result["errors"][0].get("message", "") for result in test["results"] if result.get("errors")]
    return TestRun(
        passed=test["status"] == "expected",
        requests=[request for a in attachments for request in parse_requests(attachment_text(a, report_path) or "")],
        errors=[CONTROL_CHARACTERS.sub("", message) for message in messages],  # removes color codes
    )


def attachment_text(attachment: dict, report_path: Path) -> str | None:
    """The attachment's text, or None if its file is gone or is somewhere we may not read."""
    if "body" in attachment:
        return base64.b64decode(attachment["body"])[:MAX_ATTACHMENT_BYTES].decode("utf-8", "replace")

    # A report is untrusted. Never let it point us at files outside this project or the report's folder.
    path = Path(attachment.get("path", "")).resolve()
    allowed = (Path.cwd().resolve(), report_path.resolve().parent)
    if not path.is_file() or not any(path.is_relative_to(folder) for folder in allowed):
        return None
    with path.open("rb") as file:
        return file.read(MAX_ATTACHMENT_BYTES).decode("utf-8", "replace")


def page_snapshot(error_context: str) -> str:
    """Keep the page content from Playwright's error-context file. The rest repeats the error."""
    match = re.search(r"```yaml\n(.*?)\n```", error_context, re.DOTALL)
    return match[1] if match else ""
