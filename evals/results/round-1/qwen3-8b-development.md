# Rules plus qwen3:8b, development set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Rules + model |
|---|---|---|
| Called a test bug or environment problem | 0 of 25 (0%) | 6 of 25 (24%) |
| Left as unsure | 13 of 25 (52%) | 3 of 25 (12%) |

- Rules + model: case-009 (product_list_is_empty) was called test_bug by llm
- Rules + model: case-012 (search_ignores_query) was called test_bug by llm
- Rules + model: case-032 (product_list_is_empty) was called test_bug by llm
- Rules + model: case-047 (checkout_accepts_missing_email) was called test_bug by llm
- Rules + model: case-069 (search_ignores_query) was called test_bug by llm
- Rules + model: case-085 (remove_item_does_nothing) was called test_bug by llm

## Overall

| | Rules only | Rules + model |
|---|---|---|
| Correct | 31 of 61 (51%) | 43 of 61 (70%) |
| Unsure | 30 of 61 (49%) | 11 of 61 (18%) |
| Wrong | 0 of 61 (0%) | 7 of 61 (11%) |
| Correct when it gave an answer | 31 of 31 (100%) | 43 of 50 (86%) |
| Failures sent to the model | 0 | 30 |
| Average time per failure | 0.02 ms | 5.4 s |
| Average time when the model was asked | none | 11.0 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Rules + model |
|---|---|---|
| product_bug | 12 of 25 (48%) | 16 of 25 (64%) |
| test_bug | 3 of 16 (19%) | 10 of 16 (62%) |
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
| **product_bug** | 16 | 6 | 0 | 3 |
| **test_bug** | 1 | 10 | 0 | 5 |
| **environment** | 0 | 0 | 17 | 3 |

## Stability

Same category in all 3 runs: 30 of 30 (100%). Scores above use the first run.
