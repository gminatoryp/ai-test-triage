# Rules only, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only |
|---|---|
| Called a test bug or environment problem | 0 of 39 (0%) |
| Left as unsure | 27 of 39 (69%) |


## Overall

| | Rules only |
|---|---|
| Correct | 43 of 90 (48%) |
| Unsure | 47 of 90 (52%) |
| Wrong | 0 of 90 (0%) |
| Correct when it gave an answer | 43 of 43 (100%) |
| Failures sent to the model | 0 |
| Average time per failure | 0.03 ms |
| Average time when the model was asked | none |
| API cost per failure | $0 (runs locally) |

## Correct answers per category

| | Rules only |
|---|---|
| product_bug | 12 of 39 (31%) |
| test_bug | 11 of 25 (44%) |
| environment | 20 of 26 (77%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 12 | 0 | 0 | 27 |
| **test_bug** | 0 | 11 | 0 | 14 |
| **environment** | 0 | 0 | 20 | 6 |
