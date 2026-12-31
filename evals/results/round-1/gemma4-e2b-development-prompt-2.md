# Rules plus gemma4:e2b, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Rules + model |
|---|---|---|
| Called a test bug or environment problem | 0 of 25 (0%) | 3 of 25 (12%) |
| Left as unsure | 13 of 25 (52%) | 2 of 25 (8%) |

- Rules + model: case-009 (product_list_is_empty) was called test_bug by llm
- Rules + model: case-072 (search_ignores_query) was called test_bug by llm
- Rules + model: case-090 (remove_item_does_nothing) was called test_bug by llm

## Overall

| | Rules only | Rules + model |
|---|---|---|
| Correct | 31 of 61 (51%) | 48 of 61 (79%) |
| Unsure | 30 of 61 (49%) | 7 of 61 (11%) |
| Wrong | 0 of 61 (0%) | 6 of 61 (10%) |
| Correct when it gave an answer | 31 of 31 (100%) | 48 of 54 (89%) |
| Failures sent to the model | 0 | 30 |
| Average time per failure | 0.02 ms | 0.9 s |
| Average time when the model was asked | none | 1.9 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Rules + model |
|---|---|---|
| product_bug | 12 of 25 (48%) | 20 of 25 (80%) |
| test_bug | 3 of 16 (19%) | 11 of 16 (69%) |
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
| **product_bug** | 20 | 3 | 0 | 2 |
| **test_bug** | 3 | 11 | 0 | 2 |
| **environment** | 0 | 0 | 17 | 3 |

## Stability

Same category in all 3 runs: 27 of 30 (90%). Scores above use the first run.
