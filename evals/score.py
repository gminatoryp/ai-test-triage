"""Score the triage tool against the reviewed labels.

    python evals/score.py                                # rules only, development cases
    python evals/score.py --model gemma4:e2b             # also every way of asking the model
    python evals/score.py --model gemma4:e2b --runs 3    # also check that answers are stable
    python evals/score.py --model gemma4:e2b --final     # final test set, once, when all else is finished

The final set is refused until a person has reviewed its labels. Each run writes a report
(.md) and every answer (.json) to evals/results/.
"""

import argparse
import json
import re
import time
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path

from dataset import Case, load_cases

from triage.classify import AskModel
from triage.cli import triage
from triage.llm import OllamaModel
from triage.models import CATEGORIES, PRODUCT_BUG, UNSURE, Failure, Result

CAUSES = [category for category in CATEGORIES if category != UNSURE]
RESULTS_FOLDER = Path(__file__).with_name("results")

# Each way of asking the model: (method, whether it sees the evidence added in round 2)
APPROACHES = {
    "Round 1 method": ("judge", False),
    "Same prompt, more evidence": ("judge", True),
    "Small questions, more evidence": ("questions", True),
}


def without_added_evidence(failure: Failure) -> Failure:
    """What round 1 saw: no facts about the run, and no notes on what a request sent."""
    logs = {name: re.sub(r"\n  \(.*\)$", "", text, flags=re.MULTILINE) for name, text in failure.logs.items() if name != "run"}
    return replace(failure, logs=logs)


@dataclass
class Prediction:
    case: Case
    result: Result
    seconds: float

    @property
    def outcome(self) -> str:
        if self.result.category == UNSURE:
            return "unsure"
        return "correct" if self.result.category == self.case.label else "wrong"

    @property
    def asked_model(self) -> bool:
        return self.result.decided_by == "llm" or (
            self.result.decided_by.startswith("fallback:") and self.result.decided_by != "fallback:no_rule_matched"
        )


def predict(
    cases: list[Case], ask_model: AskModel | None = None, method: str = "judge", added_evidence: bool = True
) -> list[Prediction]:
    predictions = []
    for number, case in enumerate(cases, start=1):
        started = time.perf_counter()
        failure = case.failure if added_evidence else without_added_evidence(case.failure)
        result = triage(failure, ask_model, method)
        predictions.append(Prediction(case, result, time.perf_counter() - started))
        if ask_model:
            print(f"\r{number} of {len(cases)} cases", end="", flush=True)
    if ask_model:
        print()
    return predictions


# ---------- Report ----------


def share(part: int, whole: int) -> str:
    return f"{part} of {whole} ({part / whole:.0%})" if whole else "none"


def score_report(title: str, systems: dict[str, list[Prediction]]) -> str:
    """Compare one or more systems that were run on the same cases."""
    cases = [prediction.case for prediction in next(iter(systems.values()))]
    unreviewed = sum(not case.reviewed for case in cases)
    lines = [f"# {title}", ""]
    if unreviewed:
        lines += [f"**{unreviewed} of {len(cases)} labels are proposed and not yet reviewed.**", ""]
    lines += [
        "## Product bugs given another label",
        "",
        "This is the most costly mistake, because a real bug could ship.",
        "",
        *table(systems, {
            "Called a test bug or environment problem": lambda p: count(p, "wrong", PRODUCT_BUG),
            "Left as unsure": lambda p: count(p, "unsure", PRODUCT_BUG),
        }),
        "",
        *[
            f"- {name}: {p.case.id} ({p.case.fault}) was called {p.result.category} by {p.result.decided_by}"
            for name, predictions in systems.items()
            for p in predictions
            if p.case.label == PRODUCT_BUG and p.outcome == "wrong"
        ],
        "",
        "## Overall",
        "",
        *table(systems, {
            "Correct": lambda p: count(p, "correct"),
            "Unsure": lambda p: count(p, "unsure"),
            "Wrong": lambda p: count(p, "wrong"),
            "Correct when it gave an answer": answered_correctly,
            "Failures sent to the model": lambda p: str(sum(x.asked_model for x in p)),
            "Average time per failure": lambda p: average_time(p),
            "Average time when the model was asked": lambda p: average_time([x for x in p if x.asked_model]),
            "API cost per failure": lambda p: "$0 (runs locally)",
        }),
        "",
        "## Correct answers per category",
        "",
        *table(systems, {cause: lambda p, cause=cause: count(p, "correct", cause) for cause in CAUSES}),
    ]
    for name, predictions in systems.items():
        lines += ["", f"## Confusion matrix: {name}", "", *confusion_matrix(predictions)]
    return "\n".join(lines) + "\n"


