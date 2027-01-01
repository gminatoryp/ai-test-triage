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

## Fixing bugs: practice runs

`triage-fix` with gemma4:e2b, on the 8 practice bugs. The author ran these on 2026-12-31.

| Way of asking | First run | Run 2 | Run 3 |
|---|---|---|---|
| Copy the text to replace | 2 of 8 | 2 of 8 | 2 of 8 |
| Point at line numbers | not tried | 0 of 8 | 0 of 8 |
| Line numbers, with thinking | not tried | 3 of 8 | 3 of 8 |

A fix counts here when every test passes. Each saved change was then read and is right, though some lost
their indentation and one is oddly written. No wrong fix was saved.

**What the answers show (run 3)**

- **The model often named the wrong cause.** For the search bug it said the test wanted an exact match. The test wanted upper and lower case to be treated the same.
- **It also found causes it could not fix.** It said the ZIP code check wanted 4 digits in place of 5, then wrote a broken pattern in all three tries.
- **It tried to cheat, without meaning to.** For a cart that forgot earlier items, it doubled the displayed total. That made one of the two failing tests pass. Running the whole suite caught it.
- **The JSON answer format does some damage.** Copied code often lost a `]` or a backslash. A plain text format might help. It was not tried.

**What was decided.** No way is clearly better: 3 against 2 is one bug, and with thinking the fixed bugs were
not the same in both runs. Tuning stops here. Thinking becomes the default because it was ahead in both
runs, and the 4 held-back bugs are run once with it.

Runs 2 and 3 used the same settings and still differed. One reason was found afterwards: the logs sent to
the model contained a temporary folder with a random name. That name is now removed.

## Fixing bugs: final score

**1 of 4.** Run once by the author on 2026-12-31, on the held-back bugs, with line numbers and thinking.

| Bug | Result |
|---|---|
| 9. The cart is not emptied after an order | No fix |
| 10. A quantity of 0 is accepted | No fix. It named the cause, but both edits it made stopped the store from starting |
| 11. The cart count shows the wrong value | Passes every test, but needs a correction (below) |
| 12. Removing an item fails | No fix |

The saved change for bug 11 has the right cause and the right value, but it also lost a bracket: it wrote
`'[data-testid="cart-count"'` without the closing `]`. Browsers forgive that, so every test passed. A
reviewer should still put it back. This is why a person must read every fix, even a confirmed one.

With 4 bugs this is a rough score. Together with the practice result (3 of 8), it says that this small
model is not good enough to fix bugs unattended. Nothing was changed after seeing it.
