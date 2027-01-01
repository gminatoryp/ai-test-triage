# AI Test Triage

**[Try the interactive demo](https://gypark.vercel.app/projects/ai-test-triage)**. It runs in your browser, with nothing to install.

When a Playwright test fails, this tool shows the evidence and suggests the likely cause: a product bug, a broken test or an environment problem. If the evidence is not clear, it says `unsure`.

It is free, needs no API key and never changes test results. A separate, experimental command can [try a fix](#try-a-fix-experimental) on a new branch.

[![The demo. A practice store shows "Internal server error" after an order. The tool is run with one line, and answers: the store is broken.](docs/images/demo.png)](https://gypark.vercel.app/projects/ai-test-triage)

**Jump to:** [What I found](#what-i-found) | [Run it yourself](#run-it-yourself) | [Results](#results) | [Use it on your own project](#use-it-on-your-own-project)

## The problem

A failed test does not say what is wrong. The product may be broken, the test may be out of date, or a server may be down. Someone has to read the logs and decide, and calling a real bug "just a broken test" can let it ship.

I built this to answer two questions: how much of that sorting can be automated safely, and does an AI model help?

## What I found

- **Simple rules are safe but narrow.** They have not given a wrong answer on this project's data, and they say `unsure` about anything unfamiliar.
- **A free local AI model did not help enough to trust.** On new kinds of failure it was wrong 34% of the time in round 1 and 46% in round 2, so it is off by default.
- **The practice score was misleading.** Round 2 was wrong 3% of the time on practice cases and 46% on unseen ones. Without a held-back test set, I would have shipped it.
- **The same model is weak at fixing bugs.** It got 1 of 4 held-back bugs past the tests, and that change still needed a correction. The checks around it stopped every change that failed a test.

[Full results](#results) are below.

## See it work

[The interactive demo](https://gypark.vercel.app/projects/ai-test-triage) replays four saved results: a correct answer, an `unsure`, a wrong answer from the AI, and an AI fix that passed every test but still had a mistake.

On [this demo pull request](https://github.com/gminatoryp/ai-test-triage/pull/1), a deliberate search bug failed the build and the tool commented with the evidence. A fix then passed, and the same comment was updated.

When a rule recognises the failure, the output looks like this:

```text
PRODUCT BUG  ui/checkout.spec.ts > Checkout page > order reaches the admin list
  Evidence:  POST http://127.0.0.1:4313/api/checkout returned 500
  Reason:    The server answered a request with an internal error (500).
  Next step: Find this request in the server logs and fix the error behind it.
```

## How it works

```mermaid
flowchart TD
    A[Playwright report] --> B[Collect logs from failed tests]
    B --> C[Remove secrets and shorten]
    C --> D{Does a rule match?}
    D -- yes --> G[Cause and evidence]
    D -- no --> E{Model turned on?}
    E -- no --> U[unsure and evidence]
    E -- yes --> F[Ask the local model]
    F --> H{Valid answer with real quotes?}
    H -- yes --> G
    H -- no --> U
    G --> R[Summary, JSON, fix brief or PR comment]
    U --> R
```

The code is about 1,300 lines of Python with no dependencies. Each step is one file in [`triage/`](triage): `collect.py`, `redact.py`, `rules.py`, `classify.py` and `report.py`.

## Run it yourself

You need Node.js 22.18 or later and Python 3.11 or later. On Windows, use WSL.

**1. Install**

```bash
git clone https://github.com/gminatoryp/ai-test-triage.git
cd ai-test-triage
npm ci
npx playwright install chromium
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**2. Run the tests.** All of them should pass.

```bash
npm test
pytest
```

**3. Break the store and ask why the tests failed**

```bash
python evals/run_fault.py checkout_returns_server_error
triage evals/.work/results/checkout_returns_server_error.json --fix-brief fix-brief.md
```

This prints a summary and saves `triage.json`. The fix brief is a file to give to a developer or a coding assistant.

**4. Check a fix.** This compares the broken run with a healthy one.

```bash
python evals/run_fault.py none
triage-check evals/.work/results/checkout_returns_server_error.json evals/.work/results/none.json
```

It confirms a fix only if every failed test now passes and nothing else broke. Skipped or deleted tests do not count.

To see the demo store, run `npm run store` and open http://localhost:4300.

## Results

I made 40 deliberate faults in a small demo store, its tests and its environment, then captured 129 real test failures from them. I reviewed every label. Each round was scored once on kinds of fault that were not used to build that round's version.

| Unseen failures | Rules only | Rules + gemma4:e2b |
|---|---|---|
| Round 1: correct / unsure / wrong | 0 / 29 / 0 | 16 / 3 / 10 |
| Round 2: correct / unsure / wrong | 0 / 39 / 0 | 16 / 5 / 18 |
| Product bugs given another label | 0 of 25 | 4 of 25 |

On the 90 practice cases, the rules answered 43 and got all of them right. They were written from those cases, so that shows they are careful, not that they generalise.

Round 2 added more evidence and a second opinion from the same model. It missed all three targets I set beforehand. The model often described a failure well and then blamed the wrong thing.

[The results log](evals/results/README.md) covers what was tried, including what failed. The [fault list](evals/faults.py) and [label review sheet](evals/review.md) are also here.

## Decisions and tradeoffs

| Decision | Why | Cost |
|---|---|---|
| Rules run first | Free, fast and easy to explain | Each rule covers only a known problem |
| `unsure` is a normal answer | A wrong answer costs more than no answer | People still read many failures |
| The model is off by default | It was wrong too often on new failures | No suggested cause for unfamiliar failures |
| Every model quote must exist in the logs | Stops invented evidence | A real quote can still support a wrong conclusion |
| Flaky tests are found from retries, not by the model | A retry result is a fact | Rare flakiness can be missed |
| `triage` only advises | A build must not pass because of a guess | A person makes the fix |

## Safety

- **Secrets:** cookies, tokens, sign-in headers and form values are removed before anything is saved or sent to a model. This matches known patterns, so check the output before sharing it.
- **Untrusted text:** logs can contain planted instructions. The model has no tools and cannot write anything. In tests it never obeyed a planted order, but added text sometimes changed its answer.
- **Pull requests from forks:** they get no secrets and a read-only token. Results go to the job summary instead of a comment.

## Limits

- The failures are real, but they come from faults I made in a small demo store, not from a production system.
- I wrote both the faults and the rules, which may flatter the rules.
- Some causes cannot be told apart from logs. An outdated test and an unwanted product change can look the same.
- Only one small model was tested on unseen failures. A larger one may do better.
- The fork path of the workflow has not been tried with a real fork.

## Use it on your own project

Run your Playwright tests with a JSON report, then triage it:

```bash
PLAYWRIGHT_JSON_OUTPUT_NAME=results.json npx playwright test --reporter=list,json
triage results.json --fix-brief fix-brief.md
```

Run it from the project's folder, so it can open the page content Playwright saved.

The brief includes a command to rerun each test. If your tests use a live site by default, give the tool a safe command instead. `{test}` becomes the test's file and line:

```bash
triage results.json --fix-brief fix-brief.md --reproduce "BASE_URL=http://localhost:3000 npx playwright test {test}"
```

For better evidence, copy the idea in [`tests/support/fixtures.ts`](tests/support/fixtures.ts). It records console errors and failed requests, which Playwright's report leaves out.

For comments on pull requests, start from [the workflow](.github/workflows/tests.yml).

<details>
<summary><strong>Try the local model</strong></summary>

Install [Ollama](https://ollama.com/download), then:

```bash
ollama pull gemma4:e2b
triage results.json --model gemma4:e2b
```

It sees only what the rules leave unsure. It runs on your computer, so it is free and your logs stay there. Treat its answer as a hint.

To repeat the practice scores and the planted-instruction check:

```bash
python evals/score.py --model gemma4:e2b
python evals/injection_check.py --model gemma4:e2b
```

</details>

## Try a fix (experimental)

`triage-fix` asks a local model for one small change and keeps it only if the tests prove it. **With a small free model it passed the tests on 1 of 4 held-back bugs** and at best 3 of 8 practice bugs, so it is not good enough to rely on. Use it only on the demo store for now.

```bash
triage-fix --allow demo-store --model gemma4:e2b
```

1. It copies your last commit to a temporary folder and runs the whole test suite there.
2. It sends the cleaned errors and the code in the folder you named to the model on your computer.
3. The model proposes one edit. Edits to tests, settings or other files are refused.
4. The whole suite runs again, and `triage-check` compares the two runs. It tries up to three times.
5. A confirmed fix goes on a new branch. Nothing is pushed or merged. **Review it: passing tests do not prove a change is right.**

The tests run code the model wrote before anyone has read it. Edits that add imports, network requests or commands are refused, but that check is not a sandbox. It fixes one bug at a time, in one place.

To measure it on [12 bugs written into the store's code](evals/bugs.py), 4 of them held back:

```bash
python evals/score_fixes.py --answer-key         # no model: checks the bugs and the tool
python evals/score_fixes.py --model gemma4:e2b   # the 8 practice bugs, asked in three ways
```

## More

- [Design and build plan](docs/design.md)
- **Next:** try `triage-fix` with a larger model. That would need new held-back bugs, because these have now been used.
- [MIT license](LICENSE): you can use, change and share this code.
