# ai-test-triage

Reads failed Playwright tests, suggests the likely cause and shows the evidence.

**Status:** phase 1 of 6 is built: the demo store, its deliberate faults and the Playwright tests. The triage tool comes next. See the [design and build plan](docs/design.md).

## Run it

You need Node.js 22.18 or later and Python 3.11 or later.

```bash
npm install
npx playwright install chromium
npm test                # all tests should pass
npm run store           # open http://localhost:4300
```

Switch on one deliberate fault and see which tests it breaks:

```bash
python3 evals/run_fault.py cart_total_ignores_quantity
```

Check the fault tooling:

```bash
pip install -r requirements-dev.txt
python3 -m pytest evals
```

All faults are listed in [evals/faults.py](evals/faults.py), and [evals/fault-check.md](evals/fault-check.md) shows how many tests each one breaks.
