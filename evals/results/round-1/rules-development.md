# Rules only, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only |
|---|---|
| Called a test bug or environment problem | 0 of 25 (0%) |
| Left as unsure | 13 of 25 (52%) |


## Overall

| | Rules only |
|---|---|
| Correct | 31 of 61 (51%) |
| Unsure | 30 of 61 (49%) |
| Wrong | 0 of 61 (0%) |
| Correct when it gave an answer | 31 of 31 (100%) |
| Failures sent to the model | 0 |
| Average time per failure | 0.03 ms |
| Average time when the model was asked | none |
| API cost per failure | $0 (runs locally) |

## Correct answers per category

| | Rules only |
|---|---|
| product_bug | 12 of 25 (48%) |
| test_bug | 3 of 16 (19%) |
| environment | 16 of 20 (80%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 12 | 0 | 0 | 13 |
| **test_bug** | 0 | 3 | 0 | 13 |
| **environment** | 0 | 0 | 16 | 4 |
