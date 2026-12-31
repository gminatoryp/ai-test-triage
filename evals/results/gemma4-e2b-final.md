# Rules plus gemma4:e2b, final set

## Product bugs given another label

This is the most costly mistake, because a real bug could ship.

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| Called a test bug or environment problem | 0 of 11 (0%) | 4 of 11 (36%) | 4 of 11 (36%) |
| Left as unsure | 11 of 11 (100%) | 1 of 11 (9%) | 2 of 11 (18%) |

- Round 1 method: case-100 (message_box_covers_page) was called test_bug by llm
- Round 1 method: case-112 (message_box_covers_page) was called test_bug by llm
- Round 1 method: case-125 (message_box_covers_page) was called test_bug by llm
- Round 1 method: case-129 (message_box_covers_page) was called test_bug by llm
- Second opinion: case-100 (message_box_covers_page) was called test_bug by llm
- Second opinion: case-112 (message_box_covers_page) was called test_bug by llm
- Second opinion: case-125 (message_box_covers_page) was called test_bug by llm
- Second opinion: case-129 (message_box_covers_page) was called test_bug by llm

## Overall

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| Correct | 0 of 39 (0%) | 18 of 39 (46%) | 16 of 39 (41%) |
| Unsure | 39 of 39 (100%) | 2 of 39 (5%) | 5 of 39 (13%) |
| Wrong | 0 of 39 (0%) | 19 of 39 (49%) | 18 of 39 (46%) |
| Correct when it gave an answer | none | 18 of 37 (49%) | 16 of 34 (47%) |
| Failures sent to the model | 0 | 39 | 39 |
| Average time per failure | 0.04 ms | 1.8 s | 4.0 s |
| Average time when the model was asked | none | 1.8 s | 4.0 s |
| API cost per failure | $0 (runs locally) | $0 (runs locally) | $0 (runs locally) |

## Correct answers per category

| | Rules only | Round 1 method | Second opinion |
|---|---|---|---|
| product_bug | 0 of 11 (0%) | 6 of 11 (55%) | 5 of 11 (45%) |
| test_bug | 0 of 12 (0%) | 2 of 12 (17%) | 2 of 12 (17%) |
| environment | 0 of 16 (0%) | 10 of 16 (62%) | 9 of 16 (56%) |

## Confusion matrix: Rules only

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 0 | 0 | 0 | 11 |
| **test_bug** | 0 | 0 | 0 | 12 |
| **environment** | 0 | 0 | 0 | 16 |

## Confusion matrix: Round 1 method

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 6 | 4 | 0 | 1 |
| **test_bug** | 10 | 2 | 0 | 0 |
| **environment** | 5 | 0 | 10 | 1 |

## Confusion matrix: Second opinion

Rows are the true cause. Columns are the tool's answer.

| | product_bug | test_bug | environment | unsure |
|---|---|---|---|---|
| **product_bug** | 5 | 4 | 0 | 2 |
| **test_bug** | 9 | 2 | 0 | 1 |
| **environment** | 5 | 0 | 9 | 2 |

## Same category in all 3 runs

- Round 1 method: 39 of 39 (100%)
- Second opinion: 37 of 39 (95%)

Scores above use the first run.
