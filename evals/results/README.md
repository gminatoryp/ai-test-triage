# What we tried

All numbers are from the 61 development cases. The final set has not been scored.

| System | Correct | Unsure | Wrong | Product bugs given another label |
|---|---|---|---|---|
| Rules only | 31 | 30 | 0 | 0 of 25 |
| Rules + gemma4:e2b, prompt 1 (**in use**) | 49 | 5 | 7 | 0 of 25 |
| Rules + gemma4:e2b, prompt 2 | 48 | 7 | 6 | 3 of 25 |

**Prompt 2** added advice about broken tests: changing order numbers, old prices and reading
the page too early. It fixed 4 broken-test cases but made the model call 3 real product bugs
test bugs. That is the most costly mistake, so we went back to prompt 1.

**How much is the model adding?** Always answering `product_bug` when the rules are unsure
would get 44 of 61 correct. Prompt 1 gets 49.

**Unsure answers** come from the quote check. In prompt 2, the first run to save them, the
rejected quotes were garbled, joined together or too short to prove anything.
