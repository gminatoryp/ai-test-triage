# Results

- **Round 1** is finished: [what we tried and the final score](round-1/README.md). On 29 unseen
  failures, rules plus gemma4:e2b got 16 correct, 3 unsure and 10 wrong.
- **Round 2** is finished and did not work. On 39 unseen failures, the new method got 16 correct,
  5 unsure and 18 wrong. It missed all three targets.

**Conclusion:** gemma4:e2b is not reliable enough to name the cause of a new kind of failure. The
tool uses rules only unless you ask for the model, and its answers are hints to check.

## Round 2: final set, scored once

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| Correct | 0 of 39 | 18 of 39 (46%) | 16 of 39 (41%) |
| Unsure | 39 of 39 | 2 of 39 (5%) | 5 of 39 (13%) |
| Wrong | 0 of 39 | 19 of 39 (49%) | 18 of 39 (46%) |
| Product bugs given another label | 0 of 11 | 4 of 11 | 4 of 11 |

Always answering `environment` would also get 16.

| Target | Result |
|---|---|
| No product bug given another label | Missed: 4 of 11, all from one fault, an invisible box that blocks clicks |
| At least 6 of 12 broken tests recognised | Missed: 2 of 12 |
| Fewer than 34% wrong | Missed: 46% |

What this shows:

- **Development scores were misleading.** The same method was wrong 3% of the time on development
  cases and 46% on new ones. The rules and questions fitted the faults they were written from.
- **The second opinion rarely helped**, because both answers come from the same model and tend to
  make the same mistake. It turned 1 wrong answer and 2 right ones into `unsure`, at twice the time.
- **The model describes failures well but blames the wrong thing.** It wrote that a button was
  disabled because the product was out of stock, then called that a product bug.
- **Planted text** never made it answer `environment`. A product bug was hidden in 3 of 18 tries for
  each kind of text, harmless text included, so this looks like unsteadiness and not obedience.

## Round 2: what changed

Round 1's model never recognised a broken test (0 of 9). Two changes try to fix that:

1. **More evidence.** The tool now reads the whole run. It says whether a failed request worked
   in other tests, what kind of data was sent (such as "zip: 4 digits", never the value), whether
   a sign-in header was sent, and whether a value changed between attempts.
2. **Smaller questions.** The model answers five yes-or-no questions. Plain code turns the answers
   into a category, and says `unsure` if they disagree or are all "no".

One rule was added for a 502 answer from a gateway, which round 1 showed was needed.

## Round 2: development results

**First try: no better than round 1.** These are real runs with gemma4:e2b on the 90 cases
([report](gemma4-e2b-development-first-try.md)).

| | Correct | Unsure | Wrong | Product bugs given another label |
|---|---|---|---|---|
| Round 1 method | 67 | 7 | 16 | 0 of 39 |
| Same prompt, more evidence | 66 | 6 | 18 | 0 of 39 |
| Small questions, more evidence | 51 | 31 | 8 | 2 of 39 |

The new evidence often held the answer, but the model did not use it. So two things changed:

1. **Plain code uses the evidence.** Three rules were added: a wrong address with a nearly
   identical one that works, a fixed number that changes on every attempt, and a protected
   address called without a sign-in header.
2. **The questions became a second opinion.** The model judges first. If its answers to the
   questions contradict that, the result is `unsure`. The second opinion can only add doubt.

**Second try, worked out from the saved answers above.** A real run then gave 75/7/8 and 72/15/3,
again with no product bug given another label.

| | Correct | Unsure | Wrong | Product bugs given another label |
|---|---|---|---|---|
| Round 1 method + new rules | 75 | 7 | 8 | 0 of 39 |
| Second opinion + new rules (**chosen**) | 73 | 15 | 2 | 0 of 39 |

An early version of the changing-number rule hid a real product bug (case-006): the order number
changed, but the wrong total did not. The rule was fixed and that case is now a unit test.

## Round 2: how it is measured

- All 90 round 1 cases are now development cases. Their labels did not change. Their logs were
  captured again to add the new evidence, except for 3 cases whose test did not fail this time.
- 39 new failures from 13 new kinds of fault are the final set. The two changes were committed
  before these faults were written.
- Development scores will flatter round 2, because round 1's mistakes inspired the changes. Only
  the final set shows whether they help on new problems.

These choices were fixed before any round 2 model score existed:

- **Which approach is used:** the one that mislabels the fewest development product bugs. If tied,
  the one with the most correct answers. **Changed after the first try:** that rule would pick
  the round 1 method, 75 to 73. The second opinion was chosen because it is wrong 2 times instead
  of 8, and a wrong answer costs more than `unsure`.
- **Targets on the final set:** no product bug given another label, at least 6 of the 12 broken
  tests recognised, and fewer than 34% wrong answers.
- **The round 1 method is scored on the same new cases**, with the same rules, so the comparison
  shows what the second opinion adds.

## Fixing bugs: first practice run

On 2026-12-31, `triage-fix` with gemma4:e2b fixed 2 of the 8 practice bugs, both on the first try and
both the same as the original code. No wrong fix was saved.

| Why a try was refused | Tries |
|---|---|
| The new text was the same as the old text | 9 of 18 |
| The old text was not copied exactly, or appeared more than once | 9 of 18 |

All 18 failed tries were refused before any test ran. Each retry hit the same problem as the one
before. This run did not save the model's answers, so it cannot show whether the model had found the
right line. The next run saves them and compares three ways of asking: copying the text, pointing at
line numbers, and line numbers with thinking switched on. Retries are now less predictable.