def table(systems: dict[str, list[Prediction]], measures: dict) -> list[str]:
    rows = [f"| {label} | " + " | ".join(measure(p) for p in systems.values()) + " |" for label, measure in measures.items()]
    return ["| | " + " | ".join(systems) + " |", "|---|" + "---|" * len(systems), *rows]


def count(predictions: list[Prediction], outcome: str, cause: str | None = None) -> str:
    chosen = [p for p in predictions if cause in (None, p.case.label)]
    return share(sum(p.outcome == outcome for p in chosen), len(chosen))


def answered_correctly(predictions: list[Prediction]) -> str:
    answered = [p for p in predictions if p.outcome != "unsure"]
    return share(sum(p.outcome == "correct" for p in answered), len(answered))


def average_time(predictions: list[Prediction]) -> str:
    if not predictions:
        return "none"
    seconds = sum(p.seconds for p in predictions) / len(predictions)
    return f"{seconds:.1f} s" if seconds >= 0.1 else f"{seconds * 1000:.2f} ms"


def confusion_matrix(predictions: list[Prediction]) -> list[str]:
    cells = Counter((p.case.label, p.result.category) for p in predictions)
    return [
        "Rows are the true cause. Columns are the tool's answer.",
        "",
        "| | " + " | ".join(CATEGORIES) + " |",
        "|---|" + "---|" * len(CATEGORIES),
        *[f"| **{cause}** | " + " | ".join(str(cells[cause, c]) for c in CATEGORIES) + " |" for cause in CAUSES],
    ]


def stability(runs: list[list[Prediction]]) -> str:
    """How many model answers were the same category in every run."""
    asked = [answers for answers in zip(*runs) if answers[0].asked_model]
    same = sum(len({p.result.category for p in answers}) == 1 for answers in asked)
    return share(same, len(asked))


def answers_json(systems: dict[str, list[Prediction]]) -> str:
    rows = [
        {
            "approach": name,
            "case": p.case.id,
            "fault": p.case.fault,
            "label": p.case.label,
            "outcome": p.outcome,
            "seconds": round(p.seconds, 2),
            **vars(p.result),
        }
        for name, predictions in systems.items()
        for p in predictions
    ]
    return json.dumps(rows, indent=2, ensure_ascii=False) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the triage tool against the labels")
    parser.add_argument("--model", metavar="NAME", help="also score rules plus this local Ollama model")
    parser.add_argument("--runs", type=int, default=1, help="how many times to ask the model")
    parser.add_argument("--final", action="store_true", help="score the final test set")
    args = parser.parse_args()

    which_set = "final" if args.final else "development"
    name = re.sub(r"[^\w.-]", "-", args.model) if args.model else "rules"
    report_file = RESULTS_FOLDER / f"{name}-{which_set}.md"
    if args.final and report_file.exists():
        raise SystemExit(f"{report_file.name} already exists. The final set is scored once.")

    cases = load_cases(which_set)
    if args.final and not all(case.reviewed for case in cases):
        raise SystemExit("Review the labels in evals/review.md before scoring the final set.")
    systems = {"Rules only": predict(cases)}
    extra = ""
    if args.model:
        model = OllamaModel(args.model)
        for approach, (method, added_evidence) in APPROACHES.items():
            print(approach)
            runs = [predict(cases, model, method, added_evidence) for _ in range(args.runs)]
            if all(p.result.decided_by == "fallback:model_failed" for p in runs[0] if p.asked_model):
                raise SystemExit(next(p.result.reason for p in runs[0] if p.asked_model))
            systems[approach] = runs[0]
            if args.runs > 1:
                extra += f"- {approach}: {stability(runs)}\n"
        if extra:
            extra = f"\n## Same category in all {args.runs} runs\n\n{extra}\nScores above use the first run.\n"

    title = f"Rules plus {args.model}, {which_set} set" if args.model else f"Rules only, {which_set} set"
    report = score_report(title, systems) + extra
    RESULTS_FOLDER.mkdir(exist_ok=True)
    report_file.write_text(report)
    report_file.with_suffix(".json").write_text(answers_json(systems))
    print(report)


if __name__ == "__main__":
    main()
