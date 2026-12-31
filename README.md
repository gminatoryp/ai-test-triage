# ai-test-triage

Reads failed Playwright tests, suggests the likely cause and shows the evidence.

**Status:** phases 1 to 5 of 6 are built: the demo store with deliberate faults, the triage command, a dataset of 129 real failures, a local model step with measured results, and a GitHub Actions workflow. It is free to run and needs no API key. See the [design and build plan](docs/design.md).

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

**The rules are cautious and the free local model is not reliable.** It was tested twice, each time
once only, on kinds of failure that were never used to build the tool.

| Unseen failures | Rules only | Rules + gemma4:e2b |
|---|---|---|
| Round 1: correct / unsure / wrong | 0 / 29 / 0 | 16 / 3 / 10 |
| Round 2: correct / unsure / wrong | 0 / 39 / 0 | 16 / 5 / 18 |
| Product bugs given another label, both rounds | 0 of 25 | 4 of 25 |

- **The rules settle familiar problems.** They answered 43 of 90 development failures, all correctly,
  though they were written from those failures. On anything new they said `unsure`.
- **The model is wrong too often on new problems**, so it is off unless you ask for it. Treat its
  answer as a hint. Its description of what happened is more useful than the cause it names.
- **Development scores were misleading.** Round 2 scored 72 of 90 on development cases and 16 of 39
  on new ones. Without a held-back set, this would have looked like a success.

What was tried, including what failed, is in [evals/results](evals/results/README.md).

## Dataset

129 failures from real test runs, made by 40 deliberate faults. The 90 from round 1 are for development. The 39 from round 2 were held back for its final test.

- [Fault catalog](evals/faults.py) and [how many tests each fault breaks](evals/fault-check.md)
- [Label review sheet](evals/review.md)
- [Rules-only score on the development set](evals/results/rules-development.md)

## On pull requests

[The workflow](.github/workflows/tests.yml) runs the tests, then writes one comment with the
evidence for each failure and the likely cause if a rule recognises it. New commits update the
same comment. It uses rules only, so it needs no API key.

- A failing test still fails the build. The triage job only advises.
- Forks get no secrets and a read-only token. Their results go to the job summary instead.

## Use it on another project

Run that project's Playwright tests with a JSON report, then triage it:

```bash
PLAYWRIGHT_JSON_OUTPUT_NAME=results.json npx playwright test --reporter=list,json
triage results.json --fix-brief fix-brief.md
```

Reports include console and network errors only if the project uses a fixture like [tests/support/fixtures.ts](tests/support/fixtures.ts). Secrets are removed where they can be recognised, but check the output before sharing it.
