"""Capture real failures for the dataset. Takes a few minutes.

    python evals/capture.py

It refreshes the logs of existing cases and adds cases for faults that have none. Labels
already in evals/labels.csv are never changed. It also writes evals/fault-check.md and
evals/review.md.
"""

import json
import random
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path

from dataset import CASES, LABELS, SPLIT_FILE, read_labels, write_labels
from faults import FAULTS
from review import write_review_sheet
from run_fault import RESULTS, failed_tests, run, run_many

from triage.collect import read_report
from triage.models import Failure
from triage.redact import clean

MAX_PER_FAULT = 4  # stops one fault from dominating the scores
SEED = 2026
FOLDER = Path(__file__).parent


def pick(failures: list[Failure]) -> list[Failure]:
    """Take up to four, moving between UI, API and accessibility tests for variety."""
    by_kind = defaultdict(list)
    for failure in failures:
        by_kind[failure.file.split("/")[0]].append(failure)
    picked = []
    while len(picked) < MAX_PER_FAULT and any(by_kind.values()):
        for group in by_kind.values():
            if group and len(picked) < MAX_PER_FAULT:
                picked.append(group.pop(0))
    return picked


def fault_check(reports: dict[str, dict]) -> str:
    lines = [
        "# Fault check",
        "",
        "Written by `python evals/capture.py`. Counts come from real runs.",
        "The healthy run had no failures. Capture stops if it has any.",
        "",
        "| Fault | True cause | Failed tests | Flaky tests |",
        "|---|---|---|---|",
    ]
    for name, report in reports.items():
        statuses = list(failed_tests(report).values())
        lines.append(f"| {name} | {FAULTS[name].cause} | {statuses.count('failed')} | {statuses.count('flaky')} |")
    return "\n".join(lines) + "\n"


def to_text(failure: Failure) -> str:
    return json.dumps(asdict(failure), indent=2, ensure_ascii=False) + "\n"


def capture() -> None:
    problems = failed_tests(run("none"))
    if problems:
        raise SystemExit("The healthy run must pass before capture. Failed: " + ", ".join(problems))

    reports = {}
    for name, report in run_many(list(FAULTS)):
        reports[name] = report
        print(f"{name}: {len(failed_tests(report))} failures", flush=True)
        if not failed_tests(report):
            raise SystemExit(f"{name} broke no tests")
    failures = {name: [clean(failure) for failure in read_report(RESULTS / f"{name}.json")] for name in FAULTS}

    CASES.mkdir(exist_ok=True)
    labels = read_labels() if LABELS.exists() else []
    kept = 0
    for row in labels:
        # The fault and the test stay the same, so the reviewed label still holds.
        path = CASES / f"{row['case']}.json"
        test = json.loads(path.read_text())["test"]
        same_test = next((failure for failure in failures[row["fault"]] if failure.test == test), None)
        if same_test:
            path.write_text(to_text(same_test))
        else:
            kept += 1  # a random fault broke other tests this time

    split = json.loads(SPLIT_FILE.read_text())
    captured = {row["fault"] for row in labels}
    found = [(name, failure) for name in FAULTS if name not in captured for failure in pick(failures[name])]
    random.Random(SEED).shuffle(found)  # so a case number says nothing about its fault
    for number, (name, failure) in enumerate(found, start=len(labels) + 1):
        case_id = f"case-{number:03}"
        (CASES / f"{case_id}.json").write_text(to_text(failure))
        labels.append({
            "case": case_id,
            "fault": name,
            "proposed_label": FAULTS[name].cause,
        })
    for row in labels:
        row["set"] = "development" if row["fault"] in split["development"] else "final"
    write_labels(labels)
    (FOLDER / "fault-check.md").write_text(fault_check(reports))
    write_review_sheet()
    print(f"Added {len(found)} cases. Kept the old logs of {kept} cases whose test did not fail this time.")


if __name__ == "__main__":
    capture()
