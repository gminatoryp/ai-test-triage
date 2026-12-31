"""Create the dataset from real test runs. Takes a few minutes.

    python evals/capture.py             # refuses to overwrite an existing dataset
    python evals/capture.py --replace   # starts again and loses reviewed labels

It writes the cases, the proposed labels, evals/fault-check.md and evals/review.md.
"""

import argparse
import json
import random
import shutil
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path

from dataset import CASES, LABELS, write_labels
from faults import FAULTS
from review import write_review_sheet
from run_fault import RESULTS, failed_tests, run, run_many
from split import SPLIT_FILE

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

    found = [(name, clean(failure)) for name in FAULTS for failure in pick(read_report(RESULTS / f"{name}.json"))]
    random.Random(SEED).shuffle(found)  # so a case number says nothing about its fault

    development = json.loads(SPLIT_FILE.read_text())["development"]
    shutil.rmtree(CASES, ignore_errors=True)
    CASES.mkdir()
    labels = []
    for number, (name, failure) in enumerate(found, start=1):
        case_id = f"case-{number:03}"
        (CASES / f"{case_id}.json").write_text(json.dumps(asdict(failure), indent=2, ensure_ascii=False) + "\n")
        labels.append({
            "case": case_id,
            "set": "development" if name in development else "final",
            "fault": name,
            "proposed_label": FAULTS[name].cause,
        })
    write_labels(labels)
    (FOLDER / "fault-check.md").write_text(fault_check(reports))
    write_review_sheet()
    print(f"Saved {len(found)} cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create the dataset from real test runs")
    parser.add_argument("--replace", action="store_true", help="overwrite the dataset and its reviewed labels")
    if LABELS.exists() and not parser.parse_args().replace:
        raise SystemExit("evals/labels.csv already exists. Use --replace to start again and lose reviewed labels.")
    capture()
