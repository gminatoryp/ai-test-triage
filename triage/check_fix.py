"""The `triage-check` command: did a fix really work?

It compares the Playwright report from before the fix with one from after it. No model is
used. A test that disappears, is skipped or is marked "expected to fail" does not count as fixed.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from .collect import ReportError, walk
from .redact import redact
from .report import one_line

FIXED = "Fixed"
STILL_FAILING = "Still failing"
NEWLY_BROKEN = "Newly broken"
NOT_RUN = "No longer checked (skipped, removed, renamed or expected to fail)"
UNPROVEN = "Passed, but was flaky before and needs more runs"

PASSES_TO_TRUST_FLAKY = 10  # a flaky test often passes once by luck

Statuses = dict[str, list[str]]  # test name -> one status for each time the test ran


def read_statuses(report_path: Path) -> Statuses:
    """Reduce every test to "passed", "failed", "flaky" or "skipped"."""
    names = {"expected": "passed", "unexpected": "failed", "flaky": "flaky", "skipped": "skipped"}
    statuses: Statuses = defaultdict(list)
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for suite in report["suites"]:
            for titles, _, test in walk(suite, []):
                status = names[test["status"]]
                if status == "passed" and test.get("expectedStatus", "passed") != "passed":
                    status = "skipped"  # test.fail() reports a failing test as fine
                project = test.get("projectName", "")
                statuses[" > ".join([project, *titles] if project else titles)].append(status)
        if report.get("errors"):
            statuses["Whole test run"].append("failed")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise ReportError(f"Could not read {report_path} as a Playwright JSON report ({type(error).__name__})") from error
    return dict(statuses)


def compare(before: Statuses, after: Statuses) -> dict[str, list[str]]:
    """Group the tests that matter. Tests that passed both times are left out."""
    groups: dict[str, list[str]] = {name: [] for name in (STILL_FAILING, NEWLY_BROKEN, NOT_RUN, UNPROVEN, FIXED)}
    for test in sorted(before | after):
        old, new = before.get(test, []), after.get(test, [])
        was_broken = "failed" in old or "flaky" in old
        if "failed" in new or "flaky" in new:
            groups[STILL_FAILING if was_broken else NEWLY_BROKEN].append(test)
        elif test == "Whole test run":
            groups[FIXED].append(test)  # this entry only exists when something went wrong
        elif "passed" not in new:
            if was_broken or "passed" in old:
                groups[NOT_RUN].append(test)
        elif was_broken:
            flaky_before = "flaky" in old or "passed" in old
            enough = new.count("passed") >= PASSES_TO_TRUST_FLAKY
            groups[UNPROVEN if flaky_before and not enough else FIXED].append(test)
    return groups


def is_proven(groups: dict[str, list[str]]) -> bool:
    return bool(groups[FIXED]) and not any(tests for name, tests in groups.items() if name != FIXED)


def summary(groups: dict[str, list[str]]) -> str:
    lines = []
    for name, tests in groups.items():
        if tests:
            lines += [f"{name}: {len(tests)}", *[f"  {one_line(redact(test))}" for test in tests], ""]
    if groups[NOT_RUN]:
        lines.append("Run the whole suite after a fix, not only the test that failed.")
    if groups[UNPROVEN]:
        lines.append(f"Repeat flaky tests: npx playwright test --repeat-each {PASSES_TO_TRUST_FLAKY} (not against a live site)")
    if is_proven(groups):
        lines += [
            "FIX CONFIRMED: every test that failed now passes, and nothing else broke.",
            "This cannot see whether a test was made easier to pass. Review any change to test files.",
        ]
    elif any(groups.values()):
        lines.append("FIX NOT CONFIRMED")
    else:
        lines.append("FIX NOT CONFIRMED: nothing was failing in the first report.")
    return "\n".join(lines)


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triage-check", description="Check whether a fix worked")
    parser.add_argument("before", type=Path, help="Playwright JSON report from before the fix")
    parser.add_argument("after", type=Path, help="Playwright JSON report of the whole suite after the fix")
    args = parser.parse_args(arguments)
    try:
        groups = compare(read_statuses(args.before), read_statuses(args.after))
    except ReportError as error:
        print(f"triage-check: {error}", file=sys.stderr)
        return 2
    print(summary(groups))
    return 0 if is_proven(groups) else 1


if __name__ == "__main__":
    raise SystemExit(main())
