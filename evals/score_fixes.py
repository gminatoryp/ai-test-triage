"""Measure `triage-fix` on bugs written into the store's code.

    python evals/score_fixes.py --answer-key           # no model: check the bugs and the tool
    python evals/score_fixes.py --model gemma4:e2b     # the 8 practice bugs
    python evals/score_fixes.py --model gemma4:e2b --final   # the 4 held-back bugs, once

Port 4300 must be free. Results go to evals/results/. Passing the tests is not the same as being
right, so every fix that differs from the original code is printed there for a person to judge.
"""

import argparse
import json
import subprocess
import tempfile
import time
from pathlib import Path

from bugs import BUGS, STORE, Bug, answer_key, build_project

from triage.classify import AskModel
from triage.collect import ReportError
from triage.fix import MODEL_OPTIONS, FixError, find_fix
from triage.llm import ModelError, OllamaModel

RESULTS = Path(__file__).with_name("results")


def measure(bug: Bug, ask_model: AskModel, name: str) -> dict:
    tries = 0

    def counted(*question) -> str:
        nonlocal tries
        tries += 1
        return ask_model(*question)

    started = time.monotonic()
    with tempfile.TemporaryDirectory() as temporary:
        project = Path(temporary) / "store"
        project.mkdir()
        build_project(project, bug)
        try:
            branch = find_fix(project, STORE, counted, name)
        except (FixError, ReportError) as error:
            print(f"  stopped: {error}")
            return {"bug": bug.number, "outcome": "stopped", "tries": tries, "seconds": 0, "diff": str(error)}
        diff = ""
        outcome = "no fix"
        if branch:
            show = subprocess.run(["git", "show", "--format=", branch], cwd=project, check=True, capture_output=True, text=True)
            fixed = subprocess.run(["git", "show", f"{branch}:{STORE}/{bug.file}"], cwd=project, check=True, capture_output=True, text=True)
            diff = show.stdout
            broken = (project / STORE / bug.file).read_text()
            same = fixed.stdout == broken.replace(bug.wrong, bug.right)
            outcome = "same as the original code" if same else "passes the tests, needs a person"
    return {"bug": bug.number, "outcome": outcome, "tries": tries, "seconds": round(time.monotonic() - started), "diff": diff}


def write_report(rows: list[dict], name: str, which: str) -> Path:
    count = lambda outcome: sum(row["outcome"] == outcome for row in rows)  # noqa: E731
    lines = [
        f"# triage-fix with {name}, {which} bugs", "",
        f"- Same as the original code: {count('same as the original code')} of {len(rows)}",
        f"- Passes the tests, needs a person to judge: {count('passes the tests, needs a person')} of {len(rows)}",
        f"- No fix found: {count('no fix')} of {len(rows)}",
        f"- Stopped by a problem: {count('stopped')} of {len(rows)}", "",
        "| Bug | Result | Tries | Seconds |", "|---|---|---|---|",
        *[f"| {row['bug']} | {row['outcome']} | {row['tries']} | {row['seconds']} |" for row in rows], "",
    ]
    for row in rows:
        if row["outcome"] == "passes the tests, needs a person":
            lines += [f"## Bug {row['bug']}: judge this change", "", "````diff", row["diff"].strip(), "````", ""]
    path = RESULTS / f"fixes-{name.replace(':', '-').replace('/', '-')}-{which}.md"
    path.write_text("\n".join(lines))
    path.with_suffix(".json").write_text(json.dumps(rows, indent=2) + "\n")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure triage-fix")
    who = parser.add_mutually_exclusive_group(required=True)
    who.add_argument("--model", metavar="NAME")
    who.add_argument("--answer-key", action="store_true", help="use the right answers in place of a model")
    parser.add_argument("--final", action="store_true", help="the held-back bugs")
    args = parser.parse_args()

    model = OllamaModel(args.model, **MODEL_OPTIONS) if args.model else None
    bugs = [bug for bug in BUGS if args.answer_key or bug.final == args.final]
    rows = []
    try:
        for bug in bugs:
            print(f"\n=== Bug {bug.number} ===", flush=True)
            rows.append(measure(bug, model or answer_key(bug), args.model or "answer key"))
    except ModelError as error:
        raise SystemExit(f"Stopped, and no score was saved: {error}") from error
    if args.answer_key:
        good = sum(row["outcome"] == "same as the original code" for row in rows)
        raise SystemExit(0 if good == len(rows) else f"Only {good} of {len(rows)} worked")
    path = write_report(rows, args.model, "final" if args.final else "practice")
    print("\n" + path.read_text().split("\n## ")[0] + f"\nSaved {path}")


if __name__ == "__main__":
    main()
