# ai-test-triage

Reads failed Playwright tests, suggests the likely cause and shows the evidence.

**Status:** phases 1 to 3 of 6 are built: the demo store with deliberate faults, the triage command using rules only, and a dataset of 90 real failures. Phase 4, the local model step, is built and being measured. It is free to run and needs no API key. See the [design and build plan](docs/design.md).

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

Score the rules on the development cases:

```bash
python evals/score.py
```

## Add a free local model (optional)

Install [Ollama](https://ollama.com/download), then:

```bash
ollama pull gemma4:e2b
triage results.json --model gemma4:e2b
```

The model sees only the failures the rules leave unsure. It runs on your computer, so there is no API cost and your logs stay there.

Compare rules alone with rules plus the model, and test it against planted instructions:

```bash
python evals/score.py --model gemma4:e2b --runs 3
python evals/injection_check.py --model gemma4:e2b
```

## Dataset

90 failures from real test runs, made by 27 deliberate faults. 61 are for development and 29 are held back for the final test.

- [Fault catalog](evals/faults.py) and [how many tests each fault breaks](evals/fault-check.md)
- [Label review sheet](evals/review.md)
- [Rules-only score on the development set](evals/results/rules-development.md)

## Use it on another project

Run that project's Playwright tests with a JSON report, then triage it:

```bash
PLAYWRIGHT_JSON_OUTPUT_NAME=results.json npx playwright test --reporter=list,json
triage results.json --fix-brief fix-brief.md
```

Reports include console and network errors only if the project uses a fixture like [tests/support/fixtures.ts](tests/support/fixtures.ts). Secrets are removed where they can be recognised, but check the output before sharing it.
