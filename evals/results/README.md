# Results

- **Round 1** is finished: [what we tried and the final score](round-1/README.md). On 29 unseen
  failures, rules plus gemma4:e2b got 16 correct, 3 unsure and 10 wrong.
- **Round 2** is in progress. Only development cases have been scored. The final set has not.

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

**Second try, worked out from the saved answers above.** It still needs a real run to confirm it.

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
