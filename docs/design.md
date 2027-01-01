# ai-test-triage: design and build plan

Status: approved. Phases 1 to 6 are built. The workflow was tried on [a demo pull request](https://github.com/gminatoryp/ai-test-triage/pull/1): a bug failed the build and got a comment, then a fix passed and updated the same comment. The fork path has not been tried with a real fork. `gemma4:e2b` was chosen on the development cases, then the final set was scored once: 16 of 29 correct. The author reviewed and approved those 90 labels on 2026-12-31. A second round tried to improve the diagnosis and failed: 16 of 39 correct on new failures (see `evals/results/README.md`). Rules only stays the default. The author approved its 39 new labels on 2026-12-31, before the final set was scored.

## 1. Purpose

When a Playwright test fails, someone has to work out whether the product, the test or the environment is broken. This tool reads the failure, suggests a cause and shows the log lines behind it. It only advises.

The project should also answer a harder question honestly: **how much does an LLM add over simple rules?** "Not much" is an acceptable answer.

## 2. How it fits together

```mermaid
flowchart LR
  A[Playwright run] --> B[results.json + attachments]
  B --> C[Collect evidence]
  C --> D[Remove secrets, trim]
  D --> E{Does a rule match?}
  E -- yes --> H[Result]
  E -- no --> F[LLM: one call, no tools]
  F --> G{Valid JSON and quotes found?}
  G -- yes --> H
  G -- no --> U[unsure] --> H
  H --> I[Summary + triage.json]
```

| Folder | Contents |
|---|---|
| `demo-store/` | Express + TypeScript, plain HTML pages, in-memory data. Products, cart (session cookie), checkout. |
| `tests/` | Playwright UI, API and accessibility (axe) tests. |
| `triage/` | Python package and command. No runtime dependencies: Ollama is called with the standard library. |
| `evals/` | Fault catalog, captured failures, labels, scoring script, results. |

The Python code is one small file per step: `collect.py`, `redact.py`, `rules.py`, `classify.py`, `llm.py`, `report.py`, `cli.py`.

### Result for each failure

| Field | Meaning |
|---|---|
| `category` | `product_bug`, `test_bug`, `environment` or `unsure` |
| `flaky` | True if an attempt failed and a later retry passed. Calculated from the report, never by the LLM. |
| `retries_run` | Makes `flaky: false` readable: with 0 retries it means "not known to be flaky". |
| `evidence` | Exact quotes from the logs |
| `reason`, `next_step` | Short text |
| `decided_by` | `rule:<name>`, `llm` or `fallback:<why>` |

## 3. Key decisions

**Console and network errors need a small test fixture.** Playwright's JSON report does not include them. A shared fixture in `tests/` records them and attaches them to each failed test. Reports without the fixture still work, with less evidence.

**The evidence sent to the LLM is built from an allow-list.** We copy named fields into it, rather than sending the report and deleting what looks dangerous. Traces, screenshots and videos are never sent. Redaction then removes cookies, tokens, auth headers and form values, including values Playwright prints in lines such as `fill("...")`.

**Quotes are checked against the redacted text the LLM saw.** The match is exact apart from collapsed whitespace, and very short quotes are rejected because they would match anything. This proves a quote is real. It does not prove the quote supports the conclusion.

**A report cannot make the tool read other files.** Reports can name attachment files by path. Only known text attachments are read, and only from inside the project or the report's own folder.

**Triage advises. Fixing is a separate step.** `--fix-brief` writes the likely cause, evidence, reproduce command and places to look, plus rules such as "do not skip or loosen a test". A person or a coding assistant makes the fix. `triage-fix` can try one too, and is described below.

**Rules come first and may decline.** Each rule is a small named function. For example, "connection refused" on the store's address means `environment`. If no rule matches, rules-only mode reports `unsure`.

**Every LLM problem ends in `unsure`.** That covers timeouts, refusals, invalid JSON, a missing key and unverified quotes. The triage command does not change the test job's pass or fail status.

**Log text is untrusted.** It goes in a marked data section, the LLM has no tools, and its output can only fill the fields above. An injected instruction could still mislead a classification, so we test for that and document the remaining risk. Text in the pull request comment is escaped.

**The model is asked twice, in two different ways.** Round 2 adds this. First it chooses a category from the failure alone. Then it answers five yes-or-no questions with facts about the whole run, and plain code in `questions.py` turns those answers into a category. If the two contradict, the result is `unsure`. The questions alone were less accurate, so they can only add doubt.

**The rest of the run is evidence too.** `facts.py` works out what one failure cannot show, such as whether the same request worked in other tests. This is plain code, so these facts are never guesses.

## 4. Evaluation

This section describes round 1. Round 2 uses the same rules with 13 new faults. `evals/results/README.md` lists what differs.

### Creating real failures

| True cause | How it is produced |
|---|---|
| `product_bug` | Switch on a named store fault, such as a wrong cart total |
| `test_bug` | Apply a small patch to a temporary copy of the tests, such as an outdated selector. A store switch cannot create a test bug. |
| `environment` | Break the setup, such as stopping the server or slowing the network |

There are 27 faults (12 product, 8 test, 7 environment). Taking at most 4 failures from each keeps one fault from dominating and gives 60 to 100 failures. Every failure comes from a real run. These are real failures from deliberate faults, not failures found in a production system, and the README will say so.

### Keeping it fair

1. **The split is fixed before any rule is written.** Phase 2 rules could otherwise be tuned on the final test set by accident. 9 of the 27 faults, spread across the three causes, were locked in `evals/results/round-1/split.json`. The 20 failures used in phase 2 come only from the other 18.
2. **The final set is not scored until the end of phase 4.** `score.py` scores development cases unless told otherwise.
3. **Rules need a development example.** A rule is added only if a development failure shows the need for it. For example, there is no accessibility rule yet, because both accessibility faults are in the final set. One later exception: `files_unreachable` came from using the tool on another project, not from a development failure, so the scores say nothing about it.
4. **All failures from one fault stay on the same side** of the split. So do faults that look alike, such as the two accessibility faults.
5. **No answers in the input.** Faults are set when the server starts, so names never appear in URLs or requests. Cases have neutral IDs and labels live in a separate file. An automated test searches every prompt for fault names and labels.
6. **You review every label.** A fault can break a test for an unexpected reason, so the recorded fault is a proposed label.
7. **`unsure` is an answer, not a true cause.** Each case has one of three true causes. An `unsure` answer counts as not correct and is also reported separately.

### What gets reported

Rules alone against rules plus LLM: accuracy per category, confusion matrix, unsure rate, cost and time per failure. **Product bugs given another label appear first**, with `unsure` counted separately from a confidently wrong label.

### Limits to state openly

- The final set is small: 29 failures from 9 faults. Counts are shown beside percentages.
- The same author wrote the faults and the rules, which may flatter the rules even with a locked split.
- Code diffs are supported but not scored. The faults are switches, so a diff would give away the answer.
- An intended product change and an outdated test can look identical in the logs. `unsure` is often the right answer there.
- A test that forgets its token and an environment that never supplied one both return 401. The logs may not separate them.
- LLM answers vary between runs. We repeat development runs to measure how much.

## 5. GitHub Actions

One `pull_request` workflow with two jobs:

1. **test**: runs the tests and uploads the report. No secrets.
2. **triage**: runs even if tests fail, then creates or updates one comment, found by a hidden marker.

For forks, GitHub withholds secrets and gives a read-only token. Those runs use rules only and write to the job summary instead of a comment. We never use `pull_request_target`, which can expose secrets to fork code.

The alternative, a second `workflow_run` workflow, could comment on fork pull requests. It is harder to explain and secure, so it is left out of version one.

## 6. Approaches considered

| Approach | Verdict |
|---|---|
| Rules, then LLM | **Chosen.** Cheap, explainable, and shows what the LLM adds. |
| LLM for everything | Simpler, but costs more and hides whether the LLM was needed. |
| Rules only | Free and predictable, but weak on ambiguous failures. Kept as the baseline. |

## 7. LLM

The project must be free to build and run.

- **Default:** rules only. No API key, no account, no cost.
- **Phase 4:** a free open model running locally through Ollama on a Mac mini (M4, 16 GB memory). The first model to measure is `gemma4:e2b`. Cloud models are refused so logs stay on the computer.
- **GitHub Actions:** rules only.

Only `llm.py` knows how the model is called, so a paid provider could be added later by changing one file.

## 8. Build plan

The main use is a public demo. The tool must also work on the author's own apps, so nothing in `triage/` may depend on the demo store.

Each phase ends with test results, a plain-English explanation and a stop for approval.

| Phase | Build | Done when |
|---|---|---|
| 1. Store and tests | Store, faults, Playwright tests, evidence fixture, fault catalog, locked split | All tests pass with no faults. Each fault makes at least one test fail. |
| 2. Rules-only triage | Collect, redact, rules, report, fix brief, command, unit tests | 20 real failures from development faults are processed without a crash. Planted secrets do not appear in the output. |
| 3. Dataset and baseline | Capture script, 60 to 100 cases, label review, scoring script | You have approved the labels. The rules-only score can be reproduced with one command. |
| 4. LLM and comparison | LLM step, quote check, fake LLM tests, injection test, comparison | All prompt changes use development cases, then the final set is scored. |
| 5. GitHub Actions | Workflow and updating comment | A test pull request shows one comment that updates. A failing test still fails the build. The fork path has no secrets. |
| 6. README | Problem, demo, diagram, results, tradeoffs, limits, setup | A new clone works by following only the README. |

After version one:

| Step | Build | Done when |
|---|---|---|
| Use on private apps | Run triage on two of the author's own apps, one at a time. Add the evidence fixture to each. | A real failure in each app gets a useful answer. No private logs or data enter this repo. |
| 7. Automatic fixing | A separate `triage-fix` command that drafts a small change on a new branch and reruns the tests. Free local model first. | It is measured on bugs written into the code, not on switches. It rejects any change to tests and never merges. |

`triage-check` was added after phase 4. It compares reports from before and after a fix, uses no model, and is the check that phase 7 must pass before it proposes a change.

### Phase 7: automatic fixing

Status: built. It fixed 1 of 4 held-back bugs, and at best 3 of 8 practice bugs (see `evals/results/README.md`). The author approved the design on 2026-12-31.

**Approaches.** A local model was chosen because it is free and the code stays on the computer. A paid model would probably fix more, but costs money and receives the code. A coding assistant using the fix brief works today, but is not automatic.

**The tests run first, in the copy.** The first design started from a saved report. That report could come from different code, and a fix would then look proven when nothing had changed. So the command makes its own "before" run.

**The model can only change files it was shown.** Tests, settings and links are left out, so an edit to them fails the same check as any unknown file. The edit must match exactly one place in the code.

**A fix counts only if** every failing test passes, nothing else breaks or disappears, and the run changed no other file.

**What remains risky.** The tests run the model's code before a person reads it. Edits that add imports, network requests or commands are refused, but a word list is not a sandbox. If a test is wrong, the model may change good code to match it. Two bugs at once are never fixed, because each try makes one edit.

**Measurement.** 12 bugs are written into a copy of the store without its fault switches. 4 are held back. With the right answers in place of a model, all 12 are confirmed, so the steps around the model work. Three ways of asking were compared on the practice bugs, and the best one is used for the held-back bugs.

Out of scope for version one: automatic fixing, agents, vector databases, fine-tuning and a web dashboard.
