# ai-test-triage

Reads failed Playwright tests, suggests the likely cause and shows the evidence.

**Status:** phases 1 and 2 of 6 are built: the demo store with deliberate faults, and the triage command using rules only. It is free to run and needs no API key. See the [design and build plan](docs/design.md).

## Run it

You need Node.js 22.18 or later and Python 3.11 or later.

```bash
npm install
npx playwright install chromium
npm test                # all tests should pass
npm run store           # open http://localhost:4300
```

Install the triage command:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Break the store on purpose, then ask why the tests failed:

```bash
python evals/run_fault.py checkout_returns_server_error
triage evals/.work/results/checkout_returns_server_error.json --fix-brief fix-brief.md
```

This prints a summary and saves `triage.json`. The fix brief is a file you can give to a developer or a coding assistant. The tool itself never changes code or test results.

Run the unit tests:

```bash
pytest
```

All faults are listed in [evals/faults.py](evals/faults.py). [evals/fault-check.md](evals/fault-check.md) shows how many tests each one breaks, and [evals/phase2-check.md](evals/phase2-check.md) shows the rules on 20 real failures.
