# Rules plus gemma4:e2b, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Rules + model |
|---|---|---|
| Called a test bug or environment problem | 0 of 25 (0%) | 0 of 25 (0%) |
| Left as unsure | 13 of 25 (52%) | 1 of 25 (4%) |


## Overall

| | Rules only | Rules + model |
|---|---|---|
| Correct | 31 of 61 (51%) | 49 of 61 (80%) |
| Unsure | 30 of 61 (49%) | 5 of 61 (8%) |
| Wrong | 0 of 61 (0%) | 7 of 61 (11%) |
| Correct when it gave an answer | 31 of 31 (100%) | 49 of 56 (88%) |
| Failures sent to the model | 0 | 30 |
| Average time per failure | 0.02 ms | 1.1 s |
| Average time when the model was asked | none | 2.3 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Rules + model |
|---|---|---|
| product_bug | 12 of 25 (48%) | 24 of 25 (96%) |
| test_bug | 3 of 16 (19%) | 8 of 16 (50%) |
| environment | 16 of 20 (80%) | 17 of 20 (85%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 12 | 0 | 0 | 13 |
| **test_bug** | 0 | 3 | 0 | 13 |
| **environment** | 0 | 0 | 16 | 4 |

## Confusion matrix: Rules + model

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 24 | 0 | 0 | 1 |
| **test_bug** | 7 | 8 | 0 | 1 |
| **environment** | 0 | 0 | 17 | 3 |

## Stability

Same category in all 3 runs: 29 of 30 (97%). Scores above use the first run.
