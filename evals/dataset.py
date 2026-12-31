"""Reads the saved cases and their labels.

evals/cases/case-001.json   the cleaned evidence, exactly as the triage tool sees it
evals/labels.csv            the answers, kept apart so they cannot leak into a case
"""

import csv
import json
from dataclasses import dataclass
from pathlib import Path

from triage.models import Failure

CASES = Path(__file__).with_name("cases")
SPLIT_FILE = Path(__file__).with_name("split.json")
LABELS = Path(__file__).with_name("labels.csv")
LABEL_FIELDS = ["case", "set", "fault", "proposed_label", "reviewed_label", "note"]


@dataclass
class Case:
    id: str
    set: str  # "development" or "final"
    fault: str
    label: str  # the reviewed label, or the proposed one until it is reviewed
    reviewed: bool
    failure: Failure


def read_labels() -> list[dict[str, str]]:
    with LABELS.open(newline="") as file:
        return list(csv.DictReader(file))


def write_labels(rows: list[dict[str, str]]) -> None:
    with LABELS.open("w", newline="") as file:
        writer = csv.DictWriter(file, LABEL_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_cases(which_set: str) -> list[Case]:
    return [
        Case(
            id=row["case"],
            set=row["set"],
            fault=row["fault"],
            label=row["reviewed_label"] or row["proposed_label"],
            reviewed=bool(row["reviewed_label"]),
            failure=Failure(**json.loads((CASES / f"{row['case']}.json").read_text())),
        )
        for row in read_labels()
        if row["set"] == which_set
    ]
