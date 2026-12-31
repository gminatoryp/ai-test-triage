"""The `triage` command. It reads a report and writes advice. It never changes code or test results."""

import argparse
import sys
from pathlib import Path

from .collect import ReportError, read_report
from .redact import clean
from .report import fix_brief, summary, to_json
from .rules import apply_rules


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triage", description="Suggest why Playwright tests failed")
    parser.add_argument("report", type=Path, help="Playwright JSON report")
    parser.add_argument("--output", type=Path, default=Path("triage.json"), help="where to save the results")
    parser.add_argument("--fix-brief", type=Path, metavar="FILE", help="also write a brief for whoever fixes the failures")
    parser.add_argument("--diff", type=Path, metavar="FILE", help="a git diff to include as evidence")
    args = parser.parse_args(arguments)

    try:
        diff = args.diff.read_text(encoding="utf-8", errors="replace") if args.diff else ""
        failures = [clean(failure) for failure in read_report(args.report, diff)]
        triaged = [(failure, apply_rules(failure)) for failure in failures]
        args.output.write_text(to_json(triaged), encoding="utf-8")
        if args.fix_brief:
            args.fix_brief.write_text(fix_brief(triaged), encoding="utf-8")
    except (ReportError, OSError) as error:
        print(f"triage: {error}", file=sys.stderr)
        return 2

    print(summary(triaged))
    print(f"\nSaved {args.output}" + (f" and {args.fix_brief}" if args.fix_brief else ""))
    return 0  # test failures are the test job's business, not ours


if __name__ == "__main__":
    raise SystemExit(main())
