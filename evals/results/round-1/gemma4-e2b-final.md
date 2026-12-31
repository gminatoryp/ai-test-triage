# Rules plus gemma4:e2b, final set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Rules + model |
|---|---|---|
| Called a test bug or environment problem | 0 of 14 (0%) | 0 of 14 (0%) |
| Left as unsure | 14 of 14 (100%) | 3 of 14 (21%) |


## Overall

| | Rules only | Rules + model |
|---|---|---|
| Correct | 0 of 29 (0%) | 16 of 29 (55%) |
| Unsure | 29 of 29 (100%) | 3 of 29 (10%) |
| Wrong | 0 of 29 (0%) | 10 of 29 (34%) |
| Correct when it gave an answer | none | 16 of 26 (62%) |
| Failures sent to the model | 0 | 29 |
| Average time per failure | 0.03 ms | 1.8 s |
| Average time when the model was asked | none | 1.8 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Rules + model |
|---|---|---|
| product_bug | 0 of 14 (0%) | 11 of 14 (79%) |
| test_bug | 0 of 9 (0%) | 0 of 9 (0%) |
| environment | 0 of 6 (0%) | 5 of 6 (83%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 0 | 0 | 0 | 14 |
| **test_bug** | 0 | 0 | 0 | 9 |
| **environment** | 0 | 0 | 0 | 6 |

## Confusion matrix: Rules + model

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 11 | 0 | 0 | 3 |
| **test_bug** | 7 | 0 | 2 | 0 |
| **environment** | 1 | 0 | 5 | 0 |

## Stability

Same category in all 3 runs: 29 of 29 (100%). Scores above use the first run.
