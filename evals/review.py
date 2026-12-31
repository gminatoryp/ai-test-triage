"""Help a person review the labels.

    python evals/review.py             # writes evals/review.md: the labels that still need review, or all of them
    python evals/review.py --approve   # records every unreviewed label as approved

To disagree with a label, first put the right one in the reviewed_label column of evals/labels.csv.
"""

import argparse
from pathlib import Path

from dataset import load_cases, read_labels, write_labels
from faults import FAULTS

from triage.models import Failure

INTRO = """# Label review

For each fault, check two things:

1. Is the proposed label the true cause, knowing what was broken?
2. Does each failure look like a result of that fault, and not of something else?

The logs alone may not prove the cause. That is fine: the label records the truth, not what is easy to guess.
"""


def write_review_sheet() -> None:
    cases = sorted(load_cases("development") + load_cases("final"), key=lambda case: case.id)
    waiting = {case.fault for case in cases if not case.reviewed}
    faults = {name: fault for name, fault in FAULTS.items() if name in waiting} or FAULTS
    lines = [INTRO]
    for number, (name, fault) in enumerate(faults.items(), start=1):
        lines += [f"## {number}. {name}: `{fault.cause}`", "", f"What was broken: {fault.description}.", ""]
        lines += ["| Case | Test | Attempts | What the failure shows |", "|---|---|---|---|"]
        for case in cases:
            if case.fault == name:
                shown = "<br>".join(f"`{line}`" for line in key_lines(case.failure))
                attempts = ", then ".join(case.failure.attempts)
                lines.append(f"| {case.id} | {case.failure.test} | {attempts} | {shown} |")
        lines.append("")
    Path(__file__).with_name("review.md").write_text("\n".join(lines))


def key_lines(failure: Failure) -> list[str]:
    """Pick the few lines a reviewer needs from the error, plus the first request or script error."""
    error = [line.strip() for line in failure.logs.get("error", "").splitlines() if line.strip()]
    useful = ("Expected", "Received", "- ", "+ ", "Error: ")
    details = [line for line in error[1:] if line.startswith(useful)]
    other = failure.logs.get("network", "").splitlines()[:1] or failure.logs.get("console", "").splitlines()[:1]
    calls = [line for line in failure.logs.get("api", "").splitlines() if not line.startswith(" ")][-1:]
    return [line[:140].replace("`", "'").replace("|", "/") for line in error[:1] + details[:6] + other + calls]


def approve() -> None:
    rows = read_labels()
    waiting = [row for row in rows if not row["reviewed_label"]]
    for row in waiting:
        row["reviewed_label"] = row["proposed_label"]
    write_labels(rows)
    print(f"Approved {len(waiting)} labels. {len(rows) - len(waiting)} were already reviewed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Help a person review the labels")
    parser.add_argument("--approve", action="store_true", help="record every unreviewed label as approved")
    if parser.parse_args().approve:
        approve()
    else:
        write_review_sheet()
