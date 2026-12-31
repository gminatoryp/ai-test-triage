"""Score the triage tool against the labels.

    python evals/score.py           # development cases
    python evals/score.py --final   # final test set: only once rules and prompt are finished
"""

import argparse
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from dataset import Case, load_cases

from triage.models import CATEGORIES, PRODUCT_BUG, UNSURE
from triage.rules import apply_rules

CAUSES = [category for category in CATEGORIES if category != UNSURE]
RESULTS_FOLDER = Path(__file__).with_name("results")


@dataclass
class Prediction:
    case: Case
    category: str
    decided_by: str
    seconds: float
    cost_usd: float = 0.0


def predict_with_rules(cases: list[Case]) -> list[Prediction]:
    predictions = []
    for case in cases:
        started = time.perf_counter()
        result = apply_rules(case.failure)
        predictions.append(Prediction(case, result.category, result.decided_by, time.perf_counter() - started))
    return predictions


def share(part: int, whole: int) -> str:
    return f"{part} of {whole} ({part / whole:.0%})" if whole else "none"


def score_report(title: str, predictions: list[Prediction]) -> str:
    total = len(predictions)
    matrix = Counter((p.case.label, p.category) for p in predictions)
    correct = sum(matrix[cause, cause] for cause in CAUSES)
    unsure = sum(matrix[cause, UNSURE] for cause in CAUSES)
    unreviewed = sum(not p.case.reviewed for p in predictions)

    product_bugs = [p for p in predictions if p.case.label == PRODUCT_BUG]
    mislabeled = [p for p in product_bugs if p.category not in (PRODUCT_BUG, UNSURE)]
    undecided = [p for p in product_bugs if p.category == UNSURE]

    lines = [f"# {title}", ""]
    if unreviewed:
        lines += [f"**{unreviewed} of {total} labels are proposed and not yet reviewed.**", ""]
    lines += [
        "## Product bugs given another label",
        "",
        "This is the most costly mistake, because a real bug could ship.",
        "",
        f"- Called a test bug or environment problem: **{share(len(mislabeled), len(product_bugs))}**",
        f"- Left as unsure: {share(len(undecided), len(product_bugs))}",
        *[f"- {p.case.id} ({p.case.fault}) was called {p.category} by {p.decided_by}" for p in mislabeled],
        "",
        "## Overall",
        "",
        "| Measure | Result |",
        "|---|---|",
        f"| Correct | {share(correct, total)} |",
        f"| Unsure | {share(unsure, total)} |",
        f"| Wrong | {share(total - correct - unsure, total)} |",
        f"| Correct when it gave an answer | {share(correct, total - unsure)} |",
        f"| Average time per failure | {sum(p.seconds for p in predictions) / total * 1000:.2f} ms |",
        f"| Average cost per failure | ${sum(p.cost_usd for p in predictions) / total:.4f} |",
        "",
        "## Correct answers per category",
        "",
        "| True cause | Correct |",
        "|---|---|",
        *[f"| {cause} | {share(matrix[cause, cause], sum(matrix[cause, c] for c in CATEGORIES))} |" for cause in CAUSES],
        "",
        "## Confusion matrix",
        "",
        "Rows are the true cause. Columns are the tool's answer.",
        "",
        "| | " + " | ".join(CATEGORIES) + " |",
        "|---|" + "---|" * len(CATEGORIES),
        *[f"| **{cause}** | " + " | ".join(str(matrix[cause, c]) for c in CATEGORIES) + " |" for cause in CAUSES],
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score the triage tool against the labels")
    parser.add_argument("--final", action="store_true", help="score the final test set")
    which_set = "final" if parser.parse_args().final else "development"
    report = score_report(f"Rules only, {which_set} set", predict_with_rules(load_cases(which_set)))
    RESULTS_FOLDER.mkdir(exist_ok=True)
    (RESULTS_FOLDER / f"rules-{which_set}.md").write_text(report)
    print(report)
