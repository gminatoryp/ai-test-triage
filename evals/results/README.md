# Results

- **Round 1** is finished: [what we tried and the final score](round-1/README.md). On 29 unseen
  failures, rules plus gemma4:e2b got 16 correct, 3 unsure and 10 wrong.
- **Round 2** is in progress. Nothing below has been scored with a model yet.

## Round 2: what changed

Round 1's model never recognised a broken test (0 of 9). Two changes try to fix that:

1. **More evidence.** The tool now reads the whole run. It says whether a failed request worked
   in other tests, what kind of data was sent (such as "zip: 4 digits", never the value), whether
   a sign-in header was sent, and whether a value changed between attempts.
2. **Smaller questions.** The model answers five yes-or-no questions. Plain code turns the answers
   into a category, and says `unsure` if they disagree or are all "no".

One rule was added for a 502 answer from a gateway, which round 1 showed was needed.

## Round 2: how it is measured

- All 90 round 1 cases are now development cases. Their labels did not change. Their logs were
  captured again to add the new evidence, except for 3 cases whose test did not fail this time.
- 39 new failures from 13 new kinds of fault are the final set. The two changes were committed
  before these faults were written.
- Development scores will flatter round 2, because round 1's mistakes inspired the changes. Only
  the final set shows whether they help on new problems.

These choices were fixed before any round 2 model score existed:

- **Which approach is used:** the one that mislabels the fewest development product bugs. If tied,
  the one with the most correct answers.
- **Targets on the final set:** no product bug given another label, at least 6 of the 12 broken
  tests recognised, and fewer than 34% wrong answers.
- **The round 1 method is scored on the same new cases**, so the comparison is fair.
