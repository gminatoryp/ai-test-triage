# Rules plus gemma4:e2b, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| Called a test bug or environment problem | 0 of 39 (0%) | 0 of 39 (0%) | 0 of 39 (0%) |
| Left as unsure | 27 of 39 (69%) | 4 of 39 (10%) | 6 of 39 (15%) |


## Overall

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| Correct | 43 of 90 (48%) | 75 of 90 (83%) | 72 of 90 (80%) |
| Unsure | 47 of 90 (52%) | 7 of 90 (8%) | 15 of 90 (17%) |
| Wrong | 0 of 90 (0%) | 8 of 90 (9%) | 3 of 90 (3%) |
| Correct when it gave an answer | 43 of 43 (100%) | 75 of 83 (90%) | 72 of 75 (96%) |
| Failures sent to the model | 0 | 47 | 47 |
| Average time per failure | 0.02 ms | 1.4 s | 1.6 s |
| Average time when the model was asked | none | 2.6 s | 3.1 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| product_bug | 12 of 39 (31%) | 35 of 39 (90%) | 33 of 39 (85%) |
| test_bug | 11 of 25 (44%) | 16 of 25 (64%) | 16 of 25 (64%) |
| environment | 20 of 26 (77%) | 24 of 26 (92%) | 23 of 26 (88%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 12 | 0 | 0 | 27 |
| **test_bug** | 0 | 11 | 0 | 14 |
| **environment** | 0 | 0 | 20 | 6 |

## Confusion matrix: Round 1 method

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 35 | 0 | 0 | 4 |
| **test_bug** | 8 | 16 | 0 | 1 |
| **environment** | 0 | 0 | 24 | 2 |

## Confusion matrix: Second opinion

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 33 | 0 | 0 | 6 |
| **test_bug** | 3 | 16 | 0 | 6 |
| **environment** | 0 | 0 | 23 | 3 |
