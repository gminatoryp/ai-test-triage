"""The `triage` command. It reads a report and writes advice. It never changes code or test results."""

import argparse
import sys
from pathlib import Path

from .classify import AskModel, classify
from .collect import ReportError, read_report
from .llm import ModelError, OllamaModel
from .models import UNSURE, Failure, Result
from .redact import clean
from .report import LOG_TITLES, comment, fix_brief, summary, to_json
from .rules import apply_rules


def triage(failure: Failure, ask_model: AskModel | None = None, method: str = "both") -> Result:
    """Rules first. The model, if there is one, sees only what the rules left unsure."""
    result = apply_rules(failure)
    if result.category == UNSURE and ask_model:
        return classify(failure, ask_model, method)
    return result


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triage", description="Suggest why Playwright tests failed")
    parser.add_argument("report", type=Path, help="Playwright JSON report")
    parser.add_argument("--output", type=Path, default=Path("triage.json"), help="where to save the results")
    parser.add_argument("--fix-brief", type=Path, metavar="FILE", help="also write a brief for whoever fixes the failures")
    parser.add_argument("--reproduce", metavar="COMMAND",
                        help="the command the brief gives for rerunning a test. {test} becomes the test's file and line")
    parser.add_argument("--comment", type=Path, metavar="FILE", help="also write a Markdown comment for a pull request")
    parser.add_argument("--diff", type=Path, metavar="FILE", help="a git diff to include as evidence")
    parser.add_argument("--model", metavar="NAME", help="also ask a local Ollama model, such as gemma4:e2b")
    args = parser.parse_args(arguments)

    try:
        ask_model = OllamaModel(args.model) if args.model else None
        diff = args.diff.read_text(encoding="utf-8", errors="replace") if args.diff else ""
        failures = [clean(failure) for failure in read_report(args.report, diff)]
        triaged = [(failure, triage(failure, ask_model)) for failure in failures]
        args.output.write_text(to_json(triaged), encoding="utf-8")
        if args.fix_brief:
            args.fix_brief.write_text(fix_brief(triaged, args.reproduce), encoding="utf-8")
        if args.comment:
            args.comment.write_text(comment(triaged), encoding="utf-8")
    except (ReportError, ModelError, OSError) as error:
        print(f"triage: {error}", file=sys.stderr)
        return 2

    missing = {name for failure in failures for name in failure.missing}
    if missing:
        names = ", ".join(title.lower() for name, title in LOG_TITLES.items() if name in missing)
        print(f"triage: warning: some saved evidence could not be opened ({names}). "
              "Run triage from the project's folder, on the machine that ran the tests.\n", file=sys.stderr)

    print(summary(triaged))
    print("\nSaved " + ", ".join(str(path) for path in (args.output, args.fix_brief, args.comment) if path))
    return 0  # test failures are the test job's business, not ours


if __name__ == "__main__":
    raise SystemExit(main())
