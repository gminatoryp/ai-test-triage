"""Phase 2 check: run the rules on 20 real failures from the development faults.

    python evals/run_fault.py --check-all   # makes the reports this reads
    python evals/check_rules.py             # writes evals/phase2-check.md

This only shows that the pipeline works. The scored baseline comes in phase 3.
"""

import json
from pathlib import Path

from faults import FAULTS
from run_fault import RESULTS
from split import SPLIT_FILE

from triage.collect import read_report
from triage.redact import clean
from triage.rules import apply_rules

SAMPLE_SIZE = 20


def development_sample() -> list[tuple[str, object]]:
    """Take the first failure of every development fault, then the second, until there are 20."""
    names = json.loads(SPLIT_FILE.read_text())["development"]
    failures = {name: read_report(RESULTS / f"{name}.json") for name in names}
    longest = max(len(found) for found in failures.values())
    ordered = [(name, failures[name][i]) for i in range(longest) for name in names if i < len(failures[name])]
    return ordered[:SAMPLE_SIZE]


if __name__ == "__main__":
    lines = [
        "# Phase 2 check: rules on 20 real failures",
        "",
        "Written by `python evals/check_rules.py`. Development faults only. The true causes are proposed, not yet reviewed.",
        "",
        "| Fault | Test | True cause | Rules say | Decided by |",
        "|---|---|---|---|---|",
    ]
    outcomes = {"right": 0, "unsure": 0, "wrong": 0}
    for name, raw_failure in development_sample():
        failure = clean(raw_failure)
        result, cause = apply_rules(failure), FAULTS[name].cause
        outcomes["unsure" if result.category == "unsure" else "right" if result.category == cause else "wrong"] += 1
        lines.append(f"| {name} | {failure.test} | {cause} | {result.category} | {result.decided_by} |")
    lines += ["", ", ".join(f"{count} {outcome}" for outcome, count in outcomes.items())]
    Path(__file__).with_name("phase2-check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
