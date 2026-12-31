# ai-test-triage

Reads failed Playwright tests, suggests the likely cause and shows the evidence.

**Status:** phases 1 to 4 of 6 are built: the demo store with deliberate faults, the triage command, a dataset of 129 real failures, and a local model step with measured results. A second round to improve the diagnosis is in progress. It is free to run and needs no API key. See the [design and build plan](docs/design.md).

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

After a fix, run the whole suite again and check that the fix worked:

```bash
triage-check before.json after.json
```

It confirms a fix only if every failed test now passes and nothing else broke. A test that was skipped, deleted or marked as expected to fail does not count. It cannot tell whether a test was made easier to pass, so review any change to test files.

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

Compare rules alone with each way of asking the model, and test it against planted instructions:

```bash
python evals/score.py --model gemma4:e2b --runs 3
python evals/injection_check.py --model gemma4:e2b
```

## Results

These are round 1 results. [Round 2](evals/results/README.md) has new evidence, a new way to ask
the model and new unseen failures, and is not scored yet.

The round 1 final set was 29 failures from 9 kinds of fault that were never used to write rules or
instructions. It was scored once, and nothing was tuned afterwards.

| Final set | Rules only | Rules + gemma4:e2b |
|---|---|---|
| Correct | 0 of 29 (0%) | 16 of 29 (55%) |
| Unsure | 29 of 29 (100%) | 3 of 29 (10%) |
| Wrong | 0 of 29 (0%) | 10 of 29 (34%) |
| Product bugs given another label | 0 of 14 | 0 of 14 |

On the development cases the same setup scored 49 of 61 (80%), so it does much worse on new
kinds of failure:

- **The rules recognise only problems they were written for.** On anything new they say unsure.
- **The model did not recognise any of the 9 broken tests.** It blamed the product for 7 and the environment for 2.
- **The model leans towards `product_bug`.** Always answering that would score 14 of 29, so the model beats it by 2.
- **No product bug was mislabeled**, but that same lean helps explain why.

Use a `product_bug` answer as a reason to look, not as proof. More detail, including what was
tried and rejected, is in [the round 1 notes](evals/results/round-1/README.md).

## Dataset

129 failures from real test runs, made by 40 deliberate faults. The 90 from round 1 are for development. The 39 from round 2 are held back for its final test.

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
