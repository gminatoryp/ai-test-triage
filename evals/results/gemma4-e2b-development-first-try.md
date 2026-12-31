# Rules plus gemma4:e2b, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Round 1 method | Same prompt, more evidence | Small questions, more evidence |
|---|---|---|---|---|
| Called a test bug or environment problem | 0 of 39 (0%) | 0 of 39 (0%) | 0 of 39 (0%) | 2 of 39 (5%) |
| Left as unsure | 27 of 39 (69%) | 4 of 39 (10%) | 4 of 39 (10%) | 18 of 39 (46%) |

- Small questions, more evidence: case-032 (product_list_is_empty) was called test_bug by llm
- Small questions, more evidence: case-073 (cart_total_ignores_quantity) was called test_bug by llm

## Overall

| | Rules only | Round 1 method | Same prompt, more evidence | Small questions, more evidence |
|---|---|---|---|---|
| Correct | 35 of 90 (39%) | 67 of 90 (74%) | 66 of 90 (73%) | 51 of 90 (57%) |
| Unsure | 55 of 90 (61%) | 7 of 90 (8%) | 6 of 90 (7%) | 31 of 90 (34%) |
| Wrong | 0 of 90 (0%) | 16 of 90 (18%) | 18 of 90 (20%) | 8 of 90 (9%) |
| Correct when it gave an answer | 35 of 35 (100%) | 67 of 83 (81%) | 66 of 84 (79%) | 51 of 59 (86%) |
| Failures sent to the model | 0 | 55 | 55 | 55 |
| Average time per failure | 0.02 ms | 1.2 s | 1.2 s | 1.4 s |
| Average time when the model was asked | none | 2.0 s | 1.9 s | 2.2 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Round 1 method | Same prompt, more evidence | Small questions, more evidence |
|---|---|---|---|---|
| product_bug | 12 of 39 (31%) | 35 of 39 (90%) | 35 of 39 (90%) | 19 of 39 (49%) |
| test_bug | 3 of 25 (12%) | 8 of 25 (32%) | 7 of 25 (28%) | 11 of 25 (44%) |
| environment | 20 of 26 (77%) | 24 of 26 (92%) | 24 of 26 (92%) | 21 of 26 (81%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 12 | 0 | 0 | 27 |
| **test_bug** | 0 | 3 | 0 | 22 |
| **environment** | 0 | 0 | 20 | 6 |

## Confusion matrix: Round 1 method

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 35 | 0 | 0 | 4 |
| **test_bug** | 14 | 8 | 2 | 1 |
| **environment** | 0 | 0 | 24 | 2 |

## Confusion matrix: Same prompt, more evidence

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 35 | 0 | 0 | 4 |
| **test_bug** | 15 | 7 | 3 | 0 |
| **environment** | 0 | 0 | 24 | 2 |

## Confusion matrix: Small questions, more evidence

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 19 | 2 | 0 | 18 |
| **test_bug** | 5 | 11 | 1 | 8 |
| **environment** | 0 | 0 | 21 | 5 |
