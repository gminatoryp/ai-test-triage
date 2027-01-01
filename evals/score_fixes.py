"""Measure `triage-fix` on bugs written into the store's code.

    python evals/score_fixes.py --answer-key           # no model: check the bugs and the tool
    python evals/score_fixes.py --model gemma4:e2b     # the 8 practice bugs, asked in every way
    python evals/score_fixes.py --model gemma4:e2b --final   # the 4 held-back bugs, once, with the default way

Port 4300 must be free. Results go to evals/results/. Passing the tests is not the same as being
right, so every fix that differs from the original code is printed there for a person to judge.
"""

import argparse
import json
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

from bugs import BUGS, STORE, Bug, answer_key, build_project

from triage.classify import AskModel
from triage.collect import ReportError
from triage.fix import DEFAULT_METHOD, METHODS, FixError, Method, find_fix, models
from triage.llm import ModelError

RESULTS = Path(__file__).with_name("results")


SAME, PASSES, NONE, STOPPED = "same as the original code", "passes the tests, needs a person", "no fix", "stopped"


def measure(bug: Bug, ask: tuple[AskModel, AskModel], name: str, method: Method) -> dict:
    answers: list[dict] = []
    outcome, diff = NONE, ""
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as temporary:
        project = Path(temporary) / "store"
        project.mkdir()
        build_project(project, bug)
        try:
            branch = find_fix(project, STORE, *ask, name, method, answers)
        except (FixError, ReportError, ModelError) as error:
            print(f"  stopped: {error}")
            branch, outcome, diff = None, STOPPED, str(error)
        if branch:
            show = lambda *what: subprocess.run(["git", "show", *what], cwd=project, check=True, capture_output=True, text=True).stdout  # noqa: E731
            broken = (project / STORE / bug.file).read_text()
            same = show(f"{branch}:{STORE}/{bug.file}") == broken.replace(bug.wrong, bug.right)
            outcome, diff = (SAME if same else PASSES), show("--format=", branch)
    return {"bug": bug.number, "outcome": outcome, "seconds": round(time.monotonic() - started), "diff": diff, "answers": answers}


def write_report(scores: dict[str, list[dict]], name: str, which: str) -> Path:
    """scores: way of asking -> one row for each bug"""
    row = lambda *cells: "| " + " | ".join(map(str, cells)) + " |"  # noqa: E731
    lines = [f"# triage-fix with {name}, {which} bugs", "", row("", *scores), row(*["---"] * (len(scores) + 1))]
    for outcome in (SAME, PASSES, NONE, STOPPED):
        lines.append(row(outcome.capitalize(), *[f"{sum(r['outcome'] == outcome for r in rows)} of {len(rows)}" for rows in scores.values()]))
    lines += ["", row("Bug", *scores), row(*["---"] * (len(scores) + 1))]
    for same_bug in zip(*scores.values()):
        lines.append(row(same_bug[0]["bug"], *[f"{r['outcome']} ({len(r['answers'])} tries, {r['seconds']} s)" for r in same_bug]))
    lines += ["", "## Why tries failed", "", row("Problem", *scores), row(*["---"] * (len(scores) + 1))]
    reasons = {way: Counter(a["problem"].splitlines()[0].split(":")[0] for r in rows for a in r["answers"] if a["problem"]) for way, rows in scores.items()}
    for reason in sorted(set().union(*reasons.values())):
        lines.append(row(reason, *[reasons[way][reason] for way in scores]))
    for way, rows in scores.items():
        for r in rows:
            if r["outcome"] == PASSES:
                lines += ["", f"## Judge this change: bug {r['bug']}, {way}", "", "````diff", r["diff"].strip(), "````"]
    path = RESULTS / f"fixes-{name.replace(':', '-').replace('/', '-')}-{which}.md"
    path.write_text("\n".join(lines) + "\n")
    path.with_suffix(".json").write_text(json.dumps(scores, indent=2) + "\n")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure triage-fix")
    who = parser.add_mutually_exclusive_group(required=True)
    who.add_argument("--model", metavar="NAME")
    who.add_argument("--answer-key", action="store_true", help="use the right answers in place of a model")
    parser.add_argument("--final", action="store_true", help="the held-back bugs")
    args = parser.parse_args()

    bugs = [bug for bug in BUGS if args.answer_key or bug.final == args.final]
    ways = {DEFAULT_METHOD: METHODS[DEFAULT_METHOD]} if args.final else METHODS
    if args.answer_key:
        ways = {way: method for way, method in METHODS.items() if not method.think}
    scores = {}
    for way, method in ways.items():
        ask = models(args.model, method) if args.model else None
        scores[way] = []
        for bug in bugs:
            print(f"\n=== {way}: bug {bug.number} ===", flush=True)
            scores[way].append(measure(bug, ask or (answer_key(bug),) * 2, args.model or "answer key", method))
    if args.answer_key:
        wrong = [(way, row["bug"]) for way, rows in scores.items() for row in rows if row["outcome"] != SAME]
        raise SystemExit(f"These did not work: {wrong}" if wrong else 0)
    path = write_report(scores, args.model, "final" if args.final else "practice")
    print("\n" + path.read_text().split("\n## Judge")[0] + f"\nSaved {path}")


if __name__ == "__main__":
    main()
